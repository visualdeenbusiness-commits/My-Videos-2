from sil import *
PI = math.pi; Z = -.14; PZ = .915
def tun(M, y0=-6, y1=80, lamps=0, hz=.016, k=0.): tunnel(M, y0, y1, k=k, lamps=lamps); haze(hz, y0, y1)
def back(y=30, e=14000, z=1.1, tz=.9, xs=(-.78, .78), col=(1, .86, .62), ty=0): return [light('SPOT', (x, y, z), e, col, .1, (x*.4, ty, tz), 50, .8) for x in xs]
def stn(M, y0=0, y1=70, hz=.012, le=95, sp=10, tint=None, **k):
    if tint: M['tile'] = brickmat('tile2', tint, tuple(c*.87 for c in tint), (.06, .055, .045), 1., .3, .15, .22, .006, .4)
    A = station(M, y0, y1, le=le, sp=sp, **k); haze(hz, y0, y1); return A
YEL = (.55, .4, .12); BLU = (.12, .22, .36); GRN = (.13, .3, .2); ORG = (.5, .25, .1); PAL = (.5, .5, .44)
def torch(M, p, look, e=900, col=(1, .9, .7), cone=30): return light('SPOT', p, e, col, .04, look, cone, .7)
def ktorch(l, pts):
    pr = None
    for t, p, lk in pts:
        l.location = p; q = (Vector(lk) - Vector(p)).to_track_quat('-Z', 'Y'); e = q.to_euler('XYZ', pr) if pr else q.to_euler(); pr = e.copy(); l.rotation_euler = e; l.keyframe_insert('location', frame=1 + t*FPS); l.keyframe_insert('rotation_euler', frame=1 + t*FPS)
def en(l, pts):
    for t, v in pts: l.data.energy = v; l.data.keyframe_insert('energy', frame=1 + t*FPS)
def strn(m, pts):
    q = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for t, v in pts: q.default_value = v; q.keyframe_insert('default_value', frame=1 + t*FPS)
def fam(M, D, pts, clip='walk', ph=0., heading=0., z=Z, gap=1.0, who='mwfc', speed=1.):
    """Wendt, cousin's wife, cousin, child; pts = path of the leader; the others keep their offset"""
    off = dict(m=(0, 0), w=(-.62, -1.0*gap), f=(.5, -1.5*gap), c=(-.2, -1.15*gap)); c, s = math.cos(heading), math.sin(heading); out = {}
    for i, q in enumerate(who):
        ox, oy = off[q]; dx, dy = ox*c - oy*s, ox*s + oy*c; path = [(t, (x + dx, y + dy, zz)) for t, (x, y, zz) in pts]
        out[q] = person(M, clip, path[0][1], dict(m=1., w=.94, f=1.02, c=.5)[q], heading, coat=q in 'mf', fem=q == 'w', child=q == 'c', phase=ph + i*.27, speed=speed*(1.6 if q == 'c' else 1), dur=D, path=path)
    return out
def tail(T, M):   # the train seen from behind: red lamps, no beams
    for o in list(T.children):
        if o.type == 'LIGHT': bpy.data.objects.remove(o)
        elif o.name.startswith('hl'): o.data.materials.clear(); o.data.materials.append(M['red'])
def wallline(M, y, w=.35): return boxes('wl', [(2.02, y, 1.9, .03, w, 4.2), (-5.72, y, 1.9, .03, w, 4.2)], M['paint'])
def signal(M, y, x=-1.45, col='green'):
    boxes('sp', [(x, y, .9, .09, .09, 2.3)], M['steel']); boxes('sb', [(x, y, 2.1, .3, .22, .78)], M['black'], .03)
    for i, c in enumerate(('red', 'green')): cyl('s' + c, (x, y - .12, 2.28 - i*.34), .09, .03, M[c] if c == col else M['black'], 'Y')
    light('POINT', (x, y - .4, 2.1), 14, dict(green=(.1, 1, .45), red=(1, .04, .02))[col], .06)
def gate(M, y, up=0.):
    B = [(-1.85 + i*1.3, y, 1.9, 1.22, .16, 4.2) for i in range(-3, 4)]; o = boxes('gate', B, M['rust'], .02); r = boxes('rib', [(-1.85, y - .14, z, 7.8, .16, .16) for z in (.3, 1.3, 2.3, 3.3)] + [(-1.85 + i*1.3 + .65, y - .12, 1.9, .14, .14, 4.2) for i in range(-3, 3)], M['rust'], .02)
    v = [(-1.85 + i*.26, y - .23, z) for i in range(-14, 15) for z in (.3, 1.3, 2.3, 3.3)]; boxes('riv', [(a, b, c, .05, .05, .05) for a, b, c in v], M['steel'], .015); return o, r
