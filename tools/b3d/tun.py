# Blender tunnel world: path-traced. y = direction of travel, x = across, z = up. Units metres.
import bpy, math, random, sys, json
from mathutils import Vector
R = random.Random(7)
def reset(w=1280, h=720, spp=32):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    s.render.engine = 'CYCLES'; c = s.cycles; c.samples = spp; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.use_adaptive_sampling = True; c.adaptive_threshold = .04
    c.max_bounces = 4; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.volume_bounces = 0; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.fps = 30; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    s.view_settings.exposure = .85; s.render.use_persistent_data = True; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 95
    W = bpy.data.worlds.new('w'); s.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.01, .014, .02, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .25
    return s
def mat(name, base, rough=.8, metal=0., noise=None, bump=0., scale=6., wet=0., emit=None, strength=0., col2=None, stretch=(1, 1, 1)):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']
    p.inputs['Base Color'].default_value = (*base, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if emit: p.inputs['Emission Color'].default_value = (*emit, 1); p.inputs['Emission Strength'].default_value = strength
    if col2 or bump:
        tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; L.new(tc.outputs['Object'], mp.inputs[0])
        n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = scale; n1.inputs['Detail'].default_value = 8; n1.inputs['Roughness'].default_value = .65; L.new(mp.outputs[0], n1.inputs['Vector'])
        n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = scale*.13; n2.inputs['Detail'].default_value = 5; L.new(mp.outputs[0], n2.inputs['Vector'])
        if col2:
            mx = N.new('ShaderNodeMath'); mx.operation = 'ADD'; L.new(n1.outputs['Fac'], mx.inputs[0]); L.new(n2.outputs['Fac'], mx.inputs[1])
            cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .72; cr.color_ramp.elements[1].position = 1.25 if False else 1.; cr.color_ramp.elements[0].color = (*col2, 1); cr.color_ramp.elements[1].color = (*base, 1)
            L.new(mx.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], p.inputs['Base Color'])
        if wet:
            r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .42; r.inputs['From Max'].default_value = .6; r.inputs['To Min'].default_value = wet; r.inputs['To Max'].default_value = rough; L.new(n2.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], p.inputs['Roughness'])
        if bump:
            b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .03; L.new(n1.outputs['Fac'], b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal'])
    return m
def mats():
    return dict(conc=mat('conc', (.2, .185, .16), .85, bump=.6, scale=5, wet=.18, col2=(.045, .04, .034)), wall=mat('wall', (.24, .21, .17), .8, bump=.7, scale=3, wet=.12, col2=(.05, .043, .035), stretch=(1, .5, 1)),
        rail=mat('rail', (.62, .6, .57), .22, 1.), railside=mat('railside', (.16, .075, .04), .8, .4, bump=.5, scale=30, col2=(.05, .025, .015)), wood=mat('wood', (.085, .055, .035), .75, bump=.8, scale=14, col2=(.02, .014, .01), stretch=(1, 12, 6)),
        stone=mat('stone', (.13, .12, .11), .85, bump=.5, scale=9, col2=(.04, .037, .034)), steel=mat('steel', (.11, .115, .12), .5, .8, bump=.3, scale=18, col2=(.05, .035, .025)), cable=mat('cable', (.02, .02, .022), .45),
        yellow=mat('yellow', (.75, .42, .02), .28, bump=.04, scale=4, col2=(.42, .2, .01)), black=mat('black', (.01, .01, .012), .35), glass=mat('glass', (.01, .012, .015), .05), brass=mat('brass', (.6, .4, .14), .3, 1.), grey=mat('grey', (.18, .2, .19), .4, bump=.05, scale=20),
        lamp=mat('lamp', (1, 1, 1), emit=(1, .82, .55), strength=9), head=mat('head', (1, 1, 1), emit=(1, .9, .72), strength=60), red=mat('red', (1, .05, .02), emit=(1, .05, .02), strength=9), green=mat('green', (.1, 1, .5), emit=(.1, 1, .45), strength=25), white=mat('white', (.7, .7, .66), .6, bump=.3, scale=9, col2=(.3, .29, .26)))
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mesh(name, v, f, m):
    d = bpy.data.meshes.new(name); d.from_pydata(v, [], f); d.update(); d.materials.append(m); return link(bpy.data.objects.new(name, d))
def boxes(name, B, m, bevel=0.):
    v, f = [], []
    for (x, y, z, sx, sy, sz) in B:
        k = len(v); v += [(x + a*sx/2, y + b*sy/2, z + c*sz/2) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
        f += [(k, k+1, k+3, k+2), (k+4, k+6, k+7, k+5), (k, k+4, k+5, k+1), (k+2, k+3, k+7, k+6), (k, k+2, k+6, k+4), (k+1, k+5, k+7, k+3)]
    o = mesh(name, v, f, m)
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2
    return o
def cyl(name, p, r, h, m, axis='Z', seg=24, r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r, radius2=r if r2 is None else r2, depth=h, location=p); o = bpy.context.object; o.name = name; o.data.materials.append(m); o.rotation_euler = {'X': (0, math.pi/2, 0), 'Y': (math.pi/2, 0, 0), 'Z': (0, 0, 0)}[axis]
    for q in o.data.polygons: q.use_smooth = len(q.vertices) == 4
    return o
def curve_x(y, k): return k*max(0., y - 20)**2 / 2
def bend(o, k):
    if not k: return
    for v in o.data.vertices:
        w = o.matrix_world @ v.co; w.x += curve_x(w.y, k); v.co = o.matrix_world.inverted() @ w
def tunnel(M, y0=-6, y1=120, k=0., gap=None, lamps=14., pillars=True):
    """twin-track box tunnel with centre columns; track centres x=0 and x=-3.7"""
    out = []; W0, W1, H = -5.75, 2.05, 4.1; st = 1.5; n = int((y1 - y0)/st)
    def strip(xa, za, xb, zb, nm, m):
        v, f = [], []
        for i in range(n + 1): v += [(xa, y0 + i*st, za), (xb, y0 + i*st, zb)]
        for i in range(n): f.append((2*i, 2*i+1, 2*i+3, 2*i+2))
        o = mesh(nm, v, f, m); out.append(o); return o
    strip(W0, -.28, W1, -.28, 'floor', M['conc']); strip(W0, H, W1, H, 'ceil', M['conc']); strip(W0, -.3, W0, H, 'wl', M['wall']); strip(W1, -.3, W1, H, 'wr', M['wall'])
    ys = [y0 + i*3. for i in range(int((y1 - y0)/3) + 1)]
    out.append(boxes('beams', [((W0+W1)/2, y, H - .2, W1 - W0, .32, .42) for y in ys], M['conc'], .02))
    if pillars: out.append(boxes('cols', [(-1.85, y, H/2 - .2, .26, .3, H) for y in ys if not (gap and gap[0] < y < gap[1])], M['steel'], .03)); out.append(boxes('girder', [(-1.85, (y0+y1)/2 if not k else y + 1.5, H - .42, .34, (y1 - y0) if not k else 3.05, .3) for y in ([0] if not k else ys)], M['steel']))
    for i in range(5): out.append(boxes('cab%d' % i, [(W1 - .07, y + 1.5, 1.5 + i*.13 + .012*math.sin(y*1.7 + i), .055, 3.02, .055) for y in ys], M['cable'], .02))
    out.append(boxes('brk', [(W1 - .05, y, 1.77, .06, .05, .75) for y in ys], M['steel']))
    for tx in (0., -3.7):
        for s in (-1, 1):
            out.append(boxes('head', [(tx + s*.7475, y + .75, .012, .067, 1.51, .035) for y in [y0 + i*1.5 for i in range(n)]], M['rail'], .008)); out.append(boxes('web', [(tx + s*.7475, y + .75, -.075, .03, 1.5, .14) for y in [y0 + i*1.5 for i in range(n)]] + [(tx + s*.7475, y + .75, -.14, .13, 1.5, .02) for y in [y0 + i*1.5 for i in range(n)]], M['railside']))
        out.append(boxes('sleep', [(tx + R.uniform(-.02, .02), y0 + i*.66, -.2, 2.35, .24, .14) for i in range(int((y1 - y0)/.66))], M['wood'], .012))
        out.append(boxes('third', [(tx + 1.28, y + .75, .05, .09, 1.5, .1) for y in [y0 + i*1.5 for i in range(n)]], M['railside'])); out.append(boxes('thirdc', [(tx + 1.28, y + .75, .16, .2, 1.5, .03) for y in [y0 + i*1.5 for i in range(n)]], M['wood']))
    # ballast: thousands of real stones as one mesh
    v, f = [], []
    ico = [(0, 0, 1), (.89, 0, .45), (.28, .85, .45), (-.72, .53, .45), (-.72, -.53, .45), (.28, -.85, .45)]; F = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 1)]
    near = 34
    for i in range(26000):
        y = y0 + (near if R.random() < .72 else (y1 - y0))*R.random(); x = R.uniform(-5.4, 1.75); r = R.uniform(.025, .062)*(1 if y < y0 + near else 1.7); z = -.27 + R.random()**2*.1; a = R.uniform(0, 6.28); q = len(v)
        e = [R.uniform(.65, 1.3) for _ in range(6)]
        v += [(x + r*g*(px*math.cos(a) - py*math.sin(a)), y + r*g*(px*math.sin(a) + py*math.cos(a)), z + r*g*pz) for (px, py, pz), g in zip(ico, e)]; f += [(q + a_, q + b_, q + c_) for a_, b_, c_ in F]
    out.append(mesh('ballast', v, f, M['stone']))
    if lamps:
        y = y0 + 9
        while y < y1:
            out.append(boxes('lampbox', [(W1 - .1, y, 2.75, .1, .34, .16)], M['lamp'])); l = light('POINT', (W1 - .35 + curve_x(y, k), y, 2.72), 16, (1, .74, .42), .06); y += lamps
    for o in out: bend(o, k)
    return out
