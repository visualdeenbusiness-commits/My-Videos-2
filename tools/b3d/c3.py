from sets import *
from c1 import gun
from c2 import alarm, plate
def L068(D):   # a lone runner far down the tunnel
    M = am2(); tun(M, -6, 90, hz=.02); back(60, 26000, 1.4, .8); person(M, 'run', (.05, 9, Z), 1., 0, dur=D, path=[(0, (.05, 8, Z)), (D, (.05, 8 + 2.6*D, Z))]); camrun([(0, (-.5, 2.5, .8), (0, 20, 1.2)), (D, (-.3, 2.5 + 1.5*D, .9), (0, 26 + 2*D, 1.2))], 32, shake=.3)
def L069(D): M = am2(); stn(M, 0, 60, tint=GRN, le=30, sp=20); back(40, 7000, 2.4, 1.7, (-5.4, -2.6), (1, .84, .6), 6); a = person(M, 'idle', (-2.6, 10.5, PZ), 1.03, PI/2 + .3, cap='cap', coat=True, dur=D); gun(M, a); camrun([(0, (-2.9, 5.0, 1.35), (-2.8, 10.5, 1.95)), (D, (-2.3, 6.4, 1.4), (-2.7, 10.5, 2.0))], 32)
def L070(D):
    M = am2(); stn(M, 0, 60, tint=GRN, le=34, sp=20); back(40, 7000, 2.4, 1.7, (-5.4, -2.6), (1, .84, .6), 6); clock(M, (-2.0, 8.2, 2.72), 2, 56, .27); a = person(M, 'walk', (-2.9, 14, PZ), 1.03, PI, cap='cap', coat=True, dur=D, path=[(0, (-3.0, 11.5 + .95*D, PZ)), (D, (-3.0, 11.5, PZ))]); gun(M, a); camrun([(0, (-1.9, 4.6, 1.5), (-2.7, 12, 2.2)), (D, (-2.2, 5.4, 1.5), (-2.7, 12, 2.1))], 30)
def L071(D):
    M = am2(); stn(M, 0, 60, tint=GRN, le=30, sp=20); back(40, 6000, 2.4, 1.7, (-5.4, -2.6), (1, .84, .6), 6); a = person(M, 'walk', (-2.3, 9, PZ), 1.03, 0, cap='cap', coat=True, dur=D, path=[(0, (-2.6, 7.6, PZ)), (D, (-2.2, 7.6 + 1.2*D, PZ))]); camrun([(0, (-3.4, 3.8, 1.5), (-2.4, 12, 1.9)), (D, (-3.2, 4.3, 1.5), (-2.3, 13, 1.9))], 32)
def L072(D):
    M = am2(); tun(M, -6, 120, hz=.021); back(105, 60000, 1.4, .9); a = person(M, 'run', (.05, 6, Z), 1.03, 0, cap='cap', dur=D, speed=1.05, path=[(0, (.05, 6, Z)), (D, (.05, 6 + 3.6*D, Z))]); camrun([(0, (-.55, 2.6, .9), (0, 10, 1.2)), (D, (-.45, 2.6 + 3.3*D, 1.0), (0, 10 + 3.5*D, 1.2))], 28, shake=.6)
def L073(D):   # the others arrive with torches, the platform is empty
    M = am2(); stn(M, 0, 60, tint=GRN, le=24, sp=20); back(40, 5200, 2.4, 1.7, (-5.4, -2.6), (1, .84, .6), 6)
    for i, (x, v) in enumerate(((-3.2, 1.), (-2.1, .9))): a = person(M, 'walk', (x, 14, PZ), 1.0 + .03*i, PI, cap='cap', coat=True, dur=D, phase=i*.4, path=[(0, (x, 13.2, PZ)), (D*.55, (x, 13.2 - .55*D*v, PZ)), (D, (x, 13.0 - .55*D*v, PZ))]); gun(M, a)
    l = torch(M, (-2.9, 9.8, 2.2), (0, 4, .2), 700, cone=24); ktorch(l, [(0, (-2.9, 11.6, 2.2), (-3, 5, 1.)), (D*.5, (-2.9, 10, 2.2), (-.5, 5, .2)), (D*.75, (-2.9, 10, 2.2), (.6, 2.5, .3)), (D, (-2.9, 10, 2.2), (.2, 4, .2))]); camrun([(0, (-1.6, 3.2, 1.3), (-2.7, 11, 1.9)), (D, (-1.2, 3.8, 1.2), (-2.5, 11, 1.8))], 30)