def clock(M, p, hh, mm, r=.3):
    x, y, z = p; boxes('cb', [(x, y, z, r*2.3, .16, r*2.3)], M['black'], .03); cyl('cf', (x, y - .085, z), r, .01, M['face'], 'Y', 48); boxes('ch', [(x, y, z + r*1.6, .05, .05, r)], M['steel'])
    for i in range(12):
        a = i*PI/6; o = boxes('t', [(0, 0, 0, .012 if i % 3 else .024, .006, .05 if i % 3 else .075)], M['black']); o.location = (x + r*.86*math.sin(a), y - .095, z + r*.86*math.cos(a)); o.rotation_euler = (0, a, 0)
    H = []
    for a, L, w in ((2*PI*(hh % 12 + mm/60)/12, r*.55, .03), (2*PI*mm/60, r*.8, .02)):
        o = boxes('h', [(0, 0, L/2, w, .008, L*1.15)], M['black']); o.location = (x, y - .105, z); o.rotation_euler = (0, a, 0); H.append(o)
    return H
def wire(M, y0, y1, x, z=.1, r=.24, step=.09, m=None):
    c = bpy.data.curves.new('w', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .006; sp = c.splines.new('POLY'); n = int((y1 - y0)/step); sp.points.add(n - 1)
    for i, q in enumerate(sp.points): a = i*.62; q.co = (x + r*math.cos(a), y0 + i*step, z + r*math.sin(a), 1)
    c.materials.append(m or M['steel']); return link(bpy.data.objects.new('w', c))
def grille(M, y, x0=-1.6, x1=1.9, h=3.2): return boxes('gr', [(x0 + i*.16, y, h/2, .03, .03, h) for i in range(int((x1 - x0)/.16) + 1)] + [((x0 + x1)/2, y, .12 + i*.4, x1 - x0, .035, .05) for i in range(int(h/.4) + 1)], M['steel'])
def posters(M, y0, y1, x=2.03, cols=((.7, .12, .08), (.75, .55, .1), (.1, .3, .55), (.8, .78, .68), (.12, .42, .25)), dim=1.):
    for i, y in enumerate([y0 + k*2.6 for k in range(int((y1 - y0)/2.6))]):
        c = tuple(a*dim for a in cols[i % 5]); d = tuple(a*dim for a in cols[(i + 2) % 5]); boxes('po', [(x - .01, y, 1.75, .02, 1.25, 1.75)], mat('p', c, .6, bump=.1, scale=8, col2=tuple(a*.5 for a in c))); boxes('po2', [(x - .025, y + .1, 1.95, .02, .7, .5), (x - .025, y - .1, 1.2, .02, .9, .12), (x - .025, y - .1, 1.02, .02, .7, .06)], mat('p2', d, .6))
def street(M, lamps=True, wet=.12, hole=True, rows=2):
    G = mat('cob', (.13, .125, .115), .6, bump=1., scale=26, wet=wet, col2=(.04, .038, .035)); W = mat('house', (.2, .18, .15), .9, bump=.4, scale=2, col2=(.08, .07, .06)); WL = mat('winl', (1, 1, 1), emit=(1, .68, .3), strength=2.2); WD = mat('wind', (.02, .022, .03), .15)
    if hole: boxes('gr', [(-9.2, 10, -.1, 15, 60, .2), (8.7, 10, -.1, 14, 60, .2), (0, -8.5, -.1, 3.4, 23, .2), (0, 27.5, -.1, 3.4, 25, .2)], G)
    else: boxes('gr', [(0, 10, -.1, 34, 60, .2)], G)
    B, w1, w2 = [], [], []
    for s in (-1, 1):
        for i in range(6):
            h = R.uniform(9, 14); y = -8 + i*9; B.append((s*(13 + 4), y, h/2, 8, 8.8, h))
            for a in range(4):
                for b in range(int(h/2.8) - 1): (w1 if R.random() < .22 else w2).append((s*(13 - .02), y - 3.2 + a*2.1, 2.3 + b*2.8, .08, 1., 1.5))
    for i in range(5): h = R.uniform(9, 14); B.append((-14 + i*7.2, 44, h/2, 7, 6, h)); [(w1 if R.random() < .25 else w2).append((-16 + i*7.2 + a*2.1, 40.97, 2.3 + b*2.8, 1., .08, 1.5)) for a in range(3) for b in range(int(h/2.8) - 1)]
    boxes('ho', B, W); boxes('w1', w1, WL); boxes('w2', w2, WD)
    if hole:
        boxes('sh', [(0, 3.15 + 6 - 6, -1.6, 3.4, .1, 3.2)], M['tilep']); boxes('sw', [(s*1.65, 9, -1.6, .12, 12, 3.2) for s in (-1, 1)], M['tilep']); boxes('st', [(0, 3.4 + i*.34, -.12 - i*.17, 3.2, .36, .17) for i in range(18)], M['plat'], .01); boxes('ra', [(s*1.8, 9, .95, .06, 12.2, .06) for s in (-1, 1)] + [(s*1.8, 3 + k*1.5, .48, .05, .05, .95) for s in (-1, 1) for k in range(9)] + [(0, 15.1, .95, 3.6, .06, .06)], M['steel'])
    out = []
    if lamps:
        for x, y in ((-4.2, 5), (4.6, 17), (-4.4, 29)): boxes('lp', [(x, y, 2.1, .1, .1, 4.2), (x + .3, y, 4.2, .8, .16, .12)], M['black'], .02); boxes('lg', [(x + .5, y, 4.1, .5, .22, .08)], M['lamp']); out.append(light('SPOT', (x + .5, y, 4.0), 900, (1, .72, .4), .15, (x + .5, y, 0), 130, .9))
    light('AREA', (0, 10, 22), 500, (.35, .5, .9), 18, (0, 10, 0)); return out
def usign(M, p=(2.6, 3.2, 0), on=True):
    x, y, z = p; S = mat('us', (.02, .1, .5), .3, emit=(.03, .16, .9), strength=2.6 if on else 0); U = mat('uw', (1, 1, 1), emit=(1, 1, 1), strength=4 if on else .0)
    a = boxes('up', [(x, y, 1.5, .09, .09, 3.)], M['steel']); b = boxes('ub', [(x, y, 3.3, .95, .2, .95)], S, .03); c = bpy.data.curves.new('U', 'FONT'); c.body = 'U'; c.size = .95; c.align_x = c.align_y = 'CENTER'; c.extrude = .01; c.materials.append(U); q = link(bpy.data.objects.new('U', c)); q.location = (x, y - .115, 3.32); q.rotation_euler = (PI/2, 0, 0); l = light('POINT', (x, y - .7, 3.3), 60 if on else 0, (.35, .55, 1), .2); return S, U, l, (a, b, q)
def am2():
    M = am(); M['rust'] = mat('rust', (.24, .13, .07), .55, .6, bump=.6, scale=9, wet=.25, col2=(.07, .045, .035)); M['brickp'] = mat('brickp', (.3, .115, .07), .9, bump=.7, scale=14, col2=(.15, .06, .04)); M['paint'] = mat('paint', (.8, .8, .76), .6, bump=.2, scale=7, col2=(.45, .44, .4)); M['face'] = mat('face', (.85, .84, .78), .4, emit=(1, .92, .75), strength=.7); M['earth'] = mat('earth', (.16, .1, .06), .95, bump=1., scale=4, col2=(.05, .032, .02)); return M
# ---- 3D Berlin map with moods -------------------------------------------------------------------------
def berlin(D, cams, show=('U6', 'U8', 'S'), grow=None, die=None, relight=None, dead=False, waise=False, wall=True, wallfade=None, fade=None, bright=1., hot=None, lens=38):
    import json
    C = json.load(open(os.path.join(HERE, 'city_data.json'))); K = .01; P = lambda p: (p[0]*K, -p[1]*K); M = allmats()
    land = mat('land', (.09, .02, .016), .55, bump=.12, scale=12, col2=(.05, .012, .01)); west = mat('west', (.015, .07, .13), .55, bump=.12, scale=12, col2=(.01, .04, .08)); wt = mat('wt', (.005, .03, .06), .06); bE = mat('bE', (.2, .055, .045), .6); bW = mat('bW', (.05, .14, .22), .6); wm = mat('wl', (1, 1, 1), emit=(1, .86, .62), strength=1.1)
    def poly(nm, pts, z, h, m):
        c = bpy.data.curves.new(nm, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = h; sp = c.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
        for q, p in zip(sp.points, pts): q.co = (*P(p), 0, 1)
        c.materials.append(m); o = link(bpy.data.objects.new(nm, c)); o.location.z = z
    def line(nm, pts, z, r, m, cyc=False):
        c = bpy.data.curves.new(nm, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; sp = c.splines.new('POLY' if cyc else 'NURBS'); sp.points.add(len(pts) - 1)
        for q, p in zip(sp.points, pts): q.co = (*P(p), 0, 1)
        if not cyc: sp.order_u = 3; sp.use_endpoint_u = True
        c.materials.append(m); c.bevel_factor_mapping_end = 'SPLINE'; o = link(bpy.data.objects.new(nm, c)); o.location.z = z; return o
    boxes('bg', [(0, 0, -.55, 90, 90, .1)], mat('bg', (.02, .022, .026), .5)); poly('city', C['city'], -.12, .1, land); poly('west', C['west'], -.1, .1, west); line('spree', C['spree'], -.02, .11, wt)
    if wall: line('wall', C['west'] + C['west'][:1], .05, .03, wm, True)
    if wallfade: strn(wm, [(0, 1.1), (wallfade[0], 1.1), (wallfade[1], 0)])
    W = C['west']
    def inw(p):
        x, y = p; c = False; j = len(W) - 1
        for i in range(len(W)):
            (a, b), (e, f) = W[i], W[j]
            if (b > y) != (f > y) and x < (e - a)*(y - b)/(f - b) + a: c = not c
            j = i
        return c
    rr = random.Random(7); BE, BW = [], []; al = [q['p'] for k in ('U6', 'U8', 'S', 'WAISE') for q in C['lines'][k]]
    for i in range(9000):
        p = (rr.uniform(-520, 520), rr.uniform(-520, 420)); d = math.hypot(p[0] + 20, p[1])
        if rr.random() < (d/620)**1.2 or min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in al) < 13: continue
        h = rr.uniform(.03, .11)*(1.5 if rr.random() < .05 else 1); (BW if inw(p) else BE).append((p[0]*K, -p[1]*K, h/2, rr.uniform(.05, .13), rr.uniform(.05, .13), h))
    boxes('be', BE, bE); boxes('bw', BW, bW); cols = dict(U6=(.55, .08, 1.), U8=(1., .42, .02), S=(.04, 1., .16), X=(.04, 1., .16)); C['lines']['X'] = [{'n': 'Bornholmer Straße', 'p': C['pois']['Bornholmer Straße']}, {'n': 'Gesundbrunnen X', 'p': C['lines']['S'][0]['p']}]; gh = []
    for k in [k for k in cols if k in show or (k == 'X' and 'S' in show)]:
        m = mat('ln' + k, cols[k], emit=cols[k], strength=.8*bright); o = line(k, [q['p'] for q in C['lines'][k]], .17, .035, m)
        if grow:
            t0, dt = grow; i = ['U6', 'U8', 'S', 'X'].index(k); t0 += min(i, 2)*dt
            for t, v in ((0, 0), (t0, 0), (t0 + 1.7, 1)): o.data.bevel_factor_end = v; o.data.keyframe_insert('bevel_factor_end', frame=1 + t*FPS)
        if fade: strn(m, [(0, .8), (fade[0], .8), (fade[1], .02)]); [setattr(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'], 'default_value', (.03, .03, .03, 1))]
        for q in C['lines'][k]:
            g = (not inw(q['p']) or 'Potsdamer' in q['n'] or 'Bornholmer' in q['n']) and 'Friedrichstr' not in q['n']; mm = mat('st', (.02, .02, .02), .4, emit=(1, .85, .55), strength=0 if g and (dead or relight) else 2.4); x, y = P(q['p']); cyl('st', (x, y, .2), .06, .09, mm, seg=20)
            if fade: strn(mm, [(0, 2.4), (fade[0], 2.4), (fade[1], 0)])
            if hot and hot in q['n']: strn(mm, [(0, 2.4), (.6, 2.4), (.9, 12), (1.6, 6), (D, 6)]); light('POINT', (x, y, .5), 3, (1, .8, .5), .05)
            if g: gh.append((q['p'][1], mm, q['n']))
    gh.sort(key=lambda a: a[0])
    if die: a, b = die; [strn(mm, [(0, 2.4), (a + i*(b - a)/len(gh), 2.4), (a + i*(b - a)/len(gh) + .06, 14), (a + i*(b - a)/len(gh) + .16, 0)]) for i, (_, mm, n) in enumerate(gh)]
    if relight: a, b = relight; [strn(mm, [(0, 0), (a + i*(b - a)/len(gh), 0), (a + i*(b - a)/len(gh) + .08, 16), (a + i*(b - a)/len(gh) + .4, 3)]) for i, (_, mm, n) in enumerate(gh)]
    if waise:
        m = mat('wa', (1, .85, .1), emit=(1, .8, .08), strength=2.); o = line('wa', [q['p'] for q in C['lines']['WAISE']], .17, .03, m)
        for t, v in ((0, 0), (waise[0], 0), (waise[1], 1)): o.data.bevel_factor_end = v; o.data.keyframe_insert('bevel_factor_end', frame=1 + t*FPS)
    light('AREA', (-6, 5, 9), 900, (.75, .85, 1.), 5, (0, 0, 0)); light('AREA', (7, -3, 5), 380, (1, .7, .45), 3, (0, 0, 0)); camrun(cams, lens)