def light(kind, p, e, col=(1, 1, 1), size=.1, look=None, cone=50, blend=.6):
    d = bpy.data.lights.new('l', kind); d.energy = e; d.color = col
    if kind in ('POINT', 'SPOT'): d.shadow_soft_size = size
    if kind == 'SPOT': d.spot_size = math.radians(cone); d.spot_blend = blend
    if kind == 'AREA': d.size = size
    o = link(bpy.data.objects.new('l', d)); o.location = p
    if look: aim(o, look)
    return o
def aim(o, t): o.rotation_euler = (Vector(t) - o.location).to_track_quat('-Z', 'Y').to_euler()
def cam(p, t, lens=28, fstop=None, focus=None):
    d = bpy.data.cameras.new('c'); d.lens = lens; o = link(bpy.data.objects.new('c', d)); o.location = p; aim(o, t); d.clip_start = .02; bpy.context.scene.camera = o
    if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop; d.dof.focus_distance = focus or (Vector(t) - Vector(p)).length
    return o
def haze(dens=.02, y0=-6, y1=120, aniso=.55, col=(.8, .85, .9)):
    m = bpy.data.materials.new('haze'); m.use_nodes = True; N = m.node_tree.nodes; N.remove(N['Principled BSDF']); v = N.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value = dens; v.inputs['Anisotropy'].default_value = aniso; v.inputs['Color'].default_value = (*col, 1); m.node_tree.links.new(v.outputs[0], N['Material Output'].inputs['Volume'])
    o = boxes('haze', [(-1.8, (y0 + y1)/2, 1.9, 7.7, y1 - y0, 4.35)], m); return o
