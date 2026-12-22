from sets import *
def L033(D): M = am2(); stn(M, 0, 60, tint=ORG, le=170); posters(M, 3, 40); boxes('nb', [(2.02, 11.2, 2.75, .04, 3.2, .5)], M['paint']); camrun([(0, (-1.0, 2.6, 1.65), (2.0, 7.5, 1.8)), (D, (-.9, 2.6 + .75*D, 1.65), (2.0, 7.5 + .75*D, 1.8))], 28)
def L035(D):   # the name board is unscrewed and falls, the light fails
    M = am2(); A = stn(M, 0, 40, tint=ORG, le=150); posters(M, 3, 9); posters(M, 14.5, 30); b = boxes('nb', [(0, 0, 0, .05, 3.0, .7), (-.03, 0, 0, .02, 2.8, .5)], M['paint'], .01); b.location = (2.0, 11.2, 2.0); t = D*.45
    for tt, z, r in ((0, 2.0, 0), (t, 2.0, 0), (t + .12, 1.96, .22), (t + .6, 1.7, .34), (t + 1.02, .05, .7), (t + 1.1, .12, .66), (t + 1.2, .05, .68)): b.location.z = z; b.rotation_euler.x = r; b.keyframe_insert('location', frame=1 + tt*FPS); b.keyframe_insert('rotation_euler', frame=1 + tt*FPS)
    for i, l in enumerate(A): en(l, [(0, 150), (t + 1.1, 150), (t + 1.16, 20), (t + 1.24, 130), (t + 1.32, 14 if i % 2 else 34)])
    camrun([(0, (-1.55, 8.4, 1.55), (2, 11.4, 1.95)), (D, (-1.0, 9.0, 1.5), (2, 11.3, 1.55))], 28)
def L036(D):   # slabs close the staircase from above, then bricks seal the way
    M = am2(); street(M, True); light('SPOT', (-3, -2, 5.5), 2600, (1, .85, .6), .2, (0, 8, 0), 60, .8)
    for i in range(6): s = boxes('slab', [(0, 0, 0, 3.75, 1.92, .22)], M['plat'], .03); y = 4.2 + i*1.98; t = D*(.06 + .085*i); move(s, [(0, (0, y, 5.5)), (t, (0, y, 5.5)), (t + .55, (0, y, .14)), (t + .62, (0, y, .17)), (t + .7, (0, y, .14))])
    for r in range(8):
        for c in range(9): b = boxes('br', [(0, 0, 0, .4, .22, .19)], M['brickp'], .01); x = -1.72 + c*.43 + (.2 if r % 2 else 0); t = D*(.56 + .045*r) + c*.018; move(b, [(0, (x, 2.95, 3 + r)), (t, (x, 2.95, 1.6 + r*.2)), (t + .16, (x, 2.95, .1 + r*.2)), (D + 1, (x, 2.95, .1 + r*.2))]); [setattr(b, 'hide_render', v) or b.keyframe_insert('hide_render', frame=max(1, int(1 + f*FPS))) for f, v in ((0, True), (t, False))]
    camrun([(0, (3.6, -3.6, 3.7), (0, 7, 0)), (D*.55, (1.6, -4.0, 2.6), (0, 6.5, .1)), (D, (-1.0, -3.0, 1.35), (0, 5, .8))], 28)
def L037(D):
    M = am2(); street(M, True, hole=False); S, U, l, O = usign(M, (.4, 6, 0)); t = D*.35
    for q, a in ((S, 2.6), (U, 4.)): strn(q, [(0, a), (t, a), (t + .06, .1), (t + .16, a), (t + .24, .1), (t + .5, a*.8), (t + .56, 0)])
    en(l, [(0, 60), (t, 60), (t + .06, 3), (t + .16, 60), (t + .24, 3), (t + .5, 45), (t + .56, 0)])
    for o in O: move(o, [(0, tuple(o.location)), (D*.62, tuple(o.location)), (D*.86, (o.location.x, o.location.y, o.location.z - 4.6))])
    person(M, 'walk', (-6, 10, 0), 1., -PI/2, coat=True, dur=D, path=[(0, (-5.5, 10, 0)), (D, (-5.5 + 1.3*D, 10, 0))]); back(38, 5000, 2.5, 1.8, (-3, 3), (1, .7, .4), 6); camrun([(0, (-1.3, .4, 1.1), (.35, 6, 2.6)), (D, (-.7, .9, 1.2), (.3, 6, 2.0))], 26)
