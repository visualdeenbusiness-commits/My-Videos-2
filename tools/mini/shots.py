"""Ask Visual Deen demo - 'Why Is Zina Haram If Both People Agree?' opening minute"""
from kit import *; import kit, json
TM=json.load(open(os.path.join(HERE,'times.json')))   # shot -> {D, events}
NB=(.020,.036,.085)
def gh(x,y):   # model ground
    z=.05*noise.noise(Vector((x*.5,y*.5,0)))+max(0,y-3)*.10+max(0,abs(x)-7)*.045
    for cx,cy,r,h in((-20,27,13,9),(-4,30,11,6.5),(13,28,13,10.5),(28,26,10,7),(-31,20,9,6)):
        d=((x-cx)**2+(y-cy)**2)/r**2; z+=h*max(0,1-d)**1.5*(1+.22*noise.noise(Vector((x*.35,y*.35,3))))
    return z
def town(seed=3,wins=6):
    fog(NB,26,95,.72); r=random.Random(seed)
    sand=paint('sand',(.46,.32,.20),.95,.18,0,scale=.8,bump=.6)
    mesh('ground',*grid(66,66,110,110,gh),sand,smooth=True)
    # cut edge of the model board
    E=[]; n=66
    for sx,sy in((0,-1),(1,0),(-1,0),(0,1)):
        V=[];F=[]
        for i in range(n+1):
            t=(i/n-.5)*66; x,y=(t,33*sy) if sy else (33*sx,t); V+=[(x,y,gh(x,y)),(x,y,-1.6)]
        for i in range(n): F.append((2*i,2*i+1,2*i+3,2*i+2))
        E.append((V,F))
    mesh('edge',*join(*E),paint('edge',(.20,.11,.06),.9,.3,0,scale=1.2,bump=.8))
    mesh('board',*box(69,69,1.4,1),wood('board',(.34,.18,.085),(.15,.07,.03),.25,stretch=(1,.08,1)),loc=(0,0,-3.0),bevel=.2)
    W=[emit('win%d'%i,(1,.50,.17),.0) for i in range(wins)]; k=0; spots=[]
    for gx in range(-5,6):
        for gy in range(-6,5):
            x=gx*5.4+r.uniform(-.7,.7)+(gy%2)*1.1; y=gy*5.1+r.uniform(-.6,.6)
            if abs(x)<5.0 and -4.2<y<4.6: continue
            if abs(x)<2.9 and y<0: continue
            if y>19.5 or abs(x)>29 or y<-29.5: continue
            w=r.uniform(2.7,3.7); spots.append((x,y)); house((x,y,gh(x,y)-.12),r.uniform(-.10,.10)+(math.pi/2*r.choice([0,0,0,1,-1])),w,r.uniform(2.5,3.1),r.uniform(2.3,3.0),seed=k,win=2,lit=W[k%wins],up=r.random()<.34); k+=1
    house((-4.75,.35,0),.06,3.1,2.9,2.55,seed=21,win=2,lit=W[0]); house((4.9,.5,0),-.05,3.2,2.9,2.7,seed=33,win=2,lit=W[3],up=True)
    for i,(x,y) in enumerate([(-7.6,-3.2),(7.4,-3.0),(-3.2,-9.5),(3.5,-14.5),(-3.6,-21),(9,9),(-10,8.6),(2.6,6.6),(-15,-8),(16,-9),(3.4,-26)]): palm((x,y,gh(x,y)),r.uniform(3.6,5),i,1)
    for i in range(16): x=r.choice([-1,1])*r.uniform(1.9,2.7); y=-3-i*1.6; pot((x,y,gh(x,y)),r.uniform(.8,1.3),r.choice([(.48,.20,.10),(.40,.26,.16),(.20,.22,.22)]),i)
    return W
def backdrop():
    V=[];F=[];n=40
    for i in range(n+1): a=math.pi*(.08+.84*i/n); x,y=-41*math.cos(a),4+31*math.sin(a); V+=[(x,y,-2),(x,y,34)]
    for i in range(n): F.append((2*i,2*i+2,2*i+3,2*i+1))
    m,nt=kit._new('sky'); N=nt.nodes.new; L=nt.links.new; g=N('ShaderNodeNewGeometry'); sp=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],sp.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=2; mr.inputs[2].default_value=26; L(sp.outputs[2],mr.inputs[0])
    cr=N('ShaderNodeValToRGB'); e0,e1=cr.color_ramp.elements; e0.color=(.060,.105,.215,1); e1.color=(.006,.013,.045,1); L(mr.outputs[0],cr.inputs[0]); nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.12; nz.inputs['Detail'].default_value=6; L(g.outputs['Position'],nz.inputs['Vector']); mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.6; L(cr.outputs[0],mx.inputs[6]); L(nz.outputs[0],mx.inputs[7])
    e=N('ShaderNodeEmission'); e.name='E'; e.inputs[1].default_value=1.6; L(mx.outputs[2],e.inputs[0]); kit._out(nt,e.outputs[0],False); mesh('sky',V,F,m,smooth=True)
    r=random.Random(5); P=[]
    for i in range(330): a=math.pi*(.1+.8*r.random()); z=9+24*r.random()**.8; P.append(T(ico(r.choice([.035,.045,.06,.10]),1),(-40.7*math.cos(a),4+30.7*math.sin(a),z)))
    mesh('stars',*join(*P),emit('star',(.85,.92,1),7)); 
    mesh('moon',*lathe([(1.7,0),(1.7,.12)],40),emit('moon',(1,.93,.80),3.4),loc=(-13,30.2,22),rot=(math.pi/2,0,0))