def train(M, y=0., x=0., cars=2, lit=True):
    """front of a West-Berlin D-type style car; nose faces -y (towards smaller y)"""
    E = bpy.data.objects.new('train', None); link(E); E.location = (x, y, 0); P = []
    W, Hb, Ht = 2.3, .62, 3.18
    for c in range(cars):
        o = c*16.2
        # body from an extruded rounded section
        sec = []; r = .5
        for a in range(0, 91, 15): sec.append((W/2 - r + r*math.cos(math.radians(a)), Ht - r + r*math.sin(math.radians(a))))
        sec = [(W/2, Hb), (W/2 + .03, 1.4)] + sec; sec = sec + [(-a, b) for a, b in reversed(sec)]
        v = [(a, o, b) for a, b in sec] + [(a, o + 15.7, b) for a, b in sec]; n = len(sec); f = [(i, i+1, n+i+1, n+i) for i in range(n - 1)] + [(n-1, 0, n, 2*n-1), tuple(range(n)), tuple(reversed(range(n, 2*n)))]
        b = mesh('body', v, f, M['yellow']); bv = b.modifiers.new('b', 'BEVEL'); bv.width = .09; bv.segments = 4; bv.limit_method = 'ANGLE'; b.modifiers.new('wn', 'WEIGHTED_NORMAL'); P.append(b)
        P.append(boxes('skirt', [(0, o + 7.9, .45, 2.1, 15.2, .35)], M['black']))
        P.append(boxes('win', [(s*(W/2 + .012), o + 2.1 + i*2.35, 2.05, .03, 1.75, .85) for s in (-1, 1) for i in range(6)], M['lampwin'] if lit else M['glass'], .04))
    P.append(boxes('fw', [(-.56, -.03, 2.08, .88, .05, .92), (.56, -.03, 2.08, .88, .05, .92)], M['glass'], .05)); P.append(boxes('fwf', [(s*.56, -.02, z, .98, .05, .05) for s in (-1, 1) for z in (1.6, 2.56)] + [(x_, -.02, 2.08, .05, .05, 1.) for x_ in (-1.03, -.09, .09, 1.03)], M['black'], .01))
    P.append(boxes('dest', [(0, -.03, 2.83, 1.05, .05, .26)], M['black'], .02)); P.append(boxes('destl', [(0, -.055, 2.83, .8, .02, .13)], M['lampwin'], .01)); P.append(boxes('strip', [(0, -.03, 1.46, 2.2, .04, .05), (0, -.03, .84, 2.2, .04, .05)], M['steel']))
    P.append(boxes('coup', [(0, -.3, .5, .32, .65, .3), (0, -.62, .5, .5, .12, .42)], M['steel'], .04)); P.append(boxes('whee', [(s*.75, y_, .3, .12, .8, .6) for s in (-1, 1) for y_ in (2., 3.9)], M['steel'], .1))
    for s in (-1, 1):
        P.append(cyl('rim', (s*.78, -.05, 1.14), .17, .1, M['steel'], 'Y')); P.append(cyl('hl', (s*.78, -.11, 1.14), .125, .03, M['head'], 'Y'))
        l = light('SPOT', (s*.78, -.2, 1.14), 2600, (1, .86, .62), .1, (s*.5, -30, .0), 46, .8); P.append(l)
    for o in P:
        if o.parent is None: o.parent = E
    return E
def key(o, attr, kf, interp='BEZIER'):
    for f, v in kf: setattr(o, attr, v); o.keyframe_insert(attr, frame=f)