def L038(D):   # feet over a ventilation grating, light sweeps up from below
    M = am2(); street(M, True, hole=False, wet=.08); boxes('pit', [(0, 7, .012, 2.7, 2.7, .02)], M['black']); boxes('gg', [(-1.3 + i*.09, 7, .035, .02, 2.6, .05) for i in range(30)] + [(0, 5.75 + k*.62, .035, 2.6, .03, .05) for k in range(5)], M['steel']); q = mat('ug', (1, 1, 1), emit=(1, .75, .4), strength=0); g = boxes('ugl', [(0, 7, .02, 2.6, 2.6, .01)], q); l = [light('SPOT', (x, 7, .05), 0, (1, .78, .45), .2, (x*1.2, 7.2, 4), 70, .9) for x in (-.7, .7)]; t = D*.55
    strn(q, [(0, 0), (t, .05), (t + .5, 5), (t + 1.0, 1.5), (t + 1.3, 6), (t + 1.7, 1.2), (t + 2., 4), (t + 2.6, 0)])
    for k in l: en(k, [(0, 0), (t, 10), (t + .5, 1100), (t + 1.0, 300), (t + 1.3, 1200), (t + 1.7, 250), (t + 2., 900), (t + 2.6, 0)])
    haze(.012, -2, 30); back(30, 6000, 3, 1.2, (-4, 3), (1, .7, .4), 5)
    for i, (x, y, s) in enumerate(((-3.2, 6.6, 1), (3.6, 7.6, -1), (-6.5, 8.2, 1))): person(M, 'walk', (x, y, .05), 1., -PI/2*s, coat=i != 1, fem=i == 1, phase=i*.3, dur=D, path=[(0, (x, y, .05)), (D, (x + s*1.25*D, y, .05))])
    camrun([(0, (-.9, 3.4, .32), (.1, 7.2, .75)), (D, (-.3, 3.7, .3), (.1, 7.2, .7))], 26)
def L040(D): berlin(D, [(0, (.4, -6.6, 4.8), (-.3, .2, 0)), (D, (-1.2, -5.0, 3.9), (-.2, .4, 0))], fade=(D*.28, D*.62))
def L041(D): berlin(D, [(0, (-3.6, -4.8, 3.2), (-.4, .5, 0)), (D, (-2.0, -3.6, 2.3), (-.1, .5, 0))], dead=True)
def L042(D): M = am2(); stn(M, 0, 90, tint=PAL, le=150, sp=12); camrun([(0, (-2.7, 1.0, 1.7), (-3.4, 40, 1.8)), (D, (-2.7, 1. + 1.1*D, 1.6), (-3.4, 40, 1.8))], 24)
def L043(D): berlin(D, [(0, (2.6, -3.2, 2.6), (.1, .4, 0)), (D, (.6, -5.6, 4.6), (-.2, .4, 0))], die=(.25, D*.8))
def L044(D):   # one wall: people waiting on the bright side, the western train on the dark one
    M = am2(); A = stn(M, 0, 40, tint=GRN, le=30, sp=20); boxes('wall', [(-2.15, 20, 2.2, .24, 40, 3.1)], M['brick']); light('AREA', (-4.4, 9, 3.45), 90, (1, .86, .62), 3, (-4.4, 9, 0)); light('AREA', (-4.4, 17, 3.45), 90, (1, .86, .62), 3, (-4.4, 17, 0)); l0 = light('AREA', (-9.6, 11, 1.8), 160, (1, .85, .6), 5, (-3, 11, 1.8))
    for i, (x, y) in enumerate(((-3.3, 8.6), (-4.3, 9.8), (-3.0, 11.6), (-3.9, 13.2), (-3.2, 14.6))): person(M, 'idle', (x, y, PZ), (1, .95, 1.03, .96, .5)[i], -PI/2 + .4*(i % 3 - 1), coat=i in (0, 2), fem=i in (1, 3), child=i == 4, phase=i*.21, dur=D, vox=.026)
    T = train(M, 0, 0, cars=3); move(T, [(0, (0, 44, 0)), (D*.3, (0, 40, 0)), (D, (0, 40 - 7.2*D*.7, 0))]); cp = [(0, (-5.6, 5.6, 1.7), (-3.4, 12, 1.7)), (D*.4, (-4.6, 4.2, 1.85), (-2.8, 12, 1.7)), (D*.7, (-2.1, 1.3, 2.4), (-1.7, 12, 1.7)), (D, (-1.2, 1.2, 2.2), (-1.0, 12, 1.6))]; camrun(cp, 26)
