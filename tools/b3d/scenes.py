import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tun import *
FPS = 24
def lin(o):
    ad = o.animation_data
    if ad and ad.action:
        for fc in _fc(ad.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def _fc(a):
    if hasattr(a, 'fcurves') and a.fcurves: return a.fcurves
    r = []
    for l in a.layers:
        for st in l.strips:
            for cb in st.channelbags: r += list(cb.fcurves)
    return r
def move(o, pts, linear=False):
    for t, p in pts: o.location = p; o.keyframe_insert('location', frame=1 + t*FPS)
    if linear: lin(o)
def camrun(pts, lens=28, fstop=None, focus=None, linear=False, shake=0.):
    """pts: (t, pos, look)"""
    c = cam(pts[0][1], pts[0][2], lens, fstop, focus); prev = None
    for t, p, l in pts:
        c.location = p; e = (Vector(l) - Vector(p)).to_track_quat('-Z', 'Y').to_euler('XYZ', prev) if prev else (Vector(l) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); prev = e.copy(); c.rotation_euler = e
        c.keyframe_insert('location', frame=1 + t*FPS); c.keyframe_insert('rotation_euler', frame=1 + t*FPS)
    if linear: lin(c)
    if shake:
        for fc in _fc(c.animation_data.action):
            m = fc.modifiers.new('NOISE'); m.scale = 5; m.strength = shake*(1 if fc.data_path == 'location' else .12); m.phase = fc.array_index*17 + (0 if fc.data_path == 'location' else 50)
    return c
def flick(l, base, seq):
    for t, v in seq: l.data.energy = base*v; l.data.keyframe_insert('energy', frame=1 + t*FPS)
def lampobj(M, p, swing=(0., 1.), dur=6., amp=.35, energy=55, per=1.7):
    """railway hand lamp hanging from its wire handle; pivot at p, swinging sideways"""
    E = link(bpy.data.objects.new('lampE', None)); E.location = p; P = []
    P.append(cyl('b', (0, 0, -.42), .078, .15, M['steel'])); P.append(cyl('b2', (0, 0, -.325), .078, .05, M['steel'], r2=.045)); P.append(cyl('b3', (0, 0, -.285), .04, .04, M['steel'])); P.append(cyl('foot', (0, 0, -.505), .09, .025, M['steel']))
    P.append(cyl('ring', (0, -.083, -.415), .062, .03, M['brass'], 'Y')); P.append(cyl('lens', (0, -.1, -.415), .052, .02, M['red'], 'Y'))
    P.append(cyl('ringb', (0, .083, -.415), .062, .03, M['brass'], 'Y')); P.append(cyl('lensb', (0, .1, -.415), .052, .02, M['red'], 'Y'))
    cu = bpy.data.curves.new('h', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0045; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
    for b, q in zip(sp.bezier_points, ((-.08, 0, -.36), (0, 0, 0), (.08, 0, -.36))): b.co = q; b.handle_left_type = b.handle_right_type = 'AUTO'
    cu.materials.append(M['steel']); P.append(link(bpy.data.objects.new('h', cu)))
    for yy, tg in ((-.16, -9), (.16, 9)): P.append(light('SPOT', (0, yy, -.415), energy*5, (1, .035, .012), .05, (0, tg, -1.2), 95, 1.)); 
    P.append(light('POINT', (0, -.2, -.42), energy*.35, (1, .035, .012), .05))
    for o in P: o.parent = E
    if amp:
        n = int(dur*12) + 2
        for i in range(n): t = i/12; E.rotation_euler = (.05*math.sin(t*2.9), amp*math.sin(t*2*math.pi/per), 0); E.keyframe_insert('rotation_euler', frame=1 + t*FPS)
    return E
def spots(x=0., y=0., e=2600, tgt=30, z=1.12):
    E = link(bpy.data.objects.new('hs', None)); E.location = (x, y, 0)
    for s in (-1, 1): l = light('SPOT', (s*.78, .1, z), e, (1, .86, .62), .1, (s*.4, tgt, -.1), 46, .85); l.parent = E
    return E
def station(M, y0=0, y1=90, booth=None, stair=None, lamps=True, le=26, sp=20):
    """island platform left of the track, tiled wall on the right, ghost look"""
    H = 3.7; T = M['tile']
    boxes('floor', [(-4, (y0+y1)/2, -.36, 14, y1 - y0, .2)], M['conc']); boxes('ceil', [(-4, (y0+y1)/2, H + .1, 14, y1 - y0, .2)], M['white']); boxes('wr', [(2.2, (y0+y1)/2, 1.7, .3, y1 - y0, 4.4)], T); boxes('wband', [(2.04, (y0+y1)/2, 2.65, .04, y1 - y0, .5)], M['band'])
    boxes('wl', [(-10.4, (y0+y1)/2, 1.7, .3, y1 - y0, 4.4)], T); boxes('beam', [(-4, y, H - .14, 14, .3, .28) for y in range(int(y0), int(y1), 5)], M['white'], .02)
    boxes('plat', [(-4.1, (y0+y1)/2, .33, 5.1, y1 - y0, 1.16)], M['plat'], .03); boxes('edge', [(-1.72, (y0+y1)/2, .92, .3, y1 - y0, .03), (-6.48, (y0+y1)/2, .92, .3, y1 - y0, .03)], M['white'])
    cols = [y for y in range(int(y0) + 3, int(y1), 5)]; boxes('col', [(-4.1, y, 2.3, .26, .26, 2.9) for y in cols if not (booth and abs(y - booth) < 3) and not (stair and -14 < y - stair < 4)], M['colm'], .03)
    for s in (-1, 1): boxes('rh', [(s*.7475, (y0+y1)/2, .012, .067, y1 - y0, .035)], M['rail'], .008); boxes('rw', [(s*.7475, (y0+y1)/2, -.08, .03, y1 - y0, .15)], M['railside'])
    boxes('sl', [(0, y0 + i*.66, -.2, 2.35, .24, .14) for i in range(int((y1-y0)/.66))], M['wood'], .012)
    v, f = [], []
    for i in range(9000):
        y = R.uniform(y0, y1); x = R.uniform(-1.4, 2.); r = R.uniform(.03, .07); q = len(v); v += [(x + R.uniform(-r, r), y + R.uniform(-r, r), -.26 + R.uniform(0, r)) for _ in range(5)]; f += [(q, q+1, q+2), (q, q+2, q+3), (q, q+3, q+4), (q+1, q+2, q+4)]
    mesh('st', v, f, M['stone'])
    # empty name-board frames where the station sign was unscrewed, bare benches
    for y in range(int(y0) + 8, int(y1), 15):
        boxes('sg', [(2.02, y, 1.95, .05, 3.0, .06), (2.02, y, 1.25, .05, 3.0, .06), (2.02, y - 1.5, 1.6, .05, .06, .75), (2.02, y + 1.5, 1.6, .05, .06, .75)], M['steel']); boxes('sgb', [(2.045, y, 1.6, .02, 2.9, .64)], M['pale'])
        boxes('be', [(-4.1, y + 2.5, 1.36, .5, 1.9, .06)] + [(-4.1, y + 2.5 + s*.8, 1.13, .45, .07, .42) for s in (-1, 1)], M['wood'], .015)
    if booth is not None:
        bx, by = -3.55, booth; S = [(1.62, 0, .5)]; w = .22
        # brick guard booth: front wall (towards the track) with a narrow viewing slit
        fx = bx + 1.35
        boxes('bf', [(fx, by, .91 + .62, w, 3.2, 1.24), (fx, by, .91 + 1.9, w, 3.2, .92), (fx, by - 1.2, 2.24, w, .8, .2), (fx, by + 1.2, 2.24, w, .8, .2)], M['brick']); boxes('bs', [(bx, by - 1.6, 2.1, 2.7, w, 2.4), (bx, by + 1.6, 2.1, 2.7, w, 2.4), (bx - 1.35, by, 2.1, w, 3.2, 2.4)], M['brick']); boxes('bt', [(bx, by, 3.34, 3.0, 3.5, .1)], M['conc'])
        light('POINT', (bx - .5, by + .3, 2.75), 34, (1, .62, .25), .08)
    if stair is not None:
        boxes('sw', [(-4.1, stair + 1.2, 2.2, 3.0, .3, 2.6)], M['brick']); boxes('sf', [(-5.7, stair + .9, 2.2, .3, .9, 2.6), (-2.5, stair + .9, 2.2, .3, .9, 2.6), (-4.1, stair + .9, 3.4, 3.4, .9, .3)], M['tilep'], .02)
        boxes('stp', [(-4.1, stair + 1 - i*.32, .95 + .08*(3 - i), 2.9, .34, .17*(3 - i)) for i in range(3)], M['plat'], .01)
    out = []
    if lamps:
        for y in range(int(y0) + 6, int(y1), sp): boxes('lb', [(-2.6, y, H - .32, .14, .9, .07)], M['lampd']); out.append(light('AREA', (-2.6, y, H - .4), le, (1, .8, .52), .5, (-2.6, y, 0)))
    return out
def brickmat(name, c1, c2, mortar, scale=4., w=.5, h=.25, rough=.85, ms=.02, bump=.6, axis='X'):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; p.inputs['Roughness'].default_value = rough
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sx.inputs[0]); cx = N.new('ShaderNodeCombineXYZ'); ad = N.new('ShaderNodeMath'); L.new(sx.outputs['X'], ad.inputs[0]); L.new(sx.outputs['Y'], ad.inputs[1]); L.new(ad.outputs[0], cx.inputs['X']); L.new(sx.outputs['Z'], cx.inputs['Y'])
    b = N.new('ShaderNodeTexBrick'); b.inputs['Scale'].default_value = scale; b.inputs['Brick Width'].default_value = w; b.inputs['Row Height'].default_value = h; b.inputs['Mortar Size'].default_value = ms; b.inputs['Color1'].default_value = (*c1, 1); b.inputs['Color2'].default_value = (*c2, 1); b.inputs['Mortar'].default_value = (*mortar, 1); L.new(cx.outputs[0], b.inputs['Vector'])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.3; n.inputs['Detail'].default_value = 9; L.new(tc.outputs['Object'], n.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .35; r.inputs['From Max'].default_value = .65; r.inputs['To Min'].default_value = .35; r.inputs['To Max'].default_value = 1.; L.new(n.outputs['Fac'], r.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.; L.new(b.outputs['Color'], mx.inputs[6]); L.new(r.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], p.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .012; bp.invert = True; L.new(b.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal']); return m
def allmats():
    M = mats(); M['lampwin'] = mat('lampwin', (1, 1, 1), emit=(1, .8, .5), strength=3.5); M['lampd'] = mat('lampd', (1, 1, 1), emit=(1, .82, .55), strength=3)
    M['tile'] = brickmat('tile', (.2, .33, .31), (.17, .29, .28), (.05, .05, .045), 1., .3, .15, .22, .006, .4); M['tilep'] = brickmat('tilep', (.36, .33, .24), (.32, .3, .22), (.06, .05, .04), 1., .15, .15, .25, .005, .4); M['band'] = mat('band', (.03, .07, .075), .25)
    M['brick'] = brickmat('brick', (.2, .075, .045), (.12, .05, .035), (.11, .1, .088), 1., .25, .083, .9, .008, 1.); M['plat'] = mat('plat', (.2, .19, .17), .7, bump=.25, scale=7, wet=.2, col2=(.07, .065, .055)); M['colm'] = mat('colm', (.05, .13, .12), .4, bump=.15, scale=10, col2=(.1, .05, .025)); M['pale'] = mat('pale', (.45, .44, .38), .6, bump=.2, scale=6, col2=(.2, .19, .15))
    M['redp'] = mat('redp', (.7, .03, .02), .35)
    return M
def cabframe(M, E):
    """windscreen pillars + desk, parented to the moving cab empty (camera sits at 0,0,1.95)"""
    P = [boxes('p', [(-.62, .62, 2.1, .09, .06, 1.5), (.62, .62, 2.1, .09, .06, 1.5), (0, .62, 2.56, 1.4, .06, .22), (0, .62, 1.5, 1.4, .06, .1)], M['black'], .02), boxes('d', [(0, .42, 1.36, 1.5, .5, .1)], M['grey'], .03)]
    for i in range(5): P.append(cyl('g', (-.36 + i*.1, .4, 1.42), .018, .02, M['green'] if i == 3 else M['steel']))
    P.append(cyl('lev', (.32, .38, 1.5), .012, .2, M['brass'])); P.append(cyl('kn', (.32, .38, 1.61), .028, .05, M['black'])); l = light('POINT', (-.1, .2, 1.62), .35, (.5, 1., .7), .1); P.append(l)
    for o in P: o.parent = E
    return P
def s1(D):   # headlights crawl round the bend and pass over the lens
    M = allmats(); k = .006; tunnel(M, -6, 100, k=k, lamps=17.); haze(.02, -6, 100); T = train(M, 0, 0); n = int(D*4) + 1
    for i in range(n + 1):
        t = i/4; y = 78 - 8.6*t - .28*t*t; T.location = (curve_x(max(y, 0), k), y, 0); T.rotation_euler = (0, 0, -math.atan(k*max(0, y - 20))); T.keyframe_insert('location', frame=1 + t*FPS); T.keyframe_insert('rotation_euler', frame=1 + t*FPS)
    camrun([(0, (-1.15, 1.2, .5), (.9, 30, 1.6)), (D, (-1.15, 1.9, .62), (.1, 30, 1.45))], 30)
def cabrun(M, D, v0, v1=None, start=0., lens=26, look=(0, 30, 1.1), light_e=2600):
    v1 = v0 if v1 is None else v1; E = link(bpy.data.objects.new('cabE', None)); cabframe(M, E); S = spots(0, 0, light_e); S.parent = E; n = int(D*6) + 1
    for i in range(n + 1): t = i/6; y = start + v0*t + (v1 - v0)*t*t/(2*D); E.location = (.004*math.sin(t*9), y, .006*math.sin(t*13)); E.keyframe_insert('location', frame=1 + t*FPS)
    c = cam((0, -.35, 1.98), look, lens); c.parent = E; return E, c
def s2(D): M = allmats(); tunnel(M, -4, 110, lamps=16.); haze(.013, -4, 110); cabrun(M, D, 7.)
def s3(D):   # passenger's eye: the forgotten platform slides past
    M = allmats(); station(M, 0, 70, booth=None, le=95, sp=10); haze(.012, 0, 70); S = spots(0, 0, 900, 30); move(S, [(0, (0, 8, 0)), (D, (0, 8 + 5.*D, 0))], True); camrun([(0, (.9, 4, 1.75), (-5.5, 13, 1.7)), (D, (.9, 4 + 5.*D, 1.75), (-5.5, 12.5 + 5.*D, 1.7))], 27, linear=True, shake=.02)
def s4a(D):  # bricked-up stairs, train light sweeping over them
    M = allmats(); station(M, 0, 40, stair=20, le=50, sp=9); haze(.012, 0, 40); l = light('SPOT', (-1.2, 2, 1.6), 5200, (1, .85, .6), .15, (-4.1, 20, 1.8), 40, .9); move(l, [(0, (1.2, -2, 1.5)), (D, (1.2, 12, 1.5))], True); camrun([(0, (-4.9, 11.6, 1.55), (-4.1, 21, 2.2)), (D, (-4.35, 14.2, 1.6), (-4.1, 21, 2.2))], 27)
def s4b(D):  # the viewing slit: a shadow moves behind it
    M = allmats(); station(M, 0, 40, booth=20, le=40, sp=9); haze(.012, 0, 40); b = boxes('shade', [(0, 0, 1.55, .3, .5, .9)], M['black'], .15); bpy.ops.mesh.primitive_uv_sphere_add(radius=.115, location=(0, 0, 2.22), segments=32, ring_count=20); hd = bpy.context.object; hd.scale = (1, .82, 1.25); hd.data.materials.append(M['black']); hd.parent = b; [setattr(q, 'use_smooth', True) for q in hd.data.polygons]; cp = cyl('cp', (0, 0, 2.325), .108, .07, M['black'], r2=.135); cp.parent = b; cq = cyl('cq', (.07, 0, 2.295), .085, .015, M['black']); cq.parent = b; move(b, [(0, (-3.0, 18.6, .06)), (D*.45, (-3.0, 19.9, .06)), (D, (-3.0, 20.05, .06))]); l = light('SPOT', (1.2, 0, 1.4), 4200, (1, .85, .6), .15, (-2.2, 20, 2), 30, .9); move(l, [(0, (1.4, 2, 1.3)), (D, (1.4, 13, 1.3))], True); camrun([(0, (.6, 17.2, 1.95), (-2.2, 20.1, 2.22)), (D, (-.75, 18.9, 2.12), (-2.2, 20.05, 2.24))], 35, 2.8, 2.6)
def s5(D):   # far away in the black: a red point
    M = allmats(); tunnel(M, -4, 150, lamps=0); haze(.009, -4, 150); cabrun(M, D, 6.5, 6., light_e=1700); L = lampobj(M, (.5, 92, 1.75), dur=D, amp=.45, energy=420); L.scale = (1.6,)*3
def s6(D):   # extreme close-up of the lamp
    M = allmats(); tunnel(M, -4, 50, lamps=0); haze(.014, -4, 50); lampobj(M, (0, 12, 1.62), dur=D, amp=.16, energy=11, per=2.1); light('SPOT', (.6, 45, 1.2), 1600, (1, .8, .5), .1, (0, 12, 1.2), 30, .9); camrun([(0, (-.12, 11.0, 1.2), (0, 12, 1.2)), (D, (-.06, 11.25, 1.2), (0, 12, 1.2))], 50, 1.8, .92)
def s7(D):   # behind the lamp: the train keeps coming
    M = allmats(); tunnel(M, -6, 100, lamps=0); haze(.02, -6, 100); lampobj(M, (.16, 2.15, 1.83), dur=D, amp=.2, energy=30); T = train(M, 0, 0); move(T, [(0, (0, 62, 0)), (D, (0, 62 - 7*D, 0))], True); camrun([(0, (-.4, .55, 1.12), (.25, 12, 1.2)), (D, (-.27, .8, 1.14), (.2, 12, 1.2))], 34, 2.8, 1.7)
def obstacle(M, y): boxes('ob', [(0, y, .13, 2.5, .26, .22)], M['wood'], .02).rotation_euler = (0, 0, 0)
def s8(D):   # the obstacle on the rails
    M = allmats(); tunnel(M, -6, 90, lamps=0); haze(.018, -6, 90); o = boxes('ob', [(0, 0, 0, 2.7, .27, .21)], M['wood'], .02); o.location = (.05, 4.2, .137); o.rotation_euler = (0, 0, .14); T = train(M, 0, 0); move(T, [(0, (0, 52, 0)), (D, (0, 52 - 7*D, 0))], True); l = light('SPOT', (-.9, .3, 1.7), 520, (1, .05, .02), .06, (.2, 4.2, .1), 75, .9); [(setattr(l, 'location', (-.9 + .35*math.sin(i/12*3.6), .3, 1.7)), l.keyframe_insert('location', frame=1 + i*2)) for i in range(int(D*12) + 2)]; camrun([(0, (-1.25, 1.5, .28), (.25, 5, .3)), (D, (-.6, 1.9, .22), (.2, 5, .3))], 30, 4, 2.9)
def s9a(D):  # cab: red light very close now, braking
    M = allmats(); tunnel(M, -4, 90, lamps=0); haze(.012, -4, 90); cabrun(M, D, 6., 3.5, start=8); lampobj(M, (-.35, 37, 1.9), dur=D, amp=.45, energy=330); o = boxes('ob', [(0, 34, .137, 2.7, .27, .21)], M['wood'], .02)
def s9b(D):  # speedometer falling in red light
    M = allmats(); E = boxes('desk', [(0, .3, 0, 1.6, .06, .9)], M['grey'], .02); cyl('bz', (0, .25, 0), .125, .05, M['steel'], 'Y', 64); cyl('bz2', (0, .222, 0), .118, .012, M['brass'], 'Y', 64); cyl('di', (0, .215, 0), .11, .006, M['pale'], 'Y', 64)
    B = []
    for i in range(33):
        a = math.radians(225 - i*270/32); big = i % 4 == 0; r = .098 if not big else .092; o = boxes('tk', [(0, 0, 0, .0022 if not big else .004, .002, .008 if not big else .018)], M['black']); o.location = (r*math.cos(a), .2105, r*math.sin(a)); o.rotation_euler = (0, math.pi/2 - a, 0)
        if big:
            c = bpy.data.curves.new('t', 'FONT'); c.body = str(i//4*10); c.size = .017; c.align_x = c.align_y = 'CENTER'; c.materials.append(M['black']); q = link(bpy.data.objects.new('t', c)); q.location = (.07*math.cos(a), .2095, .07*math.sin(a)); q.rotation_euler = (math.pi/2, 0, 0)
    c = bpy.data.curves.new('t', 'FONT'); c.body = 'km/h'; c.size = .014; c.align_x = 'CENTER'; c.materials.append(M['black']); q = link(bpy.data.objects.new('t', c)); q.location = (0, .2095, -.04); q.rotation_euler = (math.pi/2, 0, 0)
    N = boxes('nd', [(0, 0, .036, .0045, .003, .1)], M['redp'], .001); N.location = (0, .206, 0); cyl('hub', (0, .204, 0), .012, .008, M['black'], 'Y')
    boxes('row', [(.32 + i*.07, .245, -.12, .035, .05, .035) for i in range(4)], M['steel'], .008); cyl('gl', (.3, .24, .1), .02, .03, M['green'], 'Y'); cyl('g2', (-.33, .24, .06), .06, .05, M['steel'], 'Y', 48); cyl('g3', (-.33, .213, .06), .052, .005, M['pale'], 'Y', 48)
    n = int(D*12) + 1
    for i in range(n + 1): t = i/12; v = 25 if t < .5 else max(3, 25 - (t - .5)/(D - .3)*24); a = math.radians(225 - (v + .35*math.sin(t*23))/80*270); N.rotation_euler = (0, math.pi/2 - a, 0); N.keyframe_insert('rotation_euler', frame=1 + t*FPS)
    l = light('SPOT', (.5, -1.2, .5), 60, (1, .05, .02), .05, (0, .25, 0), 40, .8); light('AREA', (-.4, -.3, .35), 1.1, (1, .85, .6), .2, (0, .25, 0))
    for i in range(n + 1): t = i/12; l.location = (.5 + .5*math.sin(t*3.7), -1.2, .5); l.keyframe_insert('location', frame=1 + t*FPS)
    camrun([(0, (-.1, -.2, .05), (0, .22, 0)), (D, (-.05, -.09, .03), (0, .22, 0))], 45, 4, .36)
def s13(D, die=False, wal=False):  # Berlin as a lit 3D map: three lines run under the wall; then sixteen stations go dark
    import json
    C = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'city_data.json'))); K = .01; P = lambda p: (p[0]*K, -p[1]*K)
    M = allmats(); land = mat('land', (.09, .02, .016), .55, bump=.12, scale=12, col2=(.05, .012, .01)); west = mat('west', (.015, .07, .13), .55, bump=.12, scale=12, col2=(.01, .04, .08)); wt = mat('wt', (.005, .03, .06), .06); bE = mat('bE', (.2, .055, .045), .6); bW = mat('bW', (.05, .14, .22), .6); wall = mat('wl', (1, 1, 1), emit=(1, .86, .62), strength=1.1)
    def poly(nm, pts, z, h, m):
        c = bpy.data.curves.new(nm, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = h; sp = c.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
        for q, p in zip(sp.points, pts): q.co = (*P(p), 0, 1)
        c.materials.append(m); o = link(bpy.data.objects.new(nm, c)); o.location.z = z; return o
    def line(nm, pts, z, r, m, cyc=False):
        c = bpy.data.curves.new(nm, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; sp = c.splines.new('POLY' if cyc else 'NURBS'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = cyc
        for q, p in zip(sp.points, pts): q.co = (*P(p), 0, 1)
        if not cyc: sp.order_u = 3; sp.use_endpoint_u = True
        c.materials.append(m); o = link(bpy.data.objects.new(nm, c)); o.location.z = z; return o
    boxes('bg', [(0, 0, -.55, 90, 90, .1)], mat('bg', (.02, .022, .026), .5)); poly('city', C['city'], -.12, .1, land); poly('west', C['west'], -.1, .1, west); wl_ = line('wall', C['west'] + C['west'][:1], .05, .03, wall, True); wl_.data.splines[0].use_cyclic_u = False; wl_.data.bevel_factor_mapping_end = 'SPLINE'
    if wal:
        for t, v in ((0, 0), (D*.3, 0), (D*.92, 1)): wl_.data.bevel_factor_end = v; wl_.data.keyframe_insert('bevel_factor_end', frame=1 + t*FPS)
    line('spree', C['spree'], -.02, .11, wt)
    W = C['west']
    def inw(p):
        x, y = p; c = False; j = len(W) - 1
        for i in range(len(W)):
            (a, b), (e, f) = W[i], W[j]
            if (b > y) != (f > y) and x < (e - a)*(y - b)/(f - b) + a: c = not c
            j = i
        return c
    BE, BW = [], []; allst = [q['p'] for k in ('U6', 'U8', 'S') for q in C['lines'][k]]
    for i in range(9000):
        p = (R.uniform(-520, 520), R.uniform(-520, 420)); d = math.hypot(p[0] + 20, p[1])
        if R.random() < (d/620)**1.2: continue
        if min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in allst) < 13: continue
        h = R.uniform(.03, .11)*(1.5 if R.random() < .05 else 1); (BW if inw(p) else BE).append((p[0]*K, -p[1]*K, h/2, R.uniform(.05, .13), R.uniform(.05, .13), h))
    boxes('be', BE, bE); boxes('bw', BW, bW)
    cols = dict(U6=(.55, .08, 1.), U8=(1., .42, .02), S=(.04, 1., .16)); gi = 0; gh = []
    C['lines']['X'] = [{'n': 'Bornholmer Straße', 'p': C['pois']['Bornholmer Straße']}, {'n': 'Gesundbrunnen X', 'p': C['lines']['S'][0]['p']}]; cols['X'] = cols['S']
    if wal: cols = {}
    for k in cols:
        m = mat('ln' + k, cols[k], emit=cols[k], strength=.8); o = line(k, [q['p'] for q in C['lines'][k]], .17, .035, m); o.data.bevel_factor_mapping_end = 'SPLINE'
        if not die:
            t0 = dict(U6=.35, U8=.52, S=.69, X=.69)[k]*D*.75
            for t, v in ((0, 0), (t0, 0), (t0 + 1.6, 1)): o.data.bevel_factor_end = v; o.data.keyframe_insert('bevel_factor_end', frame=1 + t*FPS)
        for q in C['lines'][k]:
            ghost = (not inw(q['p']) or 'Potsdamer' in q['n'] or 'Bornholmer' in q['n']) and 'Friedrichstr' not in q['n']; mm = mat('st', (.02, .02, .02), .4, emit=(1, .85, .55), strength=2.4); x, y = P(q['p']); c = cyl('st', (x, y, .2), .06, .09, mm, seg=20)
            if ghost: gh.append((q['p'][1], mm, q['n'], c))
    gh.sort(key=lambda a: a[0]); print('GHOST', len(gh), [a[2] for a in gh])
    if die:
        for i, (_, mm, n, c) in enumerate(gh):
            e = mm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; t = D*.42 + i*(D*.42/len(gh))
            for tt, v in ((0, 2.4), (t, 2.4), (t + .06, 14), (t + .16, 0)): e.default_value = v; e.keyframe_insert('default_value', frame=1 + tt*FPS)
    light('AREA', (-6, 5, 9), 900, (.75, .85, 1.), 5, (0, 0, 0)); light('AREA', (7, -3, 5), 380, (1, .7, .45), 3, (0, 0, 0))
    if die: camrun([(0, (1.7, -5.2, 3.5), (-.1, .35, 0)), (D, (.6, -3.3, 2.9), (-.1, .3, 0))], 38)
    elif wal: camrun([(0, (-.6, -3., 24.), (-.8, -.6, 0)), (D*.35, (.2, -7., 18.), (-.9, -.6, 0)), (D, (2.6, -12., 11.5), (-1., -.8, 0))], 38)
    else: camrun([(0, (3.4, -13.5, 11.), (-1., -.8, 0)), (D*.45, (2.6, -7.2, 5.4), (-.4, .2, 0)), (D, (1.7, -5.2, 3.5), (-.1, .35, 0))], 38)
def s14(D): s13(D, True)
def s11(D): s13(D, False, True)
def s15(D):  # station lights die one after the other
    M = allmats(); A = station(M, 0, 90, le=150, sp=10); haze(.012, 0, 90)
    for i, l in enumerate(A): t = D*(.12 + .085*(len(A) - 1 - i)); flick(l, 150, [(0, 1), (t, 1), (t + .05, .2), (t + .1, .9), (t + .17, 0)])
    M['lampd'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .6
    camrun([(0, (-2.35, 1.2, 1.9), (-2.6, 30, 1.9)), (D, (-2.35, 3.2, 1.75), (-2.6, 30, 1.8))], 26)
def s16(D):  # low behind the beam: the lamp hangs into the top of the frame, headlights fill the tunnel
    M = allmats(); tunnel(M, -6, 100, lamps=0); haze(.02, -6, 100); lampobj(M, (-.62, 2.6, 1.78), dur=D, amp=.22, energy=34); o = boxes('ob', [(0, 0, 0, 2.7, .27, .21)], M['wood'], .02); o.location = (.05, 5.2, .137); o.rotation_euler = (0, 0, .1); T = train(M, 0, 0); move(T, [(0, (0, 50, 0)), (D, (0, 50 - 7.2*D, 0))], True); camrun([(0, (-.95, .75, 1.), (.1, 14, 1.2)), (D, (-.85, 1.1, 1.02), (.1, 14, 1.2))], 32)
def s10(D):  # only the lamp in the dark, slowly dying
    M = allmats(); tunnel(M, -6, 130, lamps=0); haze(.012, -6, 130); E = lampobj(M, (.02, 2.7, 1.93), dur=D, amp=.14, energy=20, per=2.3)
    for l in [o for o in E.children if o.type == 'LIGHT']:
        e = l.data.energy
        for t, v in ((0, 1), (D*.5, .8), (D*.86, .03), (D, 0)): l.data.energy = e*v; l.data.keyframe_insert('energy', frame=1 + t*FPS)
    q = M['red'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for t, v in ((0, 9), (D*.5, 6), (D*.9, .15), (D, 0)): q.default_value = v; q.keyframe_insert('default_value', frame=1 + t*FPS)
    camrun([(0, (-.12, 1.0, 1.25), (.05, 12, 1.5)), (D, (-.06, 1.45, 1.3), (.02, 12, 1.6))], 34)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    nm, D = a[0], float(a[1]); w, h, spp = int(a[2]), int(a[3]), int(a[4]); fr = a[5]; out = a[6]
    s = reset(w, h, spp); s.render.fps = FPS; globals()[nm](D); s.frame_start, s.frame_end = 1, max(2, int(round(D*FPS)))
    s.render.use_motion_blur = nm not in ('s9b',); s.render.motion_blur_shutter = .45
    L = range(*map(int, fr.split(':'))) if ':' in fr else [int(1 + float(x)*D*FPS) for x in fr.split(',')]
    import time
    for f in L: t = time.time(); s.frame_set(f); s.render.filepath = f'{out}/{nm}_{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('RT', nm, f, round(time.time() - t, 1), flush=True)