def work(M, D, n=6, y0=12):
    for i in range(n): x = (-.75, .7, .05, -3.2, -4.3, .9)[i]; person(M, ('sneak_pose', 'agree', 'sad_pose')[i % 3], (x, y0 + i*1.5, Z), .97 + .02*(i % 4), (PI, .4, 2.4, PI/2, -PI/2, PI - .4)[i], coat=i % 2 == 0, dur=D, phase=i*.23, vox=.026)
def L074(D):
    M = am2(); tun(M, -6, 60, lamps=9., hz=.018); wallline(M, 9); back(40, 12000, 2.4, 1.0); work(M, D); [gun(M, person(M, 'idle', (x, y, Z), 1.03, h, cap='cap', coat=True, dur=D, phase=x)) for x, y, h in ((-1.35, 10.3, PI - .5), (1.45, 13.6, PI/2))]; camrun([(0, (-1.2, 3.4, 2.2), (-.3, 14, .9)), (D, (-.7, 5.2, 1.9), (-.3, 14, .9))], 28)
def L075(D): M = am2(); tun(M, -6, 60, hz=.02); back(34, 12000, 1.8, 1.2); person(M, 'sad_pose', (.0, 9.5, Z), 1., PI - .5, coat=True, dur=D, vox=.015); work(M, D, 3, 14); camrun([(0, (-.5, 6.4, 1.15), (0, 9.5, 1.3)), (D, (-.1, 7.3, 1.3), (0, 9.5, 1.42))], 34)
def L076(D):
    M = am2(); tun(M, -6, 60, hz=.02); back(46, 16000, 1.8, 1.2)
    for i, x in enumerate((-.75, .05, .8)): gun(M, person(M, 'walk', (x, 11 + i*.7, Z), 1.02, 0, cap='cap', coat=True, dur=D, phase=i*.31, path=[(0, (x, 10 + i*.7, Z)), (D, (x, 10 + i*.7 + 1.25*D, Z))]))
    person(M, 'headShake', (1.35, 6.8, Z), 1., .15, coat=True, dur=D); camrun([(0, (-.5, 3.4, 1.3), (.1, 14, 1.2)), (D, (-.3, 4.2, 1.35), (.2, 14, 1.2))], 30)
def L077(D):   # one metre from the painted line
    M = am2(); tun(M, -6, 50, lamps=8., hz=.014); wallline(M, 9.6, .38); boxes('gl', [(0, 9.6, -.11, 7.6, .38, .03)], M['paint']); light('SPOT', (-1.4, 9.0, 3.3), 900, (1, .88, .66), .2, (1.2, 10, .3), 70, .8); back(44, 14000, 1.5, .8); person(M, 'idle', (.1, 8.4, Z), 1., 0, coat=True, dur=D); camrun([(0, (-1.35, 6.4, .35), (.5, 9.5, .35)), (D, (-1.3, 6.6, .3), (.45, 9.6, .2))], 26)
def L078(D):
    M = am2(); tun(M, -6, 90, lamps=0, hz=.018); wallline(M, 9.6, .38); boxes('gl', [(0, 9.6, -.11, 7.6, .38, .03)], M['paint']); back(60, 40000, 1.5, .9); light('SPOT', (-1.4, 9.0, 3.3), 700, (1, .88, .66), .2, (1.2, 10, .3), 70, .8); t = D*.22; person(M, 'run', (.1, 8, Z), 1., 0, coat=False, dur=D, speed=1.1, path=[(0, (.1, 7.4, Z)), (t, (.1, 8.4, Z)), (t + .28, (.1, 9.5, Z + .5)), (t + .56, (.1, 10.6, Z)), (D, (.1, 10.6 + 3.9*(D - t - .56), Z))]); camrun([(0, (-1.3, 5.6, .5), (.3, 10, .9)), (D, (-.9, 6.6, .7), (.1, 14, 1.0))], 26, shake=.4)