def L047(D):   # six walls, one behind the other, then a steel grille
    M = am2(); stn(M, 0, 40, tint=BLU, le=70, sp=20); wx = 5.4
    for i in range(6):
        y = 16.5 - i*1.75; w = boxes('w', [(-4.1, 0, 1.4, wx, .24, 2.8)], M['brick'] if i % 2 else M['plat'], .01); t = D*(.3 + .075*i); move(w, [(0, (0, y, -2.2)), (t, (0, y, -2.2)), (t + .42, (0, y, .92))])
    g = grille(M, 0, -6.8, -1.4, 2.8); g.data.transform(__import__('mathutils').Matrix.Translation((0, 0, .9))); t = D*.82; move(g, [(0, (0, 5.4, 3.2)), (t, (0, 5.4, 3.2)), (t + .3, (0, 5.4, 0)), (t + .36, (0, 5.4, .06)), (t + .42, (0, 5.4, 0))]); light('SPOT', (-2.6, 1.0, 2.6), 1500, (1, .84, .6), .2, (-4.1, 9, 1.8), 60, .8); camrun([(0, (-1.7, 2.2, 3.1), (-4.3, 15, 1.6)), (D*.6, (-2.0, 1.7, 2.7), (-4.1, 11, 1.8)), (D, (-2.5, .4, 2.0), (-4.0, 9, 1.85))], 26)
def L048(D): M = am2(); stn(M, 0, 90, tint=PAL, le=44, sp=20); camrun([(0, (-3.2, 2., 1.0), (-3.6, 30, 1.7)), (D, (-3.2, 2. + .7*D, 1.0), (-3.6, 34, 1.7))], 30)
def L049(D): M = am2(); tun(M, -6, 90, hz=.015); back(60, 15000, 1., .4); camrun([(0, (.1, .2, .16), (.0, 9, .02)), (D, (.0, .2 + 2.1*D, .14), (.0, 14 + 2.1*D, .1))], 24)
def L050(D): M = am2(); tun(M, -6, 110, hz=.02); back(80, 60000, 1.4, .9, (-.6, .6), (.75, .88, 1.)); person(M, 'idle', (.1, 9.5, Z), 1., 0, coat=True, dur=D); camrun([(0, (-.7, 3.6, .7), (.1, 40, 1.35)), (D, (-.35, 5.6, 1.0), (.05, 40, 1.35))], 30)
def L051(D):   # the second border is painted on
    M = am2(); tun(M, -4, 30, lamps=7., hz=.014); w = boxes('wl', [(2.02, 0, 0, .03, .38, 4.2)], M['paint']); w2 = boxes('wl2', [(-1.85 + 0, 0, 4.06, 7.6, .38, .03)], M['paint'])
    for o in (w,): o.location = (0, 8.5, 1.9); [(setattr(o, 'scale', (1, 1, v)), setattr(o, 'location', (0, 8.5, 4. - 2.1*v)), o.keyframe_insert('scale', frame=1 + t*FPS), o.keyframe_insert('location', frame=1 + t*FPS)) for t, v in ((0, .01), (D*.42, .01), (D*.42 + 1.3, 1))]
    w2.location = (0, 8.5, 0); [(setattr(w2, 'scale', (v, 1, 1)), w2.keyframe_insert('scale', frame=1 + t*FPS)) for t, v in ((0, .001), (D*.42 + 1.1, .001), (D*.42 + 1.9, 1))]; light('SPOT', (-1.2, 2, 2.2), 1900, (1, .88, .66), .2, (2, 8.5, 1.8), 50, .9); camrun([(0, (-1.0, 3.2, 1.5), (1.4, 9, 1.6)), (D, (-.2, 4.6, 1.6), (1.9, 8.8, 1.8))], 28)