class Hero: pass
def hero():
    """the lit house: a doll's-house room, front wall on a hinge, roof lifts off"""
    h=Hero(); w,d,H=4.6,3.5,2.65; wl=plaster(3); inn=paint('inn',(.60,.36,.20),.9,.18,0,scale=1.4,bump=.5); r=.17
    mesh('hw',*join(T(box(w,r,H,8,.05,1),(0,d/2-r/2,0)),T(box(r,d,H,8,.05,2),(-w/2+r/2,0,0)),T(box(r,d,H,8,.05,3),(w/2-r/2,0,0))),inn,smooth=True)
    mesh('fl',*box(w-.1,d-.1,.10,6,.02,4),paint('floor',(.40,.24,.14),.85,.2,0,scale=2,bump=.6),loc=(0,0,-.02))
    f=h.front=empty((-w/2,-d/2,0)); fw=mesh('front',*box(w,r,H+.24,10,.06,6),wl,loc=(w/2,0,0),parent=f,smooth=True); b=fw.modifiers.new('b','BEVEL'); b.width=.05; b.limit_method='ANGLE'; b.angle_limit=.7
    h.win=emit('hwin',(1,.47,.14),5.5); window(f,w/2+.75,-r/2-.01,1.45,0,.78,.86,lit=h.win); door(f,w/2-1.05,-r/2-.01,0,0,.86,1.7,(.09,.25,.27))
    mesh('fb',*join(*[tube((.35+i*.65,-r/2-.22,H-.10),(.35+i*.65,.05,H-.10),.055,.06,7,.06,i) for i in range(7)]),wood('beam',(.30,.16,.08)),parent=f)
    rf=h.roof=empty((0,0,H)); mesh('roof',*box(w+.02,d+.02,.20,8,.05,8),wl,parent=rf,bevel=.05); q=[]
    for sx,sy,ww,dd in((0,1,w,.17),(-1,0,.17,d),(1,0,.17,d),(0,-1,w,.17)): q.append(T(box(ww,dd,.26,5,.04,9),(sx*(w/2-.085),sy*(d/2-.085),.16)))
    mesh('rpar',*join(*q),wl,parent=rf,bevel=.045); mesh('raf',*join(*[tube((-w/2+.2,-d/2+.3+i*.5,-.07),(w/2-.2,-d/2+.3+i*.5,-.07),.06,.06,7,.05,i) for i in range(7)]),wood('beam',(.30,.16,.08)),parent=rf)
    # things in the room
    mesh('rug',*grid(2.7,1.5,30,18,lambda x,y:.012*noise.noise(Vector((x*2,y*2,1)))),paint('rug',(.33,.055,.045),.95,.12,0,stripe=((.62,.42,.20),3.4,0,.30),scale=9,bump=.8,sheen=.4),loc=(0,-.05,.105))
    mesh('table',*join(lathe([(.36,.20),(.39,.215),(.39,.255),(.36,.27)],18,.01,2),lathe([(.10,0),(.07,.1),(.09,.2)],10,.02,3)),wood('tw',(.30,.15,.07),(.13,.06,.025)),loc=(0,.05,.09))
    h.lamp,h.l,h.fl=lamp((0,.0,.36),1.15,60)
    mesh('shelf',*join(T(box(1.5,.26,.07,2,.01,1),(-1.15,1.45,1.55)),T(box(1.2,.26,.07,2,.01,2),(1.3,1.45,1.75))),wood('frame',(.24,.12,.055),(.10,.045,.02)),bevel=.01)
    for i,(x,z,s) in enumerate([(-1.6,1.62,.62),(-1.25,1.62,.45),(-.85,1.62,.7),(1.0,1.82,.5),(1.4,1.82,.66),(1.72,1.82,.4)]): pot((x,1.45,z),s,[(.48,.20,.10),(.14,.24,.26),(.55,.38,.22)][i%3],i)
    pot((-1.85,1.15,.08),1.5,seed=4); pot((1.85,1.2,.08),1.3,(.40,.26,.16),5)
    e=empty((0,d/2-r-.02,.08)); door(e,0,0,0,0,.8,1.6,(.22,.11,.055))
    h.m=person((-1.12,-.10,.10),-math.pi/2+.10,(.20,.27,.30),None,'cloth',(.70,.62,.50),'a',(.05,.03,.02),seed=3); h.w=person((1.12,-.10,.10),math.pi/2-.10,(.38,.085,.10),(.30,.06,.08),'scarf',(.62,.45,.30),'c',seed=5)
    h.m.nx=-.14; h.w.nx=-.16
    return h