def openair(M, D, bl=True, roof=True):   # Bornholmer Strasse at dusk: platform, tracks, fence, one lamp
    w = bpy.data.worlds[0] if bpy.data.worlds else bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.03, .05, .1, 1); bg.inputs[1].default_value = .5
    for i in range(40):
        f = i/39; m = mat('sk%d' % i, (0, 0, 0), emit=tuple(a*(1 - f)**1.6 + b*(1 - (1 - f)**1.6) for a, b in zip((1., .34, .1), (.015, .04, .12))), strength=.95); v = [(120*math.cos(k*PI/24), 20 + 120*math.sin(k*PI/24), -2 + 1.6*((i + q) + (i + q)**2/39)) for q in (0, 1) for k in range(48)]; mesh('sk', v, [(k, (k + 1) % 48, 48 + (k + 1) % 48, 48 + k) for k in range(48)], m)
    G = mat('gr', (.05, .045, .035), .95, bump=1.2, scale=20, col2=(.02, .02, .015)); boxes('g', [(0, 50, -.3, 160, 170, .2)], G); boxes('pl', [(-4.2, 14, .35, 5, 40, 1.1)], M['plat'], .02); roof and boxes('ro', [(-4.2, 16, 4.1, 5.6, 26, .22)], M['black']); boxes('ps', [(-4.2, 5 + i*5.5, 2.4, .18, .18, 3.3) for i in range(5)], M['steel'])
    for x in (0, 4.0): boxes('ra', [(x + s*.72, 40, -.1, .07, 100, .14) for s in (-1, 1)], M['rail']); boxes('sl', [(x, -6 + i*.65, -.19, 2.3, .24, .1) for i in range(110)], M['wood'])
    boxes('fp', [(7.2, 1 + i*2.4, 1.1, .1, .1, 2.7) for i in range(18)] + [(6.95, 1 + i*2.4, 2.6, .55, .05, .05) for i in range(18)], M['black']); boxes('fw', [(7.2, 21, .15 + i*.28, .018, 43, .018) for i in range(9)] + [(7.2, i*.28, 1.1, .014, .014, 2.3) for i in range(150)] + [(7.2 - .18*k, 21, 2.62, .018, 43, .018) for k in range(3)], M['black']); bl and boxes('bl', [(-40 + i*9, 95, 4 + (i*7 % 5), 7, 6, 11 + (i*5 % 7)*1.6) for i in range(12)], M['black']); boxes('tr', [(12, 6 + i*7, 2.6, .3, .3, 5.4) for i in range(5)], M['black']); haze(.0035, -5, 110)
    boxes('lm', [(2., 26, 2.6, .12, .12, 5.4), (1.6, 26, 5.2, 1., .2, .14)], M['black'])
def L080(D):
    M = am2(); openair(M, D); a = person(M, 'idle', (-2.6, 11, PZ), 1., -PI/2 + .2, cap='cap', coat=True, dur=D); gun(M, a); camrun([(0, (1.6, 4.5, .4), (-1.6, 12, 2.3)), (D, (.4, 6.4, .7), (-2.1, 11.5, 2.3))], 28)
def L081(D):
    M = am2(); openair(M, D, True, False); a = person(M, 'idle', (-3.0, 10.4, PZ), 1., -PI/2, cap='cap', coat=True, dur=D); b = person(M, 'agree', (-2.0, 10.9, PZ), .98, PI/2, cap='cap', coat=True, dur=D, phase=.4); gun(M, b); camrun([(0, (-.9, 5.6, 1.0), (-2.4, 11, 2.2)), (D, (-1.3, 6.6, 1.05), (-2.4, 11, 2.25))], 32)