def L053(D):   # two guards who must not know each other
    M = am2(); stn(M, 0, 60, tint=BLU, le=30, sp=20); back(40, 8000, 2.2, 1.7, (-5.4, -2.8), (1, .84, .6), 6); a = person(M, 'idle', (-5.3, 11, PZ), 1.02, PI - .3, cap='cap', coat=True, dur=D); b = person(M, 'idle', (-2.9, 10.4, PZ), 1., PI + .3, cap='cap', coat=True, dur=D, phase=.5); gun(M, a); gun(M, b)
    e = b[0]; [(setattr(e, 'rotation_euler', (0, 0, v)), e.keyframe_insert('rotation_euler', frame=1 + t*FPS)) for t, v in ((0, 2*PI + .3), (D*.55, 2*PI + .3), (D*.72, 2*PI - 1.05), (D, 2*PI - 1.05))]; camrun([(0, (-4.2, 4.4, 1.45), (-4.1, 11, 1.8)), (D, (-3.7, 5.8, 1.5), (-4.0, 11, 1.85))], 30)
from c1 import gun
def L055(D):   # side view: food through a gap in the grille
    M = am2(); stn(M, 2, 40, tint=GRN, le=14, sp=20); G = grille(M, 0, -6.8, -1.7, 2.8); G.location = (0, 12, .9); light('AREA', (-5.0, 12, 3.3), 170, (1, .82, .55), 3.4, (-7.5, 12, 1.6)); light('SPOT', (-8.2, 12, 1.9), 900, (1, .84, .6), .5, (-3, 12, 2.0), 95, .9)
    person(M, 'idle', (-4.3, 13.0, PZ), 1., PI, coat=True, dur=D); g = person(M, 'idle', (-4.3, 11.0, PZ), 1.03, 0, cap='cap', coat=True, dur=D, phase=.3); boxes('shl', [(-3.95, 12, 1.93, .5, 1.5, .04)], M['black']); b = boxes('box', [(0, 0, 0, .26, .3, .15), (0, 0, .11, .05, .2, .06)], M['black'], .03); move(b, [(0, (-3.95, 12.62, 2.03)), (D*.25, (-3.95, 12.6, 2.03)), (D*.7, (-3.95, 11.4, 2.03)), (D, (-3.95, 11.36, 2.03))]); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if 0]; camrun([(0, (-.1, 12.7, 2.0), (-4.2, 12.1, 2.1)), (D, (-.8, 12.3, 2.05), (-4.2, 12.0, 2.12))], 34)
def L056(D):   # from inside: the platform seen through the slit, a train passes
    M = am2(); stn(M, 0, 40, tint=PAL, le=70); T = train(M, 0, 0, cars=2); move(T, [(0, (0, 40, 0)), (D, (0, 40 - 7.4*D, 0))], True); boxes('in', [(-2.6, 14, .8, .2, 4, 2.84), (-2.6, 14, 3.0, .2, 4, 1.3), (-2.6, 12.55, 2.25, .2, 1.4, .4), (-2.6, 15.45, 2.25, .2, 1.4, .4)], M['brick']); person(M, 'idle', (-3.75, 13.5, PZ), 1.02, -PI/2, cap='cap', coat=True, dur=D); camrun([(0, (-4.9, 14.25, 2.28), (-2.6, 14.1, 2.28)), (D, (-4.2, 14.2, 2.27), (-1.6, 14.4, 2.2))], 26)