def flick(h,t,k=1.):
    q=1+.10*math.sin(t*11)+.07*math.sin(t*23.7+1)+.05*math.sin(t*5.1); h.l.energy=60*q*k; h.fl.scale=(1,1,cl((.9+.25*(q-1)*2)*k,.02,2)); h.fl.rotation_euler=(.06*math.sin(t*6),.08*math.sin(t*4.4),0)
def nightlight():
    world((.10,.17,.38),.26); light('SUN',(-14,20,17),(0,0,0),2.3,(.50,.68,1),.02); light('SUN',(10,-20,14),(0,0,0),.20,(.40,.55,1),.3)
def spill(h):
    return light('AREA',(.75,-1.95,1.5),(.75,-6,0),55,(1,.50,.18),.8)
def NIGHT(): 
    W=town(); backdrop(); h=hero(); nightlight(); sp=spill(h); return W,h,sp
# ---------------- shots: each returns (camera, upd)
def a1(D,e):
    W,h,sp=NIGHT(); c=camera(.10,38); tx=text('one window',(-1,15.4,6.3),4.6,(1.45,0,0),st=3.2)
    def u(t):
        k=sm(t,-1.2,D+.8); p=path([(-1.2,(5.5,-46,23)),(D*.55,(1.8,-24,9.0)),(D+.8,(.55,-9.4,2.35))],t); to=path([(-1.2,(0,4,5.2)),(D*.55,(.2,2,4.1)),(D+.8,(.75,-1.7,1.55))],t)
        look(c,p,to,fd=(p-Vector((.7,-1.8,1.5))).length); c.data.dof.aperture_fstop=lerp(.16,.75,k)
        a=so(t,e['one'],e['one']+.6); alpha(tx).default_value=a*(1-sm(t,D-.9,D-.4)); tx.location.z=6.3-2.2*(1-a); flick(h,t); sp.data.energy=55*(1+.08*math.sin(t*9)); estr(h.win).default_value=5.5*(1+.05*math.sin(t*11))
    return c,u
def a2(D,e):
    W,h,sp=NIGHT(); c=camera(.55,42)
    def u(t):
        o=sm(t,.05,1.9); h.front.rotation_euler.z=-2.05*o; sp.data.energy=55*(1-o); p=path([(-.3,(.55,-9.2,2.3)),(2.2,(.2,-7.2,1.95)),(D+.6,(-1.15,-4.75,1.38))],t); look(c,p,path([(-.3,(.75,-1.7,1.55)),(2.2,(.05,0,1.22)),(D+.6,(.10,0,1.06))],t),fd=(p-Vector((0,-.3,1))).length); flick(h,t); idle(h.m,t); idle(h.w,t)
        ag=sm(t,e['agree'],e['agree']+.7); h.m.neck.rotation_euler.x+=-.20*math.sin(math.pi*ag); h.w.neck.rotation_euler.x+=-.20*math.sin(math.pi*sm(t,e['agree']+.15,e['agree']+.9))
    return c,u
def a3(D,e):
    W,h,sp=NIGHT(); c=camera(1.3,50); h.front.rotation_euler.z=-2.05; sp.data.energy=0; t1=text('Who are we',(0,.95,2.02),.36,font='DMSerifDisplay-Italic',st=3.0); t2=text('hurting?',(0,.95,1.62),.56,st=3.0)
    def u(t):
        k=sm(t,-.5,D+.5); a=lerp(-.50,.04,k); R=lerp(5.0,4.45,k); p=Vector((R*math.sin(a)*.9,-R*math.cos(a),lerp(1.0,1.30,k))); look(c,p,(lerp(-.15,0,k),0,lerp(1.18,1.42,k)),fd=R-.1); flick(h,t); idle(h.m,t); idle(h.w,t)
        q=sm(t,e['ask'],e['ask']+.7); h.w.neck.rotation_euler.x+=.16*q; h.w.arm[1].rotation_euler.x=.10+.62*q; h.w.fore[1].rotation_euler.x=.25+.7*q; h.m.neck.rotation_euler.x+=-.06*q
        for x,s in((t1,e['who']),(t2,e['hurting'])): A=so(t,s,s+.45); alpha(x).default_value=A; x.location.z=(2.02 if x is t1 else 1.62)-.18*(1-A)
    return c,u