def L082(D):
    M = am2(); openair(M, D); a = person(M, 'walk', (1, 8, -.24), 1., -PI/2 + .3, cap='cap', coat=True, dur=D, path=[(0, (.2, 8.2, -.24)), (D, (.2 + 1.15*D, 8.2 + .35*D, -.24))]); b = person(M, 'idle', (-2.2, 9, PZ), .98, -PI/2, cap='cap', coat=True, dur=D); gun(M, b); camrun([(0, (1.0, 3.4, -.02), (.2, 10, 1.3)), (D, (2.0, 4.6, -.02), (2.4, 10, 1.3))], 28)
def L083(D):
    M = am2(); openair(M, D); a = person(M, 'sneak_pose', (7.0, 9, 1.0), 1., -PI/2, cap='cap', dur=D, path=[(0, (6.7, 9, -.24)), (D*.25, (6.75, 9, .5)), (D*.5, (6.85, 9, 1.0)), (D, (7.05, 9, 1.75))]); camrun([(0, (2.8, 4.8, .3), (7.0, 9, 1.4)), (D, (3.6, 4.4, .3), (7.0, 9, 2.1))], 26)
def L084(D):   # only the rifle silhouette and two flashes, then the empty fence
    M = am2(); openair(M, D); b = person(M, 'idle', (-2.0, 9, PZ), .98, -PI/2, cap='cap', coat=True, dur=D, vox=.016); boxes('rf', [(-1.35, 8.8, 2.33, 1.25, .05, .07), (-1.75, 8.8, 2.25, .5, .06, .16)], M['black'], .01); t = D*.62; l = light('POINT', (-.55, 8.8, 2.35), 0, (1, .72, .35), .05); en(l, [(0, 0), (t, 0), (t + .04, 900), (t + .12, 0), (t + .3, 0), (t + .34, 900), (t + .42, 0)]); camrun([(0, (1.6, 5.4, 1.7), (-1.9, 9, 2.2)), (D, (1.0, 6.0, 1.8), (-1.7, 9, 2.25))], 34)
def capobj(M, p):
    cyl('cc', (p[0], p[1], p[2] + .1), .13, .1, M['black'], r2=.17); cyl('ct', (p[0], p[1], p[2] + .17), .17, .05, M['black'], r2=.15); cyl('cv', (p[0], p[1] - .13, p[2] + .05), .1, .02, M['black'])
def L085(D): M = am2(); openair(M, D, False); capobj(M, (6.3, 9, -.2)); light('AREA', (5, 13, 1.5), 60, (1, .6, .35), 2, (6.3, 9, 0)); camrun([(0, (5.6, 7.0, -.08), (6.5, 9.2, .06)), (D, (5.8, 7.4, -.08), (6.5, 9.2, .22))], 34, 3.2, 2.0)
def L086(D):   # grille after grille drops
    M = am2(); tun(M, -6, 60, hz=.022); back(46, 60000, 1.5, 1.0); light('AREA', (0, 3, 3.6), 60, (1, .84, .6), 2, (0, 8, 1)); wire(M, 1, 30, 1.35, .05, .2, .07)
    for i in range(5): g = grille(M, 0, -5.4, 1.9, 3.9); y = 21 - i*3.1; t = D*(.14 + .15*i); move(g, [(0, (0, y, 4.2)), (t, (0, y, 4.2)), (t + .3, (0, y, -.15)), (t + .36, (0, y, -.08)), (t + .42, (0, y, -.15))])
    camrun([(0, (-.3, 5.4, 1.1), (0, 20, 1.3)), (D, (-.2, 4.0, 1.1), (0, 20, 1.4))], 28, shake=.25)