def L057(D):   # wire along the edge, thorn mats grow out of the ballast
    M = am2(); stn(M, 0, 50, tint=BLU, le=80); back(44, 8000, 1.5, .6, (-.7, .9)); wire(M, 1, 40, -1.35, .75, .2, .07); wire(M, 1, 40, -1.42, .45, .2, .07); v, f = [], []
    for i in range(1500): x, y = R.uniform(1.0, 1.75), R.uniform(3, 14); a, h = R.uniform(0, 6.28), R.uniform(.1, .17); k = len(v); dx, dy = .012*math.cos(a), .012*math.sin(a); lx, ly = R.uniform(-.05, .05), R.uniform(-.05, .05); v += [(x + dx, y + dy, 0), (x - dx, y - dy, 0), (x - dy, y + dx, 0), (x + lx, y + ly, h)]; f += [(k, k+1, k+3), (k+1, k+2, k+3), (k+2, k, k+3)]
    s = mesh('sp', v, f, M['rail']); m = boxes('mat', [(1.38, 8.5, -.02, .85, 11.2, .05)], M['black']); [move(o, [(0, (0, 0, -.42)), (D*.5, (0, 0, -.42)), (D*.5 + .7, (0, 0, -.12))]) for o in (s, m)]; camrun([(0, (.2, 1.6, .55), (-1.3, 7, .6)), (D*.5, (.4, 2.2, .5), (-.6, 8, .4)), (D, (.65, 2.8, .32), (1.3, 7, .02))], 30)
def plate(M, y): b = boxes('pl', [(0, y, -.05, 1.3, .62, .05)], M['rust'], .01); boxes('plb', [(s*.5, y, -.11, .08, .5, .08) for s in (-1, 1)], M['steel']); boxes('cab_', [(.78, y, -.09, .35, .03, .03)], M['cable']); return b
def alarm(M, D, t, p=(1.9, 9, 2.6), e=900):
    q = mat('al', (1, .05, .02), emit=(1, .04, .02), strength=0); cyl('ab', p, .09, .16, q, 'Z'); L = light('SPOT', p, 0, (1, .03, .015), .06, (0, 9, 1), 75, .6); L2 = light('POINT', (p[0] - .2, p[1], p[2]), 0, (1, .03, .015), .06); n = int((D - t)*12); en(L, [(0, 0), (t, 0), (t + .05, e)]); en(L2, [(0, 0), (t, 0), (t + .05, e*.12)]); strn(q, [(0, 0), (t, 0), (t + .05, 14)])
    for i in range(n): L.rotation_euler = (PI/2 - .25, 0, i*.62); L.keyframe_insert('rotation_euler', frame=1 + (t + i/12)*FPS)
    lin(L)
def L058(D):
    M = am2(); tun(M, -4, 40, hz=.018); back(30, 9000, 1.3, .3); b = plate(M, 7); t = D*.62; P = person(M, 'walk', (.05, 5, Z), 1., 0, coat=True, dur=D, path=[(0, (.05, 7.0 - 1.25*t, Z)), (D, (.05, 7.0 + 1.25*(D - t), Z))]); move(b, [(0, (0, 0, 0)), (t, (0, 0, 0)), (t + .06, (0, 0, -.035))]); alarm(M, D, t + .08, (1.9, 9.5, 2.5), 1600); camrun([(0, (-.95, 4.9, .22), (.05, 7.3, .12)), (D, (-.8, 5.2, .2), (.05, 7.3, .3))], 30)
def L059(D, who=False):   # three beams, one above the other
    M = am2(); tun(M, -4, 60, hz=.03); q = mat('bm', (1, .05, .02), emit=(1, .04, .02), strength=16); B = []
    boxes('po', [(s, 9, .75, .1, .1, 1.8) for s in (-1.55, 1.85)], M['black'], .01)
    for i, z in enumerate((.35, .85, 1.35)): b = boxes('be', [(.15, 9, z, 3.3, .014, .014)], q); t = D*.35 + i*.35; b.scale.y = b.scale.z = 1; [(setattr(b, 'hide_render', v), b.keyframe_insert('hide_render', frame=max(1, int(1 + f*FPS)))) for f, v in ((0, True), (t, False))]; l = light('POINT', (0, 8.9, z), 0, (1, .04, .02), .3); en(l, [(0, 0), (t, 0), (t + .08, 5)])
    light('SPOT', (-1.2, -2, 2.4), 700, (1, .86, .62), .2, (0, 12, .5), 45, .9); camrun([(0, (-1.0, 4.6, 1.0), (.2, 9, .85)), (D, (-.4, 5.6, .95), (.2, 9, .85))], 30); return M