def a4(D,e):
    W,h,sp=NIGHT(); c=camera(.5,34); h.front.rotation_euler.z=-2.05; sp.data.energy=0; g=empty((0,-3.35,.05)); tx=text('two',(0,-2.72,.12),1.5,(0,0,0),st=3.0); key=light('AREA',(0,-1,7),(0,0,0),60,(.42,.58,1),3)
    def u(t):
        o=sm(t,.0,1.5); h.roof.location=(3.2*o*o,1.0*o,2.65+4.4*o); h.roof.rotation_euler=(0,.5*o,.2*o); k=sm(t,-.2,D+.5); p=path([(-.3,(0,-6.6,4.6)),(1.7,(0,-1.15,9.4)),(D+.5,(0,-1.0,8.6))],t); to=path([(-.3,(0,0,1)),(1.7,(0,-.95,0)),(D+.5,(0,-.95,0))],t); look(c,p,to,roll=lerp(-.10,.05,k),fd=(p-Vector((0,0,1))).length); flick(h,t); idle(h.m,t); idle(h.w,t)
        A=so(t,e['two'],e['two']+.35); alpha(tx).default_value=A; tx.scale=(.86+.14*A,)*3
    return c,u
def a5(D,e):
    W,h,sp=NIGHT(); c=camera(.12,34); tx=text('two',(0,15.4,8.2),7.5,(1.45,0,0),st=3.2); al=[light('AREA',(x,y,3.2),(x,y-3,0),0,(1,.5,.18),3.2) for x,y in((-5,-3.4),(6,-4.2),(-6.5,-11),(7,-13),(-7,-18),(6,-20))]
    def u(t):
        p=path([(-.5,(.4,-13,3.6)),(D+.5,(2.2,-31,12.5))],t); look(c,p,path([(-.5,(0,0,3.3)),(D+.5,(0,3,4.6))],t),fd=(p-Vector((0,-3,1.5))).length); flick(h,t)
        for i,w in enumerate(W):
            s=e['wrong']-1.55+i*.24; v=so(t,s,s+.18)*(1-sm(t,e['wrong']+.75,e['wrong']+1.15)); estr(w).default_value=5.2*v; al[i].data.energy=95*v
        A=so(t,e['num'],e['num']+.4)*(1-sm(t,e['wrong']-.05,e['wrong']+.3)); alpha(tx).default_value=A; tx.rotation_euler.y=.0+.9*sm(t,e['wrong']-.05,e['wrong']+.4); tx.location.z=8.2-6*sm(t,e['wrong']-.05,e['wrong']+.45)
    return c,u
def bench():
    wd=wood('bench',(.27,.135,.062),(.11,.05,.022),.09,.42,(1,.06,1)); 
    for i in range(6): mesh('pl',*box(260,24,5,3,.3,i),wd,loc=(0,-78+i*24.6,-8.2),bevel=.5)
    mesh('wall',*box(420,3,200),paint('wsh',(.075,.055,.048),.9,.3,0,scale=.03),loc=(0,95,-20)); 
    for i,x in enumerate((-86,-62,-34,-4,24,52,80,104)): mesh('sh',*box(20,9,5,2,.4,i),paint('bk%d'%i,[(.16,.05,.04),(.05,.10,.13),(.17,.11,.05),(.06,.09,.05)][i%4],.8),loc=(x,86,38+(i%2)*7))
    mesh('shf',*box(230,14,3,2,.2,3),wd,loc=(0,86,34),bevel=.3)
    r=random.Random(2)
    for i,(x,y,c) in enumerate([(50,-26,(.33,.055,.045)),(61,-17,(.09,.25,.27)),(49,-10,(.62,.44,.20)),(63,-2,(.55,.50,.42))]):
        mesh('jar',*lathe([(4.4,0),(4.9,.6),(4.9,7.4),(4.5,8.2)],26,.004,i),paint('gl',(.40,.38,.34),.25),loc=(x,y,-3.1),smooth=True); mesh('pnt',*lathe([(4.2,8.0),(4.2,8.25)],26),paint('pp%d'%i,c,.28,.05),loc=(x,y,-3.1))
    def brush(x,y,yaw,L,c):
        e=empty((x,y,-2.2),(0,0,yaw)); R=(0,math.pi/2,0); mesh('bh',*T(lathe([(.25,0),(.75,L*.35),(.95,L*.7),(.6,L*.86)],12,.01),(0,0,0),R),paint('bh%.2f'%c[0],c,.35),parent=e,smooth=True); mesh('bf',*T(lathe([(.66,L*.86),(.7,L*.95)],12),(0,0,0),R),paint('fer',(.6,.55,.42),.25),parent=e,smooth=True); mesh('bb',*T(lathe([(.7,L*.95),(.95,L*1.02),(.1,L*1.16)],12),(0,0,0),R),paint('bris',(.10,.055,.03),.8),parent=e,smooth=True)
    brush(-62,-38,-.35,34,(.34,.08,.05)); brush(-60,-46,-.22,30,(.10,.20,.26)); brush(18,-52,.18,36,(.42,.25,.08))
    for i in range(60):   # wood shavings
        a=r.uniform(0,6.3); x,y=r.choice([-1,1])*r.uniform(38,78),r.uniform(-62,20); q=r.uniform(.7,2.0); V=[];F=[]
        for j in range(15): b=j*.55; V+=[(q*(1-.04*j)*math.cos(b),j*.02,q*(1-.04*j)*math.sin(b)),(q*(1-.04*j)*math.cos(b),j*.02+q*1.1,q*(1-.04*j)*math.sin(b))]
        for j in range(14): F.append((2*j,2*j+1,2*j+3,2*j+2))
        mesh('shv',V,F,paint('shv',(.62,.40,.21),.6,.15),loc=(x,y,-3.1+q*.8),rot=(r.uniform(-.4,.4),0,a),smooth=True)
    for i,(x,y,ya,rb,hc,hd) in enumerate([(-47,-14,.5,(.56,.43,.29),(.6,.42,.22),'turban'),(-55,-4,.9,(.33,.085,.10),(.62,.45,.30),'scarf'),(-44,-2,.2,(.20,.28,.30),(.72,.65,.54),'cloth')]): f=person((x,y,-3.1),math.pi+ya,rb,None,hd,hc,seed=i+2,sc=9.5)