# --- chapter 6 -----------------------------------------------------------------------------------------
def coach(M, y0=0, y1=9):   # inside a carriage; the window side is +x
    W = mat('wp', (.42, .27, .13), .45, bump=.15, scale=5, stretch=(1, .1, 1), col2=(.28, .16, .07)); C = mat('cl', (.55, .52, .45), .6); S = mat('se', (.13, .05, .04), .8, bump=.3, scale=30); L = mat('cil', (1, 1, 1), emit=(1, .84, .58), strength=2.4)
    boxes('ch', [(1.2, (y0 + y1)/2, .45, .08, y1 - y0, 1.), (1.2, (y0 + y1)/2, 2.05, .08, y1 - y0, .5)] + [(1.2, y0 + i*1.5, 1.4, .08, .22, .95) for i in range(int((y1 - y0)/1.5) + 1)], W, .01); boxes('ci', [(0, (y0 + y1)/2, 2.32, 2.6, y1 - y0, .06)], C); boxes('fl', [(0, (y0 + y1)/2, -.05, 2.6, y1 - y0, .06)], M['black']); boxes('bw', [(-1.25, (y0 + y1)/2, 1.1, .08, y1 - y0, 2.4)], W); boxes('sea', [(.88, y0 + .8 + i*1.5, .42, .55, 1.2, .1) for i in range(int((y1 - y0)/1.5))] + [(1.1, y0 + .8 + i*1.5, .72, .08, 1.2, .55) for i in range(int((y1 - y0)/1.5))], S, .03); boxes('cil', [(0, y0 + 1 + i*2.4, 2.27, .28, .7, .03) for i in range(int((y1 - y0)/2.4) + 1)], L)
    boxes('bar', [(.55, (y0 + y1)/2, 2.02, .035, y1 - y0, .035)] + [(.55, y0 + .1 + i*3, 1.1, .035, .035, 2.3) for i in range(int((y1 - y0)/3) + 1)], M['steel'])
    for i in range(int((y1 - y0)/2.4) + 1): light('AREA', (0, y0 + 1 + i*2.4, 2.2), 16, (1, .84, .6), .5, (0, y0 + 1 + i*2.4, 0))
def outside(M, D, v, guards=(), sta=None, dark=False, y0=-40, y1=120):   # the world that slides past the window
    r = R.random; T = []; wall = boxes('ow', [(5.6, 40, 1.5, .1, 260, 5)], M['conc'] if 'conc' in M else M['plat']); T.append(wall); T.append(boxes('op', [(2.6, y0 + i*3.2, 1.5, .24, .24, 5) for i in range(int((y1 - y0)/3.2))], M['plat']))
    if sta:
        a, b = sta; T += [boxes('pf', [(4.0, (a + b)/2, -.1, 3.2, b - a, .9)], M['plat']), boxes('tw', [(5.5, (a + b)/2, 1.8, .06, b - a, 3.6)], M['tile'])]
        for k in range(int((b - a)/5)): l = light('AREA', (4, a + 3 + k*5, 3.3), 95, (1, .82, .55), .7, (4, a + 4 + k*9, 0)); T.append(l)
        for x, y, h in guards: g = person(M, 'idle', (x, y, .35), 1.02, h, cap='cap', coat=True, dur=D, path=[(0, (x, y, .35)), (D, (x, y - v*D, .35))])
    for o in T: p = tuple(o.location); move(o, [(0, p), (D, (p[0], p[1] - v*D, p[2]))], True)
def rider(M, D, y, x=.86, fem=False, paper=False, h=1.): 
    P = person(M, 'idle', (x - .35, y, -.62), h, PI*0 - PI/2 + PI, coat=not fem, fem=fem, dur=D, phase=y*.13)
    if paper: boxes('np', [(x - .75, y + s*.17, 1.0, .03, .34, .46) for s in (-1, 1)], mat('np', (.6, .58, .5), .9, bump=.3, scale=40, stretch=(1, 1, 6), col2=(.18, .17, .15)))
    return P