def L060(D):
    M = am2(); tun(M, -4, 90, hz=.024); q = mat('bm', (1, .05, .02), emit=(1, .04, .02), strength=16); boxes('po', [(s, 9, .75, .1, .1, 1.8) for s in (-1.55, 1.85)], M['black'], .01); T = train(M, 0, 0, cars=1); a, b = D*.12, D*.46; move(T, [(0, (0, 9 + 11*a, 0)), (b, (0, 9 - 11*(b - a), 0)), (b + .02, (0, 300, 0))], True); en(back(50, 9000, 1.3, .8)[0], [(0, 0), (b, 0), (b + .2, 9000)])
    for i, z in enumerate((.35, .85, 1.35)):
        o = boxes('be', [(.15, 9, z, 3.3, .014, .014)], q); hid = [(0, False), (a, True), (a + 1.42, False)] + ([(D*.74, True)] if i < 2 else []); [(setattr(o, 'hide_render', v), o.keyframe_insert('hide_render', frame=max(1, int(1 + f*FPS)))) for f, v in hid]
    h = boxes('hb', [(-.85, 9, z, 1.3, .014, .014) for z in (.35, .85)], q); [(setattr(h, 'hide_render', v), h.keyframe_insert('hide_render', frame=max(1, int(1 + f*FPS)))) for f, v in ((0, True), (D*.74, False))]
    person(M, 'walk', (.15, 14, Z), .92, PI, coat=True, dur=D, path=[(0, (.15, 9 + 1.3*D*.74, Z)), (D*.74, (.15, 9.05, Z)), (D, (.15, 8.7, Z))]); alarm(M, D, D*.76, (1.9, 11, 2.6), 1500); camrun([(0, (-2.75, 4.0, 1.15), (-.1, 9, 1.0)), (D, (-2.7, 4.7, 1.1), (0, 9, .95))], 30)
def L061(D):
    M = am2(); tun(M, -4, 40, hz=.018); back(30, 5000, 1.3, .4); t = D*.55; l = light('POINT', (1.28, 6.2, .24), 0, (.45, .65, 1.), .02); en(l, [(0, 0), (t, 0)] + [(t + i*.05, R.choice((0, 260, 60, 420, 10))) for i in range(1, 22)] + [(t + 1.15, 0)]); q = mat('spk', (1, 1, 1), emit=(.55, .75, 1.), strength=0); strn(q, [(0, 0), (t, 0)] + [(t + i*.05, R.choice((0, 40, 10, 60))) for i in range(1, 22)] + [(t + 1.15, 0)]); sk = boxes('spk', [(1.28 + R.uniform(-.12, .12), 6.2 + R.uniform(-.14, .14), .2 + R.uniform(-.02, .16), .008, .008, R.uniform(.02, .1)) for _ in range(26)], q); [(setattr(sk, 'hide_render', v), sk.keyframe_insert('hide_render', frame=max(1, int(1 + f*FPS)))) for f, v in ((0, True), (t, False), (t + 1.15, True))]; camrun([(0, (.55, 3.4, .5), (1.25, 7, .1)), (D, (.8, 4.4, .38), (1.28, 7, .12))], 32, 3.5, 2.4)
def L062(D):
    M = am2(); tun(M, -6, 80, lamps=16., hz=.017); back(50, 12000); signal(M, 10.5); person(M, 'walk', (.1, 5, Z), 1., 0, coat=True, dur=D, path=[(0, (.1, 5, Z)), (D, (.1, 5 + 1.15*D, Z))]); camrun([(0, (-.6, 1.8, 1.0), (0, 12, 1.2)), (D, (-.4, 1.8 + .85*D, 1.2), (0, 12 + D, 1.25))], 30)