def a6(D,e):
    W,h,sp=NIGHT(); bench(); c=camera(.05,36); FOG and None
    key=light('AREA',(-55,-60,95),(0,0,0),0,(1,.72,.42),26); rim=light('AREA',(95,60,70),(0,0,0),0,(.55,.68,1),30)
    def u(t):
        k=sm(t,-.1,D*.92); p=path([(-.1,(2.2,-31,12.5)),(D*.95,(30,-158,72))],t); look(c,p,path([(-.1,(0,3,4.6)),(D*.95,(2,2,3))],t),fd=(p-Vector((0,lerp(-3,-20,k),1.5))).length,lens=lerp(34,40,k)); c.data.dof.aperture_fstop=lerp(.12,.075,k); flick(h,t); fogamt(.72*(1-sm(t,.0,1.1))); key.data.energy=270000*sm(t,.1,D*.6); rim.data.energy=120000*sm(t,.1,D*.6)
    return c,u
# ---------- day set
def DAY(haze=.42,back=False):
    fog((.95,.33,.09) if back else (.62,.36,.20),7 if back else 9,24 if back else 45,haze); sky((1.0,.36,.10) if back else (.10,.26,.40),1.05 if back else .85,(.42,.56,.85),.30)
    for i,(x,y,z) in enumerate([(-13,5.5,2.9),(-15,-1,3.3),(-13.5,-7,2.7),(-19,9,3.6),(-19,-11,3)]): house((x,y,0),math.pi/2,3.4,3,z,seed=i+2,up=i%2==1)
    palm((-11,3.0,0),5,11); palm((-12,-4.4,0),4.4,12)
    mesh('g',*grid(44,44,120,120,lambda x,y:.045*noise.noise(Vector((x*.8,y*.8,0)))+.018*noise.noise(Vector((x*3,y*3,2)))),paint('dsand',(.56,.30,.15),.95,.14,0,scale=1.2,bump=.6),smooth=True)
    m=plaster(1)
    def wall(w,loc,yaw,h=3.1,s=1): o=mesh('w',*box(w,.42,h,14,.10,s,0,.03),m,loc=loc,rot=(0,0,yaw),smooth=True); b=o.modifiers.new('b','BEVEL'); b.width=.08; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=.7
    wall(16,(0,8.2,0),0,s=2); wall(6.0,(7.6,5.2,0),math.pi/2,s=3); wall(8.0,(7.6,-5.8,0),math.pi/2,s=4); wall(3.0,(7.6,0,3.2),math.pi/2,.75,s=5); wall(16,(0,-9.2,0),0,s=6)
    for i,(x,y) in enumerate([(-6,6.9),(-2.4,6.9),(1.2,6.9),(4.8,6.9)]+[(-6,4.4),(-2.4,4.4),(1.2,4.4),(4.8,4.4)]): mesh('col',*join(*[tube((0,0,.36*k),(0,0,.36*(k+1)),.17,.205,9,.05,k+i) for k in range(8)]),wood('ptrunk',(.33,.21,.12),(.15,.09,.05)),loc=(x,y,0))
    mesh('lint',*join(tube((-7.5,4.4,2.95),(7.4,4.4,2.95),.15,.14,9,.05,1),tube((-7.5,6.9,2.95),(7.4,6.9,2.95),.15,.14,9,.05,2)),wood('beam',(.30,.16,.08)))
    r=random.Random(8); P=[]
    for i in range(150): x=-7.6+i*.101; P.append(T(box(r.uniform(.06,.10),4.6+r.uniform(-.4,.4),.03),(x,5.6,3.12+r.uniform(-.03,.09)),(r.uniform(-.03,.03),r.uniform(-.3,.3),r.uniform(-.07,.07))))
    mesh('thatch',*join(*P),paint('th',(.42,.29,.13),.9,.3,0,scale=2,bump=.3))
    for i,(x,y,z) in enumerate([(10.5,5,3.0),(12,-4,3.0),(9.8,-8.2,2.7),(13,1.8,3.4)]): house((x+1.2,y,0),-math.pi/2,3.3,3,z,seed=i+1,up=i%2==0)
    palm((6.3,-7.4,0),4.6,3); palm((-6.5,8.9,0),5.2,5); palm((11.5,9.5,0),5,7); pot((6.6,3.3,0),1.5); pot((6.2,2.6,0),1.1,(.40,.26,.16),3); pot((-1.5,7.6,0),1.3,seed=6)
    su=light('SUN',(-9,-7,8.2),(0,0,0),5.2,(1,.66,.36),.022); ar=light('AREA',(-8,0,2.4),(0,0,.9),380,(1,.62,.28),3.0)
    return su,ar   # warm light comes from the side we never show