def L087(D): M = am2(); tun(M, -6, 60, lamps=11., hz=.016); T = train(M, 20, -3.7, cars=3); move(T, [(0, (-3.7, 24, 0)), (D, (-3.7, 24 - 9*D, 0))], True); camrun([(0, (-.2, 1.5, .5), (-3.0, 12, 1.4)), (D, (.7, 1.9, .5), (-3.2, 7, 1.4))], 26)
def L088(D):   # last stop in the west: people on a bright platform, train waiting
    M = am2(); A = stn(M, 0, 50, tint=YEL, le=30); train(M, -4, 0, cars=3); [person(M, 'walk' if i % 2 else 'idle', (x, y, PZ), (1, .95, 1.02, .93, 1.)[i], (-PI/2, PI, PI - .2, -PI/2, 0)[i], coat=i % 2 == 0, fem=i in (1, 3), phase=i*.2, dur=D, path=[(0, (x, y, PZ)), (D, (x + (.5 if x < -2.4 else 0)*D*.5, y - (1.0*D if i in (1,) else 0), PZ))] if i % 2 else None, vox=.026) for i, (x, y) in enumerate(((-1.9, 9), (-3.0, 13), (-2.5, 15.5), (-3.5, 18), (-1.9, 12)))]; camrun([(0, (-3.6, 3.0, 1.75), (-1.6, 14, 1.7)), (D, (-3.0, 4.2, 1.75), (-1.4, 14, 1.7))], 26)
def L089(D): berlin(D, [(0, (.9, -1.9, 1.5), (.25, 1.25, 0)), (D, (.1, -.6, 1.1), (.15, 1.9, 0))], show=('U8',))
def L090(D):   # speedometer falls to 25
    M = am2(); boxes('d', [(0, 0, 0, 1.6, .12, 1.)], M['black'], .03); cyl('df', (0, -.07, 0), .36, .02, mat('dfa', (.02, .02, .022), .5), 'Y', 64); cyl('dr', (0, -.06, 0), .385, .02, M['steel'], 'Y', 64); W = mat('dw', (1, 1, 1), emit=(1, .86, .6), strength=2.2)
    A = lambda v: (-130 + v*260/60)*PI/180
    for k in range(13):
        a = A(k*5); o = boxes('t', [(0, 0, 0, .012 if k % 2 else .018, .006, .03 if k % 2 else .05)], W); o.location = (.315*math.sin(a), -.085, .315*math.cos(a)); o.rotation_euler = (0, a, 0)
        if k % 2 == 0: c = bpy.data.curves.new('n', 'FONT'); c.body = str(k*5); c.size = .062; c.align_x = c.align_y = 'CENTER'; c.materials.append(W); q = link(bpy.data.objects.new('n', c)); q.location = (.235*math.sin(a), -.083, .235*math.cos(a)); q.rotation_euler = (PI/2, 0, 0)
    n = boxes('nd', [(0, 0, .12, .014, .008, .3)], M['red'], .003); n.location = (0, -.1, 0); cyl('nh', (0, -.1, 0), .03, .03, M['steel'], 'Y')
    for t, v in ((0, 52), (D*.2, 50), (D*.6, 25), (D*.7, 24), (D*.8, 25), (D, 25)): n.rotation_euler = (0, A(v), 0); n.keyframe_insert('rotation_euler', frame=1 + t*FPS)
    l = light('AREA', (-1.2, -1.6, .9), 16, (1, .8, .5), .5, (0, 0, 0)); l2 = light('AREA', (1.6, -.8, .3), 5, (.5, .7, 1), .3, (0, 0, 0)); move(l2, [(i*.45, (1.6, -1.6 + (i % 2)*1.3, .3)) for i in range(int(D/.45) + 1)]); camrun([(0, (-.28, -1.35, -.12), (0, 0, 0)), (D, (.02, -1.0, -.03), (0, 0, .01))], 34, 3.2, 1.0, shake=.12)