def L063(D):   # he leaves the three of them in the dark
    M = am2(); tun(M, -6, 40, hz=.02); gate(M, 17); fam(M, D, [(0, (.1, 16.4, Z)), (D, (.1, 16.4, Z))], 'idle', who='wfc', heading=0); P = person(M, 'walk', (.6, 13, Z), 1., PI, coat=True, dur=D, path=[(0, (.55, 13.4, Z)), (D, (.45, 13.4 - 1.2*D, Z))]); l = light('POINT', (.5, 14.4, 1.7), 90, (1, .85, .6), .2); move(l, [(0, (.5, 14.6, 1.7)), (D, (.45, 14.6 - 1.2*D, 1.7))], True); en(l, [(0, 150), (D, 50)]); light('POINT', (-1.2, 16.3, 1.2), 9, (1, .8, .55), .1); camrun([(0, (-.8, 6.2, 1.0), (0, 16, 1.2)), (D, (-.95, 4.6, 1.0), (.1, 16, 1.15))], 30)
def L064(D):
    M = am2(); street(M, True, wet=.06); usign(M, (3.3, 8.5, 0)); haze(.012, -10, 40); back(36, 9000, 3.2, 1.2, (-4, 4), (1, .7, .42), 5); person(M, 'walk', (-1, 14, 0), 1., 2.75, coat=True, dur=D, path=[(0, (-3.2, 15.5, 0)), (D, (-3.2 + .42*D, 15.5 - 1.2*D, 0))]); camrun([(0, (.4, -2.6, 1.0), (-1.2, 12, 1.6)), (D, (-.3, -1.8, 1.1), (-1.0, 11, 1.7))], 28)
def booth_scene(M, D, warm=1.):
    stn(M, 0, 40, tint=PAL, le=26, sp=20); back(24, 7000*warm, 2.6, 1.8, (-5.0, -3.0), (1, .8, .5), 6)
def L065(D):   # he reports for duty in front of the guards
    M = am2(); booth_scene(M, D); a = person(M, 'idle', (-3.9, 11.4, PZ), 1.03, PI, cap='cap', coat=True, dur=D); b = person(M, 'idle', (-2.2, 11.8, PZ), 1.0, PI, cap='cap', coat=True, dur=D, phase=.4); gun(M, a); person(M, 'walk' if False else 'idle', (-3.0, 8.6, PZ), 1., 0, coat=True, dur=D, phase=.2, path=[(0, (-3.0, 7.6, PZ)), (D*.22, (-3.0, 8.7, PZ)), (D, (-3.0, 8.7, PZ))]); l = torch(M, (-3.6, 11.2, 2.2), (-3.0, 8.6, 2.4), 500, cone=22); en(l, [(0, 0), (D*.45, 0), (D*.47, 500)]); camrun([(0, (-2.3, 3.6, 1.6), (-3.0, 11, 1.95)), (D, (-2.5, 5.4, 1.75), (-3.0, 11, 1.95))], 32)
def L066(D):   # close: the guard looks at him
    M = am2(); booth_scene(M, D, .8); a = person(M, 'idle', (-4.0, 11, PZ), 1.03, PI, cap='cap', coat=True, dur=D, vox=.014); l = torch(M, (-4.35, 10.4, 2.1), (-3.6, 7, 2.35), 260, cone=26); camrun([(0, (-3.65, 8.9, 2.3), (-4.0, 11, 2.45)), (D, (-3.75, 9.35, 2.35), (-4.0, 11, 2.5))], 40)
def L067(D):
    M = am2(); tun(M, 2, 40, hz=.02); gate(M, 17); fam(M, D, [(0, (.3, 16.6, Z)), (D, (.3, 16.6, Z))], 'idle', who='wfc', heading=0); l = light('POINT', (-.3, 16.3, .5), 60, (1, .75, .45), .06); en(l, [(i*.3, 60*R.uniform(.55, 1.1)*(1 - .75*i*.3/D)) for i in range(int(D/.3) + 1)]); camrun([(0, (.6, 10.8, .8), (-.1, 16, 1.0)), (D, (.45, 11.8, .85), (-.1, 16, .95))], 34)