RB=[((.70,.60,.44),(.22,.11,.06),'turban',(.80,.76,.68)),((.36,.42,.36),None,'cloth',(.78,.72,.62)),((.52,.28,.15),(.62,.53,.40),'turban',(.55,.20,.12)),((.64,.56,.46),(.15,.21,.25),'cloth',(.62,.50,.34)),((.28,.20,.15),None,'turban',(.66,.52,.32)),((.58,.46,.30),(.33,.075,.06),'cloth',(.80,.76,.68)),((.20,.27,.30),(.52,.42,.28),'turban',(.30,.34,.30))]
def crowd(R=(2.5,3.75),yaw0=math.pi/2):
    P=[];r=random.Random(4);k=0
    for ring,n,a0,a1 in((R[0],9,-2.15,2.15),(R[1],13,-2.25,2.25)):
        for i in range(n):
            a=lerp(a0,a1,i/(n-1))+r.uniform(-.04,.04); 
            if abs(a)<.27: continue      # the way in
            x,y=ring*math.cos(a),ring*math.sin(a); q=RB[k%7]; yaw=math.atan2(-(-4.2-x),(0-y))   # facing the light
            f=person((x,y,0),yaw,q[0],q[1],q[2],q[3],'abc'[k%3],[(.05,.03,.02),(.05,.03,.02),(.42,.40,.38)][(k*2)%3],'sit',seed=k+2); f.yaw=yaw; f.pos=(x,y); f.d=r.uniform(0,.28); P.append(f); k+=1
    return P
YM=dict(robe=(.66,.58,.42),cloak=(.10,.24,.26),head='hair',skin='a',beard=None,seed=4)
def turnto(f,x,y,k,extra=0):
    dx,dy=x-f.pos[0],y-f.pos[1]; want=math.atan2(-dx,dy); d=(want-f.yaw+math.pi)%(2*math.pi)-math.pi; d=cl(d,-1.9,1.9); f.neck.rotation_euler.z=d*.62*k; f.body.rotation_euler.z=d*.38*k; f.neck.rotation_euler.x=.20*k
def motes(n=70,box_=((-3,3),(-3,3),(.4,2.6))):
    r=random.Random(9); o=[]
    for i in range(n): m=mesh('mt',*ico(r.uniform(.0016,.0034),1),emit('mote',(1,.85,.6),3.2),loc=[r.uniform(*b) for b in box_]); m['p']=r.uniform(0,6); m['b']=tuple(m.location); o.append(m)
    def u(t):
        for m in o: b=m['b']; p=m['p']; m.location=(b[0]+.10*math.sin(t*.5+p),b[1]+.10*math.cos(t*.4+p*2),b[2]+.08*math.sin(t*.6+p*3))
    return u
def b1(D,e):
    DAY(.84,True); P=crowd(); y=person((9,0,0),math.pi/2,**YM); c=camera(.9,35); mu=motes()
    def u(t):
        x=lerp(8.3,.55,cl((t+.3)/(D+.1))); w=cl((D-.25-t)/.5); y.root.location.x=x; walk(y,t,2.1,w); y.neck.rotation_euler.x=.03; k=sm(t,0,D)
        p=path([(-.2,(12.6,-.45,2.1)),(D*.5,(7.6,-.62,1.75)),(D+.4,(4.1,-.95,1.62))],t); look(c,p,(x-1.3,.15,1.02),fd=(p-Vector((x,0,1.2))).length); mu(t)
        for f in P: idle(f,t); turnto(f,x,0,.75*sm(t,e['everyone']+f.d*2,e['everyone']+.7+f.d*2))
    return c,u