def L091(D): M = am2(); M['tile'] = brickmat('tile2', PAL, tuple(c*.87 for c in PAL), (.06, .055, .045), 1., .3, .15, .22, .006, .4); coach(M, 0, 9); outside(M, D, 4.4, ((3.1, 17.5, PI/2), (3.3, 26, PI/2)), (4, 6 + 4.4*D*.8)); rider(M, D, 6.6, .95); camrun([(0, (-.75, 3.2, 1.45), (2.6, 6.4, 1.35)), (D, (-.55, 3.5, 1.45), (2.6, 6.6, 1.35))], 26, shake=.25)
def L092(D): M = am2(); M['tile'] = brickmat('tile2', ORG, tuple(c*.87 for c in ORG), (.06, .055, .045), 1., .3, .15, .22, .006, .4); coach(M, 0, 9); outside(M, D, 5.0, ((3.6, 14, PI/2),), (5, 5 + 5*D + 8)); camrun([(0, (-.35, 4.2, 1.42), (2.6, 5.6, 1.4)), (D, (-.1, 4.3, 1.42), (2.6, 5.7, 1.4))], 28, shake=.25)
def L093(D): M = am2(); coach(M, -2, 13); outside(M, D, 5.0); [rider(M, D, y, .95, f, p) for y, f, p in ((5.0, False, True), (6.7, True, False), (8.1, False, True), (9.8, False, True))]; person(M, 'idle', (-.3, 9.5, .0), 1., PI, coat=True, dur=D); camrun([(0, (-.8, 1.4, 1.35), (.5, 8, 1.1)), (D, (-.7, 2.4, 1.35), (.5, 8, 1.1))], 28, shake=.2)
def L094(D):   # the lamps in the carriage flicker, outside nothing but black
    M = am2(); coach(M, -2, 13); outside(M, D, .001); ls = [o for o in bpy.data.objects if o.type == 'LIGHT']; t = D*.35
    for l in ls: en(l, [(0, 16), (t, 16), (t + .08, 1), (t + .2, 14), (t + .3, .5), (t + .5, 10), (t + .6, 1.6), (D, 1.6)])
    strn(bpy.data.materials['cil'], [(0, 2.4), (t, 2.4), (t + .08, .1), (t + .2, 2), (t + .3, .05), (t + .5, 1.6), (t + .6, .16)]); [rider(M, D, y, .95, f, p) for y, f, p in ((5.4, True, False), (7.4, False, False))]; person(M, 'headShake', (-.3, 8.4, 0), 1., PI, coat=True, dur=D); camrun([(0, (-.75, 1.8, 1.35), (.4, 8, 1.15)), (D, (-.5, 3.0, 1.35), (.4, 8, 1.15))], 28)
def L095(D):   # outside: a lit train standing in the dark tunnel
    M = am2(); tun(M, -6, 60, hz=.018); train(M, 13, 0, cars=3); [en(l, [(0, 260)]) for l in bpy.data.objects if l.type == 'LIGHT' and l.data.type == 'SPOT']; camrun([(0, (-1.25, 3.6, .45), (-.1, 13, 1.7)), (D, (-1.0, 5.4, .5), (-.05, 13, 1.75))], 28)
def L096(D):
    M = am2(); tun(M, -6, 60, hz=.02); back(38, 13000, 2., .8)
    for i, (x, y) in enumerate(((.0, 9), (-.4, 10.8), (.45, 11.9), (0, 13.4), (-.3, 15))): person(M, 'walk', (x, y, Z), (1, .94, 1.02, .5, .97)[i], PI, coat=i in (0, 2, 4), fem=i == 1, child=i == 3, phase=i*.23, dur=D, vox=.026, path=[(0, (x, y + 1, Z)), (D, (x, y + 1 - .75*D, Z))])
    for x, y in ((-1.4, 8.6), (1.35, 11)): gun(M, person(M, 'walk', (x, y, Z), 1.03, PI, cap='cap', coat=True, dur=D, phase=.4, path=[(0, (x, y + 1, Z)), (D, (x, y + 1 - .75*D, Z))]))
    camrun([(0, (-.5, 2.2, .8), (0, 12, 1.2)), (D, (-.4, 1.2, .8), (0, 12, 1.2))], 28)