def b2(D,e):
    world((.05,.09,.20),.10); wl=paint('mw',(.13,.17,.24),.9,.1,0,scale=1.5,bump=.2); mesh('w',*box(8,.2,4),wl,loc=(0,2.2,0)); mesh('w2',*box(.2,6,4),wl,loc=(-3.2,0,0)); mesh('f',*box(8,7,.1),wood('mf',(.20,.11,.06),(.10,.05,.03),.8),loc=(0,0,-.1))
    mesh('bed',*box(3.6,1.7,.42,3,.01),wood('frame',(.24,.12,.055),(.10,.045,.02)),loc=(0,.95,0),bevel=.03); mesh('mat',*box(3.5,1.62,.24,6,.03,2),paint('mt',(.55,.55,.58),.9,.05,0,bump=.2),loc=(0,.95,.40),bevel=.07,smooth=True)
    mesh('blk',*grid(2.1,1.8,40,34,lambda x,y:.05*noise.noise(Vector((x*2.2,y*2.2,4)))+.03*noise.noise(Vector((x*6,y*5,1)))),paint('blanket',(.10,.20,.27),.95,.12,0,stripe=((.42,.36,.28),2.2,0,.14),scale=8,bump=.6,sheen=.4),loc=(.85,.93,.72)); mesh('pil',*T(ico(.42,3,.02,2,(.85,1.25,.42)),(-1.35,1.05,.80)),paint('pl_',(.62,.61,.60),.9,.05,0),smooth=True)
    wn=emit('mwin',(.20,.34,.75),1.3); window(empty((-3.09,.5,1.9),(0,0,math.pi/2)),0,0,0,0,1.2,1.3,lit=wn); light('AREA',(-3.0,.4,2.0),(0,.8,.6),26,(.45,.62,1),1.2)
    f=person((-.35,.75,.60),math.pi,(.20,.24,.30),None,'hair',seed=9,beard=None,pose='sit'); f.neck.rotation_euler.x=-.40
    for s in(-1,1): f.arm[s].rotation_euler=(.72,-s*.04,0); f.fore[s].rotation_euler=(1.0,0,s*.62)
    ph=empty((-.35,.24,1.30),(.50,0,0)); mesh('ph',*box(.20,.022,.40,2),paint('phb',(.02,.02,.025),.3),parent=ph,bevel=.012); sc=emit('scr',(.030,.045,.085),1.); mesh('scr',*box(.182,.004,.375),sc,loc=(0,.014,.0125),parent=ph)
    mesh('bar',*box(.166,.002,.082),emit('bar',(.80,.88,1),2.2),loc=(0,.0185,.245),parent=ph); mesh('rows',*join(*[T(box(.150*q,.002,.012),(.075*(1-q),.0185,.200-i*.034)) for i,q in enumerate((.9,.6,.85,.45,.8))]),emit('rows',(.25,.36,.62),1.),parent=ph)
    msg='is it haram if\nwe both agree?'; ty=text('',(.075,.0205,.292),.0262,(math.pi/2,0,math.pi),'DMSerifDisplay-Regular',0,(0,0,0),'LEFT'); ty.parent=ph; ty.data.space_line=1.15; ty.data.align_y='TOP'; ty.location.z=.318
    g=light('AREA',(-.35,.33,1.40),(-.35,.75,1.62),9,(.60,.78,1),.22); mesh('w3',*box(8,.2,4),wl,loc=(0,-3.2,0)); window(empty((.55,-3.08,2.0),(0,0,math.pi)),0,0,0,0,1.3,1.4,lit=wn); light('AREA',(.55,-2.9,2.0),(-.3,.6,1.0),46,(.42,.60,1),1.3)
    tx=text('at night',(-.50,-1.2,1.30),.26,(math.pi/2,0,math.pi-.26),'DMSerifDisplay-Italic',2.6); c=camera(2.6,42)
    def u(t):
        p=path([(-.3,(.62,1.75,2.10)),(D+.4,(.10,.90,1.88))],t); look(c,p,path([(-.3,(-.40,.0,1.50)),(D+.4,(-.33,.15,1.47))],t),fd=(p-Vector((-.35,.27,1.45))).length); q=1+.05*math.sin(t*3); g.data.energy=9*q; ty.data.body=msg[:int(cl((t-.7)/(D-1.5))*len(msg))]; f.fore[1].rotation_euler.x=1.0+.04*math.sin(t*15)*(math.sin(t*3.1)>-.3); f.body.rotation_euler.x=.012*math.sin(t*1.4); alpha(tx).default_value=0
    return c,u
def b3(D,e):
    DAY(); P=crowd(); y=person((.55,0,0),math.pi/2,**YM); c=camera(1.7,50); t1=text('Give me',(1.55,0,2.30),.30,(math.pi/2,0,-math.pi/2),'DMSerifDisplay-Italic',3.2); t2=text('permission',(1.55,0,1.92),.56,(math.pi/2,0,-math.pi/2),st=3.2); mu=motes(60,((-1.5,3.2),(-1.4,1.4),(.6,2.1)))
    def u(t):
        p=path([(-.3,(-4.2,-.95,1.05)),(D+.4,(-3.1,-.30,1.15))],t); look(c,p,path([(-.3,(.5,0,1.25)),(D+.4,(.5,0,1.52))],t),fd=(p-Vector((.45,0,1.4))).length); idle(y,t,1.3); mu(t); q=sm(t,.25,.9); y.arm[1].rotation_euler=(.10+.75*q,-.10,0); y.fore[1].rotation_euler=(.25+.95*q,0,-.2*q); y.neck.rotation_euler.x=lerp(-.10,.06,q)
        for f in P: idle(f,t); turnto(f,.55,0,.75)
        for x,s,z in((t1,e['give'],2.30),(t2,e['perm'],1.92)): A=so(t,s,s+.45); alpha(x).default_value=A; x.location.z=z-.2*(1-A)
    return c,u