def L097(D): M = am2(); street(M, False, wet=.06); usign(M, (2.5, 6.4, 0)); haze(.012, -10, 40); back(36, 11000, 3.2, 1.2, (-4, 4), (1, .7, .42), 5); person(M, 'idle', (-2.4, 5.4, 0), 1., -1.0, coat=True, dur=D, vox=.016); person(M, 'idle', (-3.3, 5.0, 0), .94, -1.0, coat=True, dur=D, phase=.4, vox=.016); camrun([(0, (-2.2, .6, 1.3), (-.8, 7, 1.9)), (D, (-1.5, 1.2, 1.4), (-.6, 7, 1.9))], 28)
def L098(D):
    M = am2(); stn(M, 0, 60, tint=ORG, le=26, sp=10); back(44, 6000, 2.8, 1.8, (-5.4, -2.4), (1, .84, .6), 6); r = random.Random(3)
    for i in range(14): person(M, ('idle', 'headShake', 'agree')[i % 3], (r.uniform(-5.6, -1.8), 8 + i*.75, PZ), r.uniform(.92, 1.04), r.choice((-PI/2, PI, PI + .5, PI/2, 0)), coat=i % 2 == 0, fem=i % 4 == 1, phase=i*.17, dur=D, vox=.034)
    camrun([(0, (-3.4, 2.4, 2.5), (-3.3, 14, 1.6)), (D, (-3.0, 3.6, 2.35), (-3.2, 14, 1.6))], 28)
def L101(D): berlin(D, [(0, (-2.6, -4.2, 3.0), (-.1, .3, 0)), (D, (2.2, -4.4, 2.8), (0, .3, 0))], show=('U6', 'U8'), dead=True)
def L102(D): berlin(D, [(0, (-1.8, -3.4, 2.4), (-.4, .2, 0)), (D, (-.9, -1.4, 1.1), (-.33, .3, 0))], dead=True, hot='Friedrichstr')
def L103(D):   # two trains, one platform: people change from one to the other
    M = am2(); stn(M, 0, 60, tint=YEL, le=40, sp=10); train(M, 2, 0, cars=3)
    for i in range(6): x, y, s = (-4.6, -2.2, -3.6, -4.9, -2.6, -3.2)[i], 8 + i*1.5, (1, -1, 1, 1, -1, 1)[i]; person(M, 'walk', (x, y, PZ), (1, .94, 1.02, .97, 1, .93)[i], -PI/2*s, coat=i % 2 == 0, fem=i in (1, 5), phase=i*.27, dur=D, vox=.028, path=[(0, (x - s*.5*D*.5, y, PZ)), (D, (x + s*.5*D*.5, y, PZ))])
    camrun([(0, (-3.2, 2.2, 2.2), (-2.6, 12, 1.6)), (D, (-2.7, 3.2, 2.1), (-2.4, 12, 1.6))], 26)
def L104(D):   # farewell in front of a wall of light
    M = am2(); boxes('fl', [(0, 10, -.05, 30, 30, .1)], mat('fl', (.2, .19, .17), .15, bump=.1, wet=.4)); q = mat('gls', (1, 1, 1), emit=(1, .8, .52), strength=1.5); boxes('gw', [(-6.6 + i*1.65, 16, 2.6, 1.55, .05, 1.62) for i in range(9)] + [(-6.6 + i*1.65, 16, .9, 1.55, .05, 1.62) for i in range(9)] + [(-6.6 + i*1.65, 16, 4.3, 1.55, .05, 1.62) for i in range(9)], q); boxes('ce', [(0, 10, 5.2, 30, 30, .1)], M['black']); boxes('db', [(2.6, 14.6, 1.2, .12, 2.4, 2.4)], M['black']); haze(.01, -2, 20)
    a = person(M, 'sad_pose', (-.28, 9, 0), 1., -PI/2, coat=True, dur=D); b = person(M, 'sad_pose', (.26, 9.05, 0), .94, PI/2, fem=True, dur=D, phase=.4); person(M, 'idle', (-.95, 9.3, 0), .5, -PI/2, child=True, dur=D); [person(M, 'walk', (x, y, 0), 1., -PI/2*s, coat=True, dur=D, phase=x, path=[(0, (x, y, 0)), (D, (x + s*.9*D, y, 0))]) for x, y, s in ((-5, 13, 1), (6.4, 12, -1))]; camrun([(0, (-.9, 2.8, 1.1), (0, 9.5, 1.35)), (D, (.5, 4.0, 1.15), (0, 9.5, 1.3))], 30)