def b4(D,e):
    DAY(); P=crowd(); y=person((.55,0,0),math.pi/2,**YM); c=camera(.55,34); c.data.shift_y=.0; tx=[text('Quiet!',(-1.4,3.5,2.12),.92,(math.pi/2,0,.10),st=3.2),text('Quiet!',(2.75,3.3,2.02),1.25,(math.pi/2,0,-.10),st=3.2)]
    up=sorted(P,key=lambda f:f.d)[:7]
    def u(t):
        p=path([(-.2,(-1.3,-5.4,1.15)),(e['q1'],(-.2,-4.7,1.2)),(D+.3,(.9,-4.15,1.45))],t); s1=sm(t,e['q1'],e['q1']+.12)*(1-sm(t,e['q1']+.12,e['q1']+.5)); s2=sm(t,e['q2'],e['q2']+.12)*(1-sm(t,e['q2']+.12,e['q2']+.5)); j=.05*(s1+s2); look(c,p+Vector((j*math.sin(t*70),0,j*math.cos(t*61))),(lerp(.0,1.0,sm(t,0,D)),1.0,1.12),fd=5.0); y.neck.rotation_euler.x=-.16*sm(t,e['q1'],e['q1']+.4); y.body.rotation_euler.x=.05*sm(t,e['q1'],e['q1']+.25)
        for f in P: idle(f,t); q=so(t,e['turn']+f.d,e['turn']+.22+f.d); turnto(f,.55,0,lerp(.2,1.0,q)); f.body.rotation_euler.x=-.10*(s1+s2)-.05*q
        for f in up: q=so(t,e['q1']-.1+f.d*.4,e['q1']+.25+f.d*.4); f.arm[1].rotation_euler=(lerp(.55,1.75,q),-.12,0); f.fore[1].rotation_euler=(lerp(.75,.35,q)+.25*math.sin(t*14)*q*(1-sm(t,D-.8,D)),0,-.35*(1-q))
        for x,s in zip(tx,(e['q1'],e['q2'])): A=so(t,s,s+.16); alpha(x).default_value=A; x.scale=(.8+.2*A+.03*sm(t,s,D),)*3
    return c,u
def b5(D,e):
    su,ar=DAY(); sp=light('SPOT',(-1.6,-1.2,8.5),(.55,0,.6),0,(1,.80,.52),.12,.42,.75); bgn=S_bg(); P=crowd(); y=person((.55,0,0),math.pi/2,**YM); c=camera(.45,36); mu=motes(90,((-3,3),(-3,3),(.4,4)))
    def u(t):
        k=sm(t,-.4,D+.3); p=path([(-.4,(-2.6,-3.1,1.35)),(D*.5,(-1.5,-4.8,3.7)),(D+.6,(.25,-3.0,7.6))],t); look(c,p,path([(-.4,(.5,0,1.15)),(D*.5,(.60,0,.8)),(D+.6,(.80,.05,.35))],t),fd=(p-Vector((.55,0,1.2))).length); idle(y,t); y.neck.rotation_euler.x=-.12; mu(t); q=sm(t,1.6,5.0); su.data.energy=lerp(5.2,.55,q); ar.data.energy=lerp(380,150,q); sp.data.energy=2600*q; bgn.default_value=lerp(.30,.10,q)
        for f in P:
            idle(f,t); q=1-sm(t,e['wait']+f.d*2,e['wait']+.9+f.d*2); turnto(f,.55,0,q)
            if f in P[:7]: f.arm[1].rotation_euler.x=.55
    return c,u
def S_bg(): return [n for n in kit.S.world.node_tree.nodes if n.type=='BACKGROUND'][0].inputs[1]
SH=dict(a1=a1,a2=a2,a3=a3,a4=a4,a5=a5,a6=a6,b1=b1,b2=b2,b3=b3,b4=b4,b5=b5)
if __name__=='__main__':
    import sys,time
    nm,w,h,spp,fr,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6]
    q=TM[nm]; D=q['D']; s=reset(w,h,spp); c,u=SH[nm](D,q.get('e',{}))
    fs=range(*map(int,fr.split(':'))) if ':' in fr else [int(float(x)*FPS) for x in fr.split(',')]
    for f in fs:
        t=time.time(); u(f/FPS); s.render.filepath=f'{out}/{nm}_{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('RT',nm,f,round(time.time()-t,1),flush=True)
