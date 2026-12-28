"3D scenes for parts 2 to 7. same machinery as shots2."
from shots2 import *
NIGHT=dict(k=.030,top=(.020,.075,.105),mid=(.004,.022,.034),low=(.0006,.0035,.0065),z0=-.35,z1=.75,gain=1)
def torch(dv_,e=90,r=.045):
    lm=emat('trch',(1,.88,.62),22); b=ball((0,0,0),(r,)*3,lm,2); p=light('POINT',(0,0,0),e,(1,.86,.62),.08); b.visible_shadow=False
    def f(d=(0,-.25,.05)): h=dv_.world('wrist.L',True); q=h+V(d); b.location=q; p.location=q+V((0,0,.02))
    return f
def seabed(z=-12.6,size=60,amp=.25,m=None,seed=2,n=70):
    sd=m or mat('silt',(.07,.075,.062),.95,bump=[(.5,.8),(4,.4)],var=((.035,.045,.036),.6,.4,.7)); rng=random.Random(seed); return mesh('bed',[(-size+2*size*i/n,-size+2*size*j/n,z+amp*math.sin(i*.9)*math.cos(j*.7)+rng.uniform(-amp/4,amp/4)) for j in range(n+1) for i in range(n+1)],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],sd)
def line(P,r,m,n=14):
    cu=bpy.data.curves.new('ln','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; s=cu.splines.new('POLY'); s.points.add(n-1); cu.materials.append(m); o=link(bpy.data.objects.new('ln',cu))
    def f(a,b,sag,wob=0,t=0):
        for i,p in enumerate(s.points): u=i/(n-1); q=V(a).lerp(V(b),u); p.co=(q.x+wob*math.sin(u*9+t*4)*math.sin(math.pi*u),q.y,q.z-sag*4*u*(1-u),1)
        cu.update_tag()
    return f
# ---------------------------------------------------------------- Gibraltar, under the hulls at night
@sc('gib')
def gib(v):
    lib.MURK.update(NIGHT); 
    if v in('pair','come','drop','slack'): lib.MURK.update(k=.15)
    if v=='along': lib.MURK.update(k=.060)
    if v in('drop','stars'): lib.MURK.update(k=.11,low=(.0025,.013,.020),mid=(.005,.026,.038))
    append('ship.blend',skip=('l','c')); D=[Diver() for _ in range(3 if v=='three' else 2 if v in('pair','come','slack') else 1)]; rp=mat('rope',(.45,.42,.34),.9); ln=line(None,.007,rp) if len(D)==2 else None
    TT=[torch(d,(520 if v in('three','wide') else 60 if v in('along','flash') else 0) ,(.06 if v=='three' else .08 if v=='wide' else .03)) for d in D] if v in('three','along','flash','wide') else []
    refog(); murk_world(.55 if v!='flash' else .30); light('SUN',(0,0,50),.8,(.55,.85,1),.3,(6,3,0)); w=surface(500,bright=1.1,col=(.40,.72,.95)); fl=light('AREA',(52,-46,-10),0,(.80,.95,1),9,(2,-5,-7)); fl.visible_glossy=False
    c=cam((0,0,0),(0,1,0),24); P0=V((0,-14,-5.5))
    if v=='along' or v=='flash': k1=light('AREA',(0,0,0),480,(.45,.80,1),1.4,(0,0,0)); motes(700,(4,-9,-9.6),(9,3.5,2),a=.002,b=.007)
    elif v in('three','wide'): motes(700,(2,-20,-11),(9,7,6),a=.004,b=.013)
    else: q_=1 if v=='hang' else 4.5; k1=light('AREA',(P0.x+.6,P0.y-1.5,P0.z+4),150*q_,(.50,.85,1),1.2,P0); light('AREA',P0+V((-3.2,-1,.6)),45*q_,(.35,.70,1),.8,P0); light('AREA',P0+V((3.4,-2.2,1.2)),30*q_,(.7,.9,1),.6,P0); motes(500,P0,(3,3,3),a=.0015,b=.005)
    sh=shafts(12,((-20,40),(-34,-13)),-.05,20,col=(.35,.65,.95),power=.16,w=(.5,2.0)) if v in('three','wide') else None
    def up(u,t):
        w.default_value=t*.35
        if v in('three','wide'):
            for i,d in enumerate(D): d.swim(t+i*.7,.8,'reach',-50,.45); d.apply((lerp(-3+4.6*i,1.4+4.6*i,u),-9.5-1.6*(i%2),-9.6-.5*i),(80,0,96)); TT[i]()
            a=lv((14.5,-27,-19),(10,-24.5,-17.0),sm(u)); aim(c,a,lv((-1,-8,-5.5),(1.5,-8.5,-6),sm(u))); sh(t,a)
        elif v=='along':
            x=lerp(-1.6,3.4,u); D[0].swim(t,.45,'reach',-58,.42); D[0].apply((x,-7.35,-9.15+.04*math.sin(t*1.3)),(66,0,97)); TT[0]((.05,-.05,.10)); k1.location=(x+2.2,-10.4,-10.4); k1.rotation_mode='QUATERNION'; k1.rotation_quaternion=(V((x+.3,-6.4,-8.3))-k1.location).to_track_quat('-Z','Y'); a=V((x,0,0))+lv((3.9,-11.0,-11.5),(2.7,-10.6,-11.1),sm(u)); aim(c,a,(x+.1,-6.7,-8.7))
        elif v=='flash':
            e=max(math.exp(-abs(t-q)*(26 if t<q else 5.5)) for q in(1.4,4.7)); D[0].reset(); d=D[0]; d.swim(t,.12,'reach',-50,.3); j=.10*max(0,1-abs(t-1.85)/.8)+.10*max(0,1-abs(t-5.15)/.8); d.apply((2.4+j,-7.3+j*.6,-9.05-j*.5),(60,8*j*10,97)); TT[0]((.05,-.05,.10)); fl.data.energy=9e5*e; k1.location=(4.6,-10.4,-10.4); k1.data.energy=30; k1.rotation_mode='QUATERNION'; k1.rotation_quaternion=(V((2.7,-6.4,-8.3))-k1.location).to_track_quat('-Z','Y'); s_=j*.35; a=lv((7.8,-13.2,-12.4),(7.0,-12.6,-12.1),u)+V((s_*math.sin(t*41),s_*math.sin(t*37+1),s_*math.sin(t*53))); aim(c,a,(2.6,-6.6,-8.2),roll=s_*.25*math.sin(t*33))
        elif v=='hang':
            d=D[0]; d.reset(); 
            for sd,sx in(('L',1),('R',-1)): d.point('upperarm01.'+sd,(sx*.75,-.25,-.45+.06*math.sin(t*.9))); d.point('lowerarm01.'+sd,(sx*.55,-.55,.05+.06*math.sin(t*.9+.5))); d.x('upperleg01.'+sd,8+5*math.sin(t*.8+sx)); d.x('lowerleg01.'+sd,22); d.x('foot.'+sd,42)
            d.x('head',-16); d.apply(P0+V((0,0,.05*math.sin(t*.7))),(6,2*math.sin(t*.5),lerp(-25,10,u))); a=P0+lv((1.5,-3.6,-2.6),(.5,-3.2,-2.9),sm(u)); aim(c,a,P0+V((0,0,.45)))
        elif v in('drop','stars'):
            d=D[0]; d.swim(t,.5,'trail',18,.5); z=-1.05*t; d.apply(P0+V((0,0,1.6+z)),(6*math.sin(t*.8),0,lerp(-10,40,u))); a=P0+lv((.8,-2.6,1.6),(.5,-1.9,1.9),sm(u))+V((0,0,z*.45)); aim(c,a,P0+V((0,0,1.35+z)))
        elif v in('pair','slack','come'):
            pull=max(0,1-abs(t-1.6)/.28)+max(0,1-abs(t-3.0)/.28)+max(0,1-abs(t-3.7)/.28) if v=='pair' else 0; A=P0+V((-1.55,0,.1)); B=P0+V((1.75,.35,-.15)); d,e=D
            for q,sx0,look in((d,1,1),(e,-1,0)):
                q.reset()
                for sd,sx in(('L',1),('R',-1)): q.x('upperleg01.'+sd,10+9*math.sin(t*1.5+sx+look)); q.x('lowerleg01.'+sd,26); q.x('foot.'+sd,40)
                q.point('upperarm01.R',(-.5,-.35,-.75)); q.point('lowerarm01.R',(-.3,-.85,-.2)); q.point('upperarm01.L',(.35,-.75-.0*pull,-.35)); q.point('lowerarm01.L',(-.05,-.98,.10))
            if v=='come':
                m=sm((t-1.6)/1.0); g=max(0,t-2.2)**1.5*.24; e.swim(t,m,'reach' if m>.5 else 'fold',-55*m,.8); e.apply(B+V((-g,0,.1*m)),(78*m,0,lerp(120,-90,m))); d.x('head',22); d.apply(A,(8,4*math.sin(t),70)); ln(d.world('wrist.L',True),e.world('wrist.L',True),.30+.25*(1-m)); aim(c,P0+lv((.3,-5.4,.6),(-.5,-3.7,.5),sm(u)),P0+lv((.2,0,.2),(-.7,0,.3),sm(u)))
            else:
                k=pull*.16; d.apply(A+V((0,0,.04*math.sin(t))),(8,0,82)); e.apply(B+V((-k*1.0,0,.04*math.sin(t+1))),(6,0,-86)); sg=.34-.30*min(1,pull) if v=='pair' else lerp(.12,.02,sm((t-1.5)/3.5)); ln(d.world('wrist.L',True),e.world('wrist.L',True),max(.02,sg),.02*(1-min(1,pull)),t)
                if v=='slack': lv_=sm((t-1)/4); e.apply(B+V((-.55*lv_,.3*lv_,-5.5*lv_**1.4)),(6+30*lv_,0,-86))
                aim(c,P0+lv((.9,-5.2,.35),(-.2,-4.2,.15),sm(u)),P0+V((.05,0,.22)))
    return up
def limpet_obj(parent=None):
    "clamp-on mine, axis +z, 24 cm across. clock behind a glass in its face"
    cs=mat('case',(.045,.055,.040),.42,.6,bump=[(30,.25),(180,.1)],var=((.09,.075,.045),12,.45,.7)); br=mat('brs',(.78,.52,.20),.24,1,bump=[(120,.05)]); st=mat('stl',(.45,.46,.47),.3,1); rb=mat('rbr',(.012,.012,.012),.7); bk=mat('bck',(.012,.012,.012),.6); wh=emat('num',(.75,.74,.66),.25); rd=emat('sec',(1,.10,.05),1.2); G=link(bpy.data.objects.new('LM',None)); O=[]; n=96
    cr=lambda r,z,k=n:[(r*math.cos(2*math.pi*i/k),r*math.sin(2*math.pi*i/k),z) for i in range(k)]
    O.append(loft('body',[cr(r,z) for z,r in((-.060,.100),(-.055,.112),(-.010,.118),(.020,.118),(.034,.110),(.036,.074),(.030,.070),(.006,.069),(.005,.001))],cs)); O.append(loft('ring',[cr(r,z) for z,r in((.034,.0705),(.034,.080),(.042,.079),(.043,.0745),(.040,.0700))],br,False)); O.append(loft('rub',[cr(r,z) for z,r in((-.070,.104),(-.071,.112),(-.060,.118),(-.056,.112))],rb,False))
    for i in range(8): a=2*math.pi*(i+.5)/8; O.append(cyl((.093*math.cos(a),.093*math.sin(a),.030),(.093*math.cos(a),.093*math.sin(a),.041),.0062,st,6))
    for i in range(3):
        a=2*math.pi*i/3+.5; ca,sa=math.cos(a),math.sin(a); O.append(tube('clamp',[(.112*ca,.112*sa,.0),(.140*ca,.140*sa,-.005),(.146*ca,.146*sa,-.045),(.128*ca,.128*sa,-.072)],.0085,st,8)); O.append(cyl((.140*ca,.140*sa,-.02),(.140*ca,.140*sa,.030),.0055,br)); O.append(box((.140*ca,.140*sa,.034),(.034,.007,.010),br,a+1.57,.002))
    def gear(R_,T_,z,x,y,sgn,sp):
        vs=[];k=T_*4
        for zz in(z,z+.003):
            for i in range(k): r=R_*(1.0 if i%4<2 else .90); a=2*math.pi*i/k; vs.append((r*math.cos(a),r*math.sin(a),zz))
        g=mesh('gear',vs,[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],br,False); g.location=(x,y,0); h=link(bpy.data.objects.new('gh',None)); g.parent=G
        for j in range(5): a=2*math.pi*j/5; q=cyl((R_*.55*math.cos(a),R_*.55*math.sin(a),z+.0025),(R_*.55*math.cos(a),R_*.55*math.sin(a),z+.0036),R_*.17,bk,16); q.parent=g
        q=cyl((0,0,z),(0,0,z+.006),R_*.12,st,16); q.parent=g; return g,sgn*sp
    GS=[gear(.030,40,.010,-.030,.020,1,.25),gear(.020,26,.0135,.012,.040,-1,.385),gear(.024,32,.0095,.030,.000,1,.31),gear(.015,20,.014,-.008,-.032,-1,.5),gear(.012,16,.012,.036,-.036,1,1.1)]
    dl=O.append(loft('dial',[cr(r,z,64) for z,r in((.020,.030),(.0215,.0302),(.0215,.0002))],bk)); 
    for i in range(12): a=2*math.pi*i/12; O.append(box((.0255*math.cos(a),.0255*math.sin(a),.0218),(.006 if i%3==0 else .0035,.0011,.0004),wh,a,0))
    hd=link(bpy.data.objects.new('hd',None)); q=box((.011,0,.0235),(.030,.0012,.0008),rd,0,0); q.parent=hd; hd.parent=G; h2=link(bpy.data.objects.new('h2',None)); q=box((.007,0,.0228),(.017,.0020,.0008),wh,0,0); q.parent=h2; h2.parent=G
    g=bpy.data.materials.new('gls2'); g.use_nodes=True; nt=g.node_tree; ou=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'][0]; tr=nt.nodes.new('ShaderNodeBsdfTransparent'); gs=nt.nodes.new('ShaderNodeBsdfGlossy'); gs.inputs['Roughness'].default_value=.03; mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.06; nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(gs.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],ou.inputs[0]); O.append(loft('glass',[cr(r,z) for z,r in((.038,.072),(.042,.050),(.043,.001))],g,False))
    for o in O:
        if o: o.parent=G
    def upd(t):
        for (o,s) in GS: o.rotation_euler=(0,0,t*s*1.6)
        hd.rotation_euler=(0,0,-math.radians(6*math.floor(t*2)/2*2)); h2.rotation_euler=(0,0,-.9-t*.02)
    return G,upd
@sc('limpet')
def limpet(v):
    if v=='clock':
        lib.MURK.update(k=.0001); G,uc=limpet_obj(); fl=mat('tb',(.014,.015,.017),.30,bump=[(12,.1)],coat=.25); mesh('tb',[(-3,-3,-.072),(3,-3,-.072),(3,3,-.072),(-3,3,-.072)],[(0,1,2,3)],fl,False); world(col=(.012,.016,.022),strength=.5); light('AREA',(-.35,-.25,.45),5.0,(1,.88,.70),.16,(0,0,0)); light('AREA',(.45,.40,.30),5.0,(.45,.72,1),.25,(0,0,0)); light('AREA',(.05,-.10,.40),.9,(1,.95,.85),.05,(0,0,.02)); c=cam((0,-.3,.3),(0,0,0),55,.4,5.6)
        def up(u,t): uc(t); G.rotation_euler=(0,0,lerp(-.25,.25,u)); a=lv((-.26,-.34,.24),(.03,-.13,.24),sm(u)); aim(c,a,lv((0,0,-.01),(.0,.005,.015),sm(u))); c.data.dof.focus_distance=(a-V((0,-.01,.02))).length
        return up
    up0=S['hand'][1](); c=bpy.context.scene.camera; up0(1,7,0); dv=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; h=dv.matrix_world@dv.pose.bones['finger3-1.L'].head; G,uc=limpet_obj(); lib.MURK.update(NIGHT,k=.40); G.scale=(1.35,)*3; G.rotation_euler=(math.radians(-90),0,0); G.rotation_euler=(math.radians(90)+math.pi,0,0); G.location=(h.x+.285,-.98+.095,h.z+.02); uc(1); mt=[m for m in bpy.data.materials if m.use_nodes and not m.get('fogdone')]; refog(); light('AREA',(h.x+.9,-.35,h.z+.8),7,(1,.85,.62),.25,G.location); light('AREA',(h.x-.4,-.2,h.z-.6),5,(.4,.8,1),.4,G.location)
    def up(u,t):
        k=u if v=='touch' else .93+.07*u
        up0(k,t if v=='touch' else 6.5+.3*math.sin(t*.8),0); uc(t); g=G.location
        if v=='touch': a=lv(V(h)+V((.05,.62,.42)),g+V((.24,.46,.24)),sm(u)); aim(c,a,V(h).lerp(g,.2+.45*sm(u)))
        else: a=lv(g+V((-.42,.52,.18)),g+V((.10,.50,.10)),sm(u)); aim(c,a,g+V((-.03,-.03,0)))
        c.data.dof.focus_distance=(g-a).length-.05
    return up
# ---------------------------------------------------------------- the pigs
def pig(head=True,riders=2):
    e=link(bpy.data.objects.new('pig',None)); bd=mat('pg',(.055,.070,.075),.42,.3,bump=[(8,.12),(60,.08)],var=((.10,.085,.06),2.2,.52,.76)); dk=mat('pd',(.02,.022,.024),.6); wh=mat('pw',(.14,.13,.10),.45,.3,bump=[(20,.1)]); br=mat('pb',(.45,.32,.14),.35,1); O=[]; cr=lambda x,r,k=40:[(x,r*math.cos(2*math.pi*i/k),r*math.sin(2*math.pi*i/k)) for i in range(k)]
    O.append(loft('tb',[cr(x,r) for x,r in((-2.9,.05),(-2.7,.12),(-2.2,.21),(-1.6,.262),(-.5,.27),(1.3,.27),(1.62,.268),(1.64,.255))],bd)); W_=loft('wh',[cr(x,r) for x,r in((1.66,.255),(1.68,.270),(2.7,.27),(3.0,.262),(3.22,.225),(3.36,.150),(3.42,.06),(3.43,.001))],wh); wn=link(bpy.data.objects.new('wn',None)); wn.parent=e; W_.parent=wn
    for q in(1.95,2.6): r=loft('bd',[cr(q-.02,.274),cr(q+.02,.274)],dk,False); r.parent=wn
    hk=tube('hk',[(2.2,0,.27),(2.2,0,.36),(2.35,0,.36),(2.35,0,.27)],.018,dk,8); hk.parent=wn
    O.append(loft('shield',[[(x+.10*abs(y)*2,y,z) for y in[-.27+.054*i for i in range(11)]]+[(x+.02+.10*abs(y)*2,y,z) for y in[.27-.054*i for i in range(11)]] for x,z in((1.12,.20),(1.02,.55),(.86,.80))],bd)); O.append(box((-.42,0,.36),(.55,.40,.26),bd,bev=.05)); O.append(box((-1.95,0,.42),(.5,.36,.30),bd,bev=.05)); O.append(box((.42,0,.28),(.42,.24,.10),dk,bev=.03)); O.append(box((-1.10,0,.28),(.42,.24,.10),dk,bev=.03))
    for a in range(4): O.append(box((-2.72,0,0),(.42,.02,1.05),bd,0,.008)); O[-1].rotation_euler=(math.radians(45+90*a),0,0) if a<2 else (0,0,0); 
    O.append(loft('shr',[cr(x,r) for x,r in((-3.10,.33),(-3.10,.35),(-2.78,.37),(-2.78,.35))],bd,False)); pr=link(bpy.data.objects.new('pr',None)); pr.parent=e; pr.location=(-2.98,0,0)
    for k in range(3): b=mesh('bl',[(-.03,0,.04),(.04,.05,.04),(.05,.13,.20),(.02,.10,.31),(-.05,-.02,.30),(-.05,-.05,.16)],[(0,1,2,5),(5,2,3,4)],br); b.modifiers.new('s','SOLIDIFY').thickness=.012; b.parent=pr; b.rotation_euler=(2*math.pi*k/3,0,0)
    for o in O: o.parent=e
    R_=[Diver() for _ in range(riders)]
    def pose(t,M,lean=(22,14),duck=0):
        e.matrix_world=M; pr.rotation_euler=(t*14,0,0); bpy.context.view_layer.update()
        for i,d in enumerate(R_):
            d.reset()
            for sd,sx in(('L',1),('R',-1)):
                d.rot['upperleg01.'+sd]=Quaternion((0,1,0),math.radians(-sx*16))@Quaternion((1,0,0),math.radians(-66)); d.x('lowerleg01.'+sd,92); d.x('foot.'+sd,30+4*math.sin(t*2+i)); d.point('upperarm01.'+sd,(sx*.30,-.72,-.45-.1*i)); d.point('lowerarm01.'+sd,(-sx*.10,-.95,.12))
            d.x('spine03',lean[i]*.5+duck*18); d.x('spine01',lean[i]*.5+duck*18); d.x('head',-lean[i]*.6+duck*8+3*math.sin(t*1.3+i)); d.x('neck01',4)
            d.apply((0,0,0),(0,0,0),(0,0,.93)); d.rig.matrix_world=M@Matrix.Translation((.42-1.52*i,0,.40))@Euler((0,0,math.radians(90))).to_matrix().to_4x4()@Matrix.Translation((0,0,-.93))
        bpy.context.view_layer.update()
    return e,wn,R_,pose
def Mx(p,rz=0,ry=0,rx=0): return Matrix.Translation(p)@Euler((math.radians(rx),math.radians(ry),math.radians(rz))).to_matrix().to_4x4()
def bubs(n,seed=1):
    m=mat('bub',(.6,.75,.8),.05); q=m.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(.5,.8,.95,1); q.inputs['Emission Strength'].default_value=.25; return particles(n,[(-1,1)]*3,m,.004,.02,seed)
@sc('maiale')
def maiale(v):
    lib.MURK.update(NIGHT,k={'three':.045,'side':.13,'nose':.16,'wash':.10,'sink':.12,'under':.045}[v]); L=[pig() for _ in range(3 if v=='three' else 1)]
    if v=='three':
        sb=mat('sub',(.05,.058,.062),.55,bump=[(1.5,.3),(12,.1)]); cr=lambda x,a,b,z0=0:[(x,a*math.cos(2*math.pi*i/40),z0+b*math.sin(2*math.pi*i/40)) for i in range(40)]; loft('sub',[cr(x,a,b) for x,a,b in((-34,.1,.4),(-30,1.0,1.4),(-20,2.6,2.6),(-6,3.2,3.0),(10,3.2,3.0),(22,2.2,2.4),(30,.8,1.6),(33,.1,1.0))],sb).location=(-6,13,-3.2); loft('tw',[[(x*k,y*k,z) for x,y in((3.6,0),(2.8,.9),(-2,1.1),(-4,.6),(-4,-.6),(-2,-1.1),(2.8,-.9))] for z,k in((0,1.05),(2.0,.95),(3.0,.9))],sb).location=(-4,13,-.5); [cyl((x,13,2.2),(x,13,5.5),.10,sb) for x in(-4.5,-3.6)]
        for x in(-16,4): 
            for q in(0,): cyl((x-3.6,13,.55),(x+3.6,13,.55),.85,sb)
    if v=='sink': seabed(-3.2,40,.18)
    if v in('wash','under'): append('ship.blend',skip=('l','c'))
    refog(); murk_world(.6); w=surface(300,bright=1.3,col=(.40,.72,.95)); bpy.data.objects['surface'].location.z={'three':9,'side':6,'nose':7,'wash':0,'sink':9,'under':0}[v]; Q=V((0,0,0)) if v not in('wash','under') else V((-84,-7.5,-10.5)) if v=='wash' else V((0,-9,-11)); K=light('AREA',Q+V((.5,-2.5,4.2)),420 if v!='three' else 2600,(.5,.85,1),1.8 if v!='three' else 5,Q); light('AREA',Q+V((-5,-2,.8)),170,(.35,.70,1),1.5,Q); light('AREA',Q+V((4.5,-3.0,.4)),110,(.75,.9,1),1.0,Q); motes(700,Q,(5,4,2.5),a=.0015,b=.006); lm=light('POINT',(0,0,0),0,(1,.85,.55),.05); c=cam((0,-8,0),(0,0,0),32)
    def up(u,t):
        w.default_value=t*.35
        if v=='three':
            for i,(e,wn,R_,ps) in enumerate(L): ps(t+i,Mx((lerp(-6.5,6,u)+[0,-5.6,-1.6][i]+(0 if i else 1.5),[0,3.2,7.0][i],[-.4,.9,-1.7][i]+.12*math.sin(t*.8+i)),[-6,-2,4][i],2*math.sin(t*.6+i)))
            aim(c,lv((8.5,-9.5,-2.6),(11.5,-8.0,-1.8),sm(u)),lv((-1,3,.3),(3.2,2.5,-.1),sm(u)))
        elif v in('side','under'):
            x=lerp(-4.2,2.6,u); L[0][3](t,Mx(Q+V((x,0,.08*math.sin(t*.9))),0,1.5*math.sin(t*.7),2*math.sin(t*.8)))
            if v=='side': aim(c,lv((1.6,-5.6,-.5),(3.8,-4.4,.75),sm(u)),lv((-2.0,0,.35),(1.6,0,.45),sm(u)))
            else: aim(c,Q+lv((7.5,-11.5,-5.0),(6,-10,-4.4),sm(u)),Q+lv((-1,4,2.6),(1,3,2.2),sm(u)))
        elif v=='nose':
            d=sm((t-2.6)/3.6); L[0][3](t,Mx((-1.0*d,0,.05*math.sin(t)),0,0)); L[0][1].location=(1.6*d,0,-.42*d*d); L[0][1].rotation_euler=(0,math.radians(9*d),0); aim(c,lv((2.4,-4.6,1.3),(3.6,-3.6,.55),sm(u)),lv((.6,0,.3),(1.7,0,.05),sm(u)))
        elif v=='wash':
            x=lerp(-1.6,1.2,u); s_=.06; L[0][3](t,Mx(Q+V((x,.0,s_*math.sin(t*5))),0,2.5*math.sin(t*3.1),4*math.sin(t*3.7)),(30,30),sm((t-.8)/.8)); aim(c,Q+lv((5.4,-6.4,-1.7),(4.3,-5.6,-1.2),sm(u))+V((.03*math.sin(t*23),0,.03*math.sin(t*19))),Q+V((-1.0,1.2,1.9)))
        else:
            z=lerp(.9,-2.75,sm(t/4.6)); L[0][3](t if t<2 else 2,Mx((0,0,z),0,lerp(0,7,sm((t-1)/3)),6*sm((t-3)/2))); K.data.energy=lerp(420,70,sm((t-2)/4)); aim(c,lv((4.6,-6.0,.2),(3.6,-5.0,-1.6),sm(u)),lv((0,0,.6),(.2,0,-2.3),sm(u)))
    return up
@sc('mud')
def mud(v):
    lib.MURK.update(NIGHT,k=.075,top=(.022,.070,.085)); e,wn,R_,ps=pig(riders=0); dv=Diver(); append('ship.blend',skip=('l','c')); Z0=-12.6; seabed(Z0,60,.16); sl=light('POINT',(0,0,0),30,(1,.86,.60),.05); refog(); murk_world(.5); Q=V((0,-4.2,Z0)); light('AREA',Q+V((1.5,-5,4.2)),420,(.5,.85,1),2.2,Q); light('AREA',Q+V((-5,-1,1.6)),150,(.35,.7,1),1.4,Q); motes(900,Q+V((0,-.5,1.0)),(5,3,1.1),a=.002,b=.009,seed=5); dust=[ball((0,0,-99),(1,1,1),mat('d',(.07,.075,.06),1),2) for _ in range(0)]; w=surface(500,bright=1.0,col=(.4,.72,.95)); c=cam((0,0,0),(0,1,0),28)
    sm_=[]; mm=bpy.data.materials.new('siltc'); mm.use_nodes=True; nt=mm.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; f_=math_(nt,'POWER',math_(nt,'SUBTRACT',1.0,lw.outputs['Facing']),2.0); at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_type='OBJECT'; at.attribute_name='pw'; df=nt.nodes.new('ShaderNodeEmission'); df.inputs[0].default_value=(.020,.040,.046,1); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(math_(nt,'MULTIPLY',f_,at.outputs['Fac']),mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(df.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); mm['fogdone']=1; rng=random.Random(8)
    for i in range(16): b=ball((0,0,-50),(1,1,1),mm,3); b.visible_shadow=False; b['pw']=0.0; sm_.append((b,rng.uniform(0,6),rng.uniform(-.8,.8),rng.uniform(-.5,.5),rng.uniform(.6,1.3)))
    def up(u,t):
        w.default_value=t*.3; mv=0
        if v=='pull':
            ph=(t%2.4)/2.4; st=math.floor(t/2.4); p_=sm(ph/.45); mv=.24*(st+p_); 
        X=mv; ps(0,Mx(Q+V((-1.5+X,0,.27)),0,-2,8)); dv.reset(); back=math.sin(math.pi*min(1,((t%2.4)/2.4)/.45)) if v=='pull' and (t%2.4)/2.4<.45 else 0
        for sd,sx in(('L',1),('R',-1)): dv.x('upperleg01.'+sd,-52+(18 if sd=='L' else 0)); dv.x('lowerleg01.'+sd,84-(30 if sd=='L' else 0)); dv.x('foot.'+sd,20); dv.point('upperarm01.'+sd,(sx*.20,-.80,-.62)); dv.point('lowerarm01.'+sd,(-sx*.06,-.86,-.50+.12*back))
        dv.x('spine03',34-20*back); dv.x('head',-10); g=Q+V((2.52+X+.10*back,0,.50))
        if v=='wide': dv.x('head',28+3*math.sin(t)); g=Q+V((1.9,-1.25,.60)); dv.apply(g,(0,0,150))
        else: dv.apply(g,(-6*back,0,-90))
        h=dv.world('wrist.L',True); sl.location=(h.x+.1,h.y-.5,h.z+.35); sl.data.energy=14
        for b,ph_,a,y,s_ in sm_:
            q=((t+ph_)%6)/6; b.location=Q+V((1.6+X+a*1.6-q*.8,y*1.7,.0+q*.5)); r=(.15+.42*q)*s_; b.scale=(r*1.6,r,r*.6); b['pw']=(.42 if v=='pull' else .16)*math.sin(math.pi*q); b.update_tag()
        if v=='wide': aim(c,Q+lv((9,-11,1.0),(6.6,-8.2,.85),sm(u)),Q+lv((-.5,3,3.0),(.2,1.5,2.0),sm(u)))
        else: aim(c,Q+lv((4.6,-4.4,.55),(3.4,-3.5,.75),sm(u))+V((X*.6,0,0)),Q+V((1.2+X*.6,.2,.75)))
    return up
# ---------------------------------------------------------------- steel rooms
def seated():
    e,rig=man(); bo=mat('trs',(.022,.022,.026),.85); [setattr(q,'hide_render',False) for q in ()]; 
    for sx in(-1,1):
        for a,b,r in(((sx*.10,.02,.86),(sx*.14,-.46,.88),.085),((sx*.14,-.46,.88),(sx*.13,-.42,.44),.062)): tube('lg',[a,V(a).lerp(V(b),.5),b],r,bo,8).parent=e; ball(b,(r,r,r),bo,3).parent=e
        f=ball((sx*.13,-.50,.41),(.05,.13,.045),bo,2); f.parent=e
    for o in list(e.children):
        if o.name.startswith('peak') or o.name.startswith('cap'): o.hide_render=True
    hr=ball((0,-.035,1.70),(.088,.105,.085),mat('hair',(.015,.012,.010),.7),3); hr.parent=e; return e
@sc('cell')
def cell(v):
    lib.MURK.update(k=.0001); wl=mat('cw',(.19,.20,.19),.55,.2,bump=[(2.5,.35),(40,.08)],var=((.10,.075,.05),1.8,.52,.78)); fl=mat('cf',(.06,.062,.065),.18 if v in('wet','empty') else .4,.2,bump=[(3,.25),(60,.08)]); dk=mat('cd',(.05,.052,.055),.45,.4); wo=mat('bn',(.09,.06,.035),.6,bump=[(30,.2)]); X,Y,H_=2.7,3.4,2.25
    mesh('f',[(0,0,0),(X,0,0),(X,Y,0),(0,Y,0)],[(0,1,2,3)],fl,False); mesh('c',[(0,0,H_),(X,0,H_),(X,Y,H_),(0,Y,H_)],[(0,3,2,1)],wl,False); mesh('b',[(0,Y,0),(X,Y,0),(X,Y,H_),(0,Y,H_)],[(0,1,2,3)],wl,False); mesh('l',[(0,0,0),(0,Y,0),(0,Y,H_),(0,0,H_)],[(0,1,2,3)],wl,False); mesh('r',[(X,0,0),(X,Y,0),(X,Y,H_),(X,0,H_)],[(0,3,2,1)],wl,False)
    for x in(.0,.68,1.35,2.02,X): box((x,Y-.05,H_/2),(.05,.10,H_),wl,bev=.01)
    for y in(.5,1.3,2.1,2.9): box((.05,y,H_/2),(.10,.05,H_),wl,bev=.01); box((X/2,y,H_-.06),(X,.05,.12),wl,bev=.01)
    for z in(.45,1.75): 
        for i in range(26): ball((.06+i*.103,Y-.005,z),(.012,.008,.012),wl,1)
    for x,r in((.35,.045),(.48,.025),(2.4,.06)): cyl((x,Y-.16,0),(x,Y-.16,H_),r,dk)
    tube('pp',[(0,Y-.3,1.98),(1.3,Y-.3,1.98),(X,Y-.3,1.98)],.04,dk)
    box((1.35,Y-.42,.43),(1.7,.42,.045),wo,bev=.01); [box((x,Y-.42,.21),(.05,.36,.42),dk) for x in(.62,2.08)]
    # door in the right wall
    D=link(bpy.data.objects.new('D',None)); D.location=(X-.04,.95,0); d=[box((0,.42,1.0),(.05,.84,1.75),dk,bev=.03),box((-.04,.42,1.0),(.03,.62,1.5),wl,bev=.03)]+[box((-.06,.10+.0,z),(.05,.12,.05),dk,bev=.01) for z in(.4,1.0,1.6)]
    for o in d: o.parent=D
    box((X-.006,1.37,1.0),(.01,1.0,1.95),dk); box((X-.012,1.37,1.0),(.01,.74,1.68),emat('hole',(1,.80,.52),1.6 if v=='door' else 0) if v=='door' else dk,bev=0)
    lb=emat('bulb',(1,.74,.42),45); B=link(bpy.data.objects.new('B',None)); B.location=(1.35,1.9 if v not in('sit','ask') else 2.72,H_); q=[cyl((0,0,0),(0,0,-.32),.006,dk),cyl((0,0,-.32),(0,0,-.38),.022,dk),ball((0,0,-.425),(.033,.033,.045),lb,3)]; 
    for o in q: o.parent=B
    pl=light('POINT',(0,0,-.5),62,(1,.74,.44),.04); pl.parent=B; world(col=(.01,.012,.016),strength=.3); fill=light('AREA',(.4,.3,1.9),3.0,(.4,.6,1),.8,(1.4,3,.8))
    M=None
    if v in('sit','ask'): M=seated(); M.location=(1.32,2.0,-.40); box((1.32,2.05,.44),(.40,.38,.05),wo,.1,.01); [cyl((1.32+dx,2.05+dy,0),(1.32+dx,2.05+dy,.42),.018,wo) for dx in(-.15,.15) for dy in(-.14,.14)]; M.rotation_euler=(math.radians(7),0,math.radians(-6))
    if v in('wet','empty'):
        for i in range(5): ft=mat('ftp',(.02,.024,.028),.03); o=ball((.95+.20*(i%2)+.06*i,.7+.42*i,.001),(.05,.13,.002),ft,2)
        box((.70,Y-.45,.47),(.55,.36,.05),mat('blk',(.10,.10,.09),.95,bump=[(20,.4)]),.15,.02)
    if v=='door': out=light('AREA',(X-.03,1.4,1.1),60,(1,.80,.52),.8,(1.0,1.7,.6)); w2=[box((X-.0,1.37,1.0),(.001,.001,.001),dk)]
    c=cam((.4,.2,1.4),(1.35,3,1),26,2.6,3.5)
    def up(u,t):
        an=(.05 if v in('sit','ask') else .16)*math.sin(t*1.5); B.rotation_euler=(an,an*.6,0); pl.data.energy=62*(1+.04*math.sin(t*23)*math.sin(t*3.7)); D.rotation_euler=(0,0,0)
        if v=='sit': aim(c,lv((.75,-.75,.80),(1.05,-.25,.95),sm(u)),lv((1.35,2.0,.95),(1.33,2.0,1.02),sm(u)))
        elif v=='ask': aim(c,lv((2.45,.05,1.35),(2.25,.45,1.30),sm(u)),lv((1.25,2.1,1.0),(1.28,2.1,1.08),sm(u)))
        elif v=='door': k=sm((t-1)/3.4); D.rotation_euler=(0,0,math.radians(lerp(64,0,k))); out.data.energy=60*(1-k)**1.5; pl.data.energy=22; pl.data.energy=62*(1-.0*k); aim(c,lv((.35,.30,1.35),(.42,.55,1.3),sm(u)),lv((2.6,1.6,1.05),(2.55,1.7,1.0),sm(u)))
        elif v=='wet': aim(c,lv((.40,.22,1.5),(.55,.75,1.25),sm(u)),lv((1.5,2.9,.65),(1.45,2.9,.55),sm(u)))
        else: aim(c,lv((2.3,.25,.75),(1.9,.7,1.25),sm(u)),lv((1.1,2.8,.45),(1.15,2.9,.60),sm(u)))
        c.data.dof.focus_distance=(V((1.35,2.8,.9))-c.location).length
    return up
@sc('chamber')
def chamber(v):
    lib.MURK.update(k=.0001); st=mat('tk',(.16,.19,.17),.42,.35,bump=[(3,.25),(50,.08)],var=((.10,.085,.06),2.0,.55,.8)); br=mat('cb',(.62,.42,.17),.28,1,bump=[(80,.05)]); dk=mat('cdk',(.03,.032,.035),.5); fl=mat('cfl',(.07,.068,.062),.45,bump=[(4,.2)]); wt=mat('cwl',(.13,.14,.14),.8,bump=[(12,.15)]); R_=1.05; n=96
    ring=lambda r0,r1,y0,y1,m,cx=0,cz=1.3:loft('rg',[[(cx+r*math.cos(2*math.pi*i/n),y,cz+r*math.sin(2*math.pi*i/n)) for i in range(n)] for r,y in((r0,y1),(r1,y1),(r1*1.0,y0),(r0,y0),(r0,y1))],m,False)
    ring(R_-.05,R_,.0,4,st); ring(R_-.02,R_+.12,-.02,.12,st); ring(R_-.02,R_+.12,1.6,1.72,st)
    for i in range(20): a=2*math.pi*i/20; cyl((1.11*math.cos(a),-.05,1.3+1.11*math.sin(a)),(1.11*math.cos(a),.02,1.3+1.11*math.sin(a)),.030,br,6)
    mesh('fl',[(-5,-6,0),(5,-6,0),(5,6,0),(-5,6,0)],[(0,1,2,3)],fl,False); mesh('bw',[(-5,2.5,0),(5,2.5,0),(5,2.5,4),(-5,2.5,4)],[(0,1,2,3)],wt,False)
    for x in(-.7,.7): box((x,.9,.18),(.22,1.6,.36),dk)
    HX=1.12; D=link(bpy.data.objects.new('D',None)); D.location=(HX,-.03,1.3); wr=.17; wx=-HX; O=[]
    # door disc with a window hole
    vs=[];fs=[]; k=n
    prof=[(wr,.0),(wr,-.10),(R_*.98,-.10),(R_+.04,-.07),(R_+.04,.0),(wr,.0)]; ds=loft('door',[[(wx+r*math.cos(2*math.pi*i/k),y,r*math.sin(2*math.pi*i/k)) for i in range(k)] for r,y in prof],st,False); O.append(ds); O.append(loft('wr',[[(wx+r*math.cos(2*math.pi*i/k),y,r*math.sin(2*math.pi*i/k)) for i in range(k)] for r,y in((wr-.012,-.09),(wr-.012,-.15),(wr+.055,-.15),(wr+.06,-.10))],br,False))
    for i in range(8): a=2*math.pi*(i+.5)/8; O.append(cyl((wx+.198*math.cos(a),-.15,.198*math.sin(a)),(wx+.198*math.cos(a),-.17,.198*math.sin(a)),.012,dk,6))
    for a in(20,65,115,160,200,245,295,340): a=math.radians(a); O.append(box((wx+.80*math.cos(a),-.13,.80*math.sin(a)),(.10,.06,.10),br,0,.02)); O[-1].rotation_euler=(0,-a,0)
    wh=link(bpy.data.objects.new('wh',None)); wh.location=(wx,-.26,-.52); wh.parent=D; bpy.ops.mesh.primitive_torus_add(major_radius=.20,minor_radius=.017,location=(0,0,0),rotation=(math.pi/2,0,0)); q=bpy.context.object; q.data.materials.append(br); q.parent=wh
    for a in(0,60,120): q=cyl((-.2*math.cos(math.radians(a)),0,-.2*math.sin(math.radians(a))),(.2*math.cos(math.radians(a)),0,.2*math.sin(math.radians(a))),.011,br); q.parent=wh
    O.append(cyl((wx,-.10,-.52),(wx,-.27,-.52),.03,dk)); [O.append(cyl((-.02,-.05,z),(.06,-.05,z),.04,dk)) for z in(-.5,.5)]
    for o in O: o.parent=D
    # fogged glass
    g=bpy.data.materials.new('fgl'); g.use_nodes=True; nt=g.node_tree; ou=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'][0]; tr=nt.nodes.new('ShaderNodeBsdfTransparent'); df=nt.nodes.new('ShaderNodeBsdfTranslucent'); df.inputs[0].default_value=(.75,.80,.80,1); mx=nt.nodes.new('ShaderNodeMixShader'); tc=nt.nodes.new('ShaderNodeTexCoord'); nz=N(nt,'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=9; nz.inputs['Detail'].default_value=8; nt.links.new(tc.outputs['Object'],nz.inputs[0]); fv=nt.nodes.new('ShaderNodeValue'); fv.outputs[0].default_value=.1; nt.links.new(math_(nt,'MULTIPLY',math_(nt,'ADD',math_(nt,'MULTIPLY',nz.outputs[0],1.1),.05,True),fv.outputs[0],True),mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(df.outputs[0],mx.inputs[2]); gs=nt.nodes.new('ShaderNodeBsdfGlossy'); gs.inputs['Roughness'].default_value=.04; m2=nt.nodes.new('ShaderNodeMixShader'); m2.inputs[0].default_value=.05; nt.links.new(mx.outputs[0],m2.inputs[1]); nt.links.new(gs.outputs[0],m2.inputs[2]); nt.links.new(m2.outputs[0],ou.inputs[0])
    gl=mesh('gl',[(wx+(wr-.005)*math.cos(2*math.pi*i/48),-.085,(wr-.005)*math.sin(2*math.pi*i/48)) for i in range(48)],[tuple(range(48))],g,False); gl.parent=D
    dv=Diver() if v in('face','hand') else None; IL=light('POINT',(0,1.0,2.10),(9 if v in('face','hand') else 32) if v!='empty' else 14,(1,.86,.62),.08); IL2=light('AREA',(.30,-.02,1.62),7,(1,.88,.70),.12,(0,.14,1.3)) if v in('face','hand') else None
    # pressure gauge on the wall beside the tank
    gx=-1.62; cyl((gx,-.02,1.55),(gx,-.10,1.55),.15,br,48); fc=emat('gfc',(.72,.70,.60),.10); cyl((gx,-.101,1.55),(gx,-.104,1.55),.133,fc,48); nd=link(bpy.data.objects.new('nd',None)); nd.location=(gx,-.112,1.55); q=box((.045,0,0),(.11,.003,.007),dk,0,0); q.parent=nd; [box((gx+.115*math.cos(math.radians(a)),-.106,1.55+.115*math.sin(math.radians(a))),(.016,.002,.004),dk,0,0) for a in()]
    for a in range(-40,221,20): q=box((gx+.115*math.cos(math.radians(a)),-.1055,1.55+.115*math.sin(math.radians(a))),(.018,.002,.0045),dk,0,0); q.rotation_euler=(0,-math.radians(a),0)
    tube('gp',[(gx,-.02,1.40),(gx,-.02,1.1),(-1.2,.1,.95),(-1.0,.3,.95)],.018,br,12); cyl((gx,.05,0),(gx,.05,1.75),.04,dk)
    m1=None
    if v in('door','out'): m1,_=man(); m1.location=(-1.55,-1.05,0); m1.rotation_euler=(0,0,math.radians(150))
    world(col=(.02,.025,.03),strength=.35); light('AREA',(-2.2,-3.0,3.3),70,(.62,.78,1),1.0,(0,0,1.2)); light('AREA',(2.6,-1.6,2.6),26,(1,.72,.42),.6,(0,-.1,1.3)); c=cam((0,-3,1.4),(0,0,1.3),35,3,3.2)
    def up(u,t):
        fv.outputs[0].default_value=.03; D.rotation_euler=(0,0,0); nd.rotation_euler=(0,-math.radians(lerp(215,120,u)),0)
        if v in('door','out'):
            k=sm((t-.3)/3.2) if v=='door' else 1; D.rotation_euler=(0,0,math.radians(lerp(72,0,k))); wh.rotation_euler=(0,6.3*sm((t-3.4)/2.2),0) if v=='door' else (0,0,0); a=lv((-2.5,-4.0,1.75),(-1.5,-3.6,1.55),sm(u)); aim(c,a,lv((.1,0,1.25),(0,0,1.25),sm(u)))
        elif v=='empty': fv.outputs[0].default_value=.35; aim(c,lv((.0,-1.35,1.36),(.0,-1.10,1.33),sm(u)),(0,0,1.30))
        else:
            dv.reset(); tw=(math.sin(t*31)*.6+math.sin(t*47))*sm((t-(1.2 if v=='hand' else 5))/1.5)
            dv.x('head',4+2*math.sin(t*.7)+1.6*tw,(1,0,0)); dv.x('head',3*math.sin(t*.45)+1.2*tw,(0,0,1)); hd=dv.world; dv.apply((0,0,0),(0,0,0),(0,0,0)); h=dv.world('head',True).lerp(dv.world('head'),.62); fall=0
            if v=='hand':
                fall=sm((t-4.6)/1.0); fv.outputs[0].default_value=lerp(.04,.80,sm((t-.4)/3.6)); r=sm((t-2.6)/.30)*(1-sm((t-4.9)/.8)); dv.point('upperarm01.L',V((.45,-.35,-.8)).lerp(V((.10,-.90,.30)),r)); dv.point('lowerarm01.L',V((.2,-.7,-.6)).lerp(V((-.45,-.66,.60)),r)); dv.point('wrist.L',V((0,-.5,-.6)).lerp(V((-.05,-.25,.95)),r),twist=80); dv.fingers(-14*r,'L')
            dv.apply((-h.x,(.17 if v=='face' else .43)-(h.y),1.30-h.z-.55*fall),(0,0,0),(0,0,0)); aim(c,lv((-.16,-1.30,1.38),(.05,-.98,1.33),sm(u)),lv((-.02,0,1.30),(0,0,1.30),sm(u))) if v=='hand' else aim(c,lv((-1.15,-1.75,1.55),(-.30,-1.25,1.40),sm(u)),lv((-.55,0,1.40),(-.02,0,1.30),sm(u)))
        c.data.dof.focus_distance=abs(c.location.y)+.0 if v not in('face','hand') else (c.location-V((0,.12,1.3))).length
    return up
# ---------------------------------------------------------------- the ship with a door under the water
@sc('olterra')
def olterra(v):
    lib.MURK.update(NIGHT,k=.055 if v not in('inside','below') else .042); lib.MURK.update(k=.012,top=(.030,.045,.068),mid=(.022,.034,.052),low=(.010,.016,.026)) if v=='night' else None; rs=mat('rust',(.105,.050,.028),.75,bump=[(1.2,.4),(9,.3),(40,.15)],var=((.040,.045,.040),1.3,.42,.66)); dk=mat('odk',(.03,.034,.036),.6); bl=mat('blk',(.045,.050,.052),.6,bump=[(2,.2)],var=((.09,.05,.03),1.1,.5,.75)); wo=mat('owo',(.12,.08,.045),.7,bump=[(20,.2)])
    x0,x1,z0,z1=-2.2,2.2,-4.9,-2.0; L_=46; n=1
    def pan(a,b,c_,d,m):
        k=max(1,int((b-a)/1.5)); j_=max(1,int((d-c_)/1.0)); mesh('pn',[(a+(b-a)*i/k,(.0 if z>-6 else (-(z+6))**1.6*.35),z) for z in[c_+(d-c_)*j/j_ for j in range(j_+1)] for i in range(k+1)],[(j*(k+1)+i,j*(k+1)+i+1,(j+1)*(k+1)+i+1,(j+1)*(k+1)+i) for j in range(j_) for i in range(k)],m)
    for a,b,c_,d in((-L_,x0,-9,.2),(x1,L_,-9,.2),(x0,x1,z1,.2),(x0,x1,-9,z0)): pan(a,b,c_,d,rs)
    pan(-L_,L_,.2,5.2,bl); 
    for a,b in(((x0,z0),(x1,z0)),((x1,z0),(x1,z1)),((x1,z1),(x0,z1)),((x0,z1),(x0,z0))): cyl((a[0],-.05,a[1]),(b[0],-.05,b[1]),.09,dk)
    box((-14,7,8.2),(16,9,6),bl); box((-14,7,12),(11,7,2),bl); cyl((-20,7,8),(-20,7,17),1.5,bl); cyl((14,6,5),(14,6,19),.18,dk); cyl((14,6,18),(4,6,10),.10,dk); cyl((32,6,5),(32,6,17),.15,dk)
    # chamber behind the hole
    Y1=9.0; iw=mat('iw',(.12,.125,.115),.6,bump=[(2,.3)],var=((.13,.07,.04),1.5,.52,.8)); X_=5.2
    for q,m in(([(-X_,.02,-5.6),(X_,.02,-5.6),(X_,Y1,-5.6),(-X_,Y1,-5.6)],iw),([(-X_,.02,1.2),(-X_,Y1,1.2),(X_,Y1,1.2),(X_,.02,1.2)],iw),([(-X_,Y1,-5.6),(X_,Y1,-5.6),(X_,Y1,1.2),(-X_,Y1,1.2)],iw),([(-X_,.02,-5.6),(-X_,Y1,-5.6),(-X_,Y1,1.2),(-X_,.02,1.2)],iw),([(X_,.02,-5.6),(X_,.02,1.2),(X_,Y1,1.2),(X_,Y1,-5.6)],iw)): mesh('ch',q,[(0,1,2,3)],m,False)
    for y in(1.5,3.2,4.9,6.6,8.3): 
        for x in(-X_+.1,X_-.1): box((x,y,-2.2),(.2,.14,6.8),dk)
        box((0,y,1.0),(2*X_,.14,.3),dk)
    lm=emat('ol',(1,.72,.38),60); 
    for x,y in((-2.6,4.2),(2.6,4.2),(0,7.0)): cyl((x,y,1.1),(x,y,-.1),.02,dk); ball((x,y,-.2),(.10,.10,.13),lm,2); light('POINT',(x,y,-.42),420,(1,.74,.42),.10)
    pl=[]; e,wn,R_,ps=pig(riders=2 if v=='out' else 0)
    if v=='night': [setattr(o,'hide_render',True) for o in list(e.children_recursive)]
    if v in('inside','below'):
        for x in(-1.3,1.3): box((x,5.2,-3.55),(.35,1.1,.5),wo); 
        box((0,6.6,-3.95),(7.5,2.6,.10),wo); [cyl((x,6.6,-5.6),(x,6.6,-3.9),.08,dk) for x in(-3.4,-1.2,1.2,3.4)]
        for x,y,a in((-2.3,6.6,175),(2.5,6.5,160),(.4,7.0,190)): m,_=man(); m.location=(x,y,-3.9); m.rotation_euler=(math.radians(12),0,math.radians(a-180))
        sp=light('POINT',(1.9,5.3,-2.7),0,(.8,.92,1),.05); SPK=[ball((0,0,-90),(.014,.014,.014),emat('spk',(1,.75,.35),80),1) for _ in range(26)]
    refog(); murk_world(.55); w=surface(500,bright=1.3,col=(.40,.72,.95)); light('AREA',(8,-34,26),26000 if v in('night','below') else 1500,(.50,.70,1),14,(-6,0,4)); light('AREA',(-7,-8,-2.5),420,(.4,.75,1),2.5,(-3,0,-3.5)); motes(800,(0,-4,-3.8),(6,4,3),a=.002,b=.008); su,us=(None,None); c=cam((0,-10,0),(0,0,0),26); g=light('AREA',(0,1.6,-2.4),260,(1,.74,.42),1.6,(0,-4,-4.6))
    if v=='night':
        bpy.data.objects.remove(bpy.data.objects['surface']); sx,us=sea(scale=1.2); lp=emat('lp2',(1,.68,.34),40); ball((-14,2.2,9),(.16,.16,.2),lp,2); light('POINT',(-14,1.6,8.8),900,(1,.68,.34),.2)
    rng=random.Random(4); SP=[(rng.uniform(-1,1),rng.uniform(-1,.3),rng.uniform(.2,1.4),rng.uniform(0,1)) for _ in range(26)]
    def up(u,t):
        if v!='night': w.default_value=t*.35
        else: us(t)
        if v in('inside','below'):
            ps(0,Mx((0,5.2,-3.02),0)); f=(1 if math.sin(t*17)+math.sin(t*41)>-.4 else .1)*(1 if (t%3.2)<2.3 else 0); sp.data.energy=300*f
            for b,(a,b_,c_,ph) in zip(SPK,SP): q=((t*2.2+ph)%1); b.location=(1.85+a*q*.9,5.25+b_*q*.7,-2.75+c_*q*.9-1.5*q*q) if f>.5 else (0,0,-90)
        if v=='below': aim(c,lv((8,-22,3.6),(-1.4,-8.4,-4.1),sm(t/6.5)),lv((-6,0,4.0),(0,1.5,-3.3),sm(t/6.0)))
        elif v=='inside': aim(c,lv((-.6,-3.4,-3.6),(-.35,1.2,-2.9),sm(u)),lv((0,4.5,-3.3),(.2,6.0,-3.0),sm(u)))
        elif v=='night': aim(c,lv((20,-52,3.0),(12,-44,4.6),sm(u)),lv((-3,0,4.5),(-5,0,5.0),sm(u)))
        elif v=='out': y=lerp(3.2,-7.0,sm(u*.96+.02)); ps(t,Mx((0,y,-3.75+.05*math.sin(t)),-90,1.5*math.sin(t*.7)),(18,14)); aim(c,lv((3.9,-7.6,-4.7),(3.2,-6.2,-4.4),sm(u)),lv((0,0,-3.2),(0,-3.0,-3.0),sm(u)))
        else: aim(c,lv((-5.5,-15,-.55),(-3.5,-13.5,-.10),sm(u)),lv((0,0,-.35),(0,0,-.5),sm(u)))
    return up
@sc('trap')
def trap(v):
    lib.MURK.update(NIGHT,k=.30,top=(.020,.060,.070),mid=(.005,.022,.030),low=(.0008,.005,.008)); dv=Diver(); Z0=0; sd=mat('silt',(.075,.075,.06),.95,bump=[(2.5,.8),(14,.5)]); n=90; rng=random.Random(3); mesh('bed',[(-6+12*i/n,-6+12*j/n,.05*math.sin(i*.31)*math.cos(j*.27)+.03*math.sin(i*.9+j*.5)+rng.uniform(-.006,.006)) for j in range(n+1) for i in range(n+1)],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],sd)
    ms=mat('mn',(.060,.066,.060),.5,.5,bump=[(6,.25),(50,.1)],var=((.12,.065,.035),4,.45,.7)); br=mat('mb',(.45,.32,.13),.35,1); wr=mat('mw',(.62,.50,.30),.35,1); G=link(bpy.data.objects.new('G',None)); cr=lambda r,z,k=64:[(r*math.cos(2*math.pi*i/k),r*math.sin(2*math.pi*i/k),z) for i in range(k)]
    def tell(sc_=1): 
        o=[loft('m',[cr(r*sc_,z*sc_) for z,r in((0,.17),(.01,.185),(.09,.185),(.10,.175),(.105,.10),(.125,.095),(.13,.04),(.15,.035),(.155,.001))],ms)]+[cyl((.135*sc_*math.cos(a),.135*sc_*math.sin(a),.10*sc_),(.135*sc_*math.cos(a),.135*sc_*math.sin(a),.118*sc_),.014*sc_,br,16) for a in(0,2.1,4.2)]; return o
    for o in tell(): o.parent=G
    lo=link(bpy.data.objects.new('L',None)); [setattr(o,'parent',lo) for o in tell(1.12)]; lo.location=(0,0,-.075); lo.rotation_euler=(.05,.03,1)
    cyl((0,0,.0),(0,0,.045),.012,br); W_=line(None,.0022,wr,10); box((-1.5,1.2,.25),(2.2,.12,.5),ms,.5); tube('ch',[(-1.8,.2,.05),(-.9,.5,.06),(-.5,1.2,.05),(.8,1.5,.08)],.03,ms); refog(); murk_world(.5); light('AREA',(.6,-1.0,1.9),46,(.6,.9,1),.5,(0,0,.1)); light('AREA',(-1.6,-.4,.6),12,(.35,.7,1),.6,(0,0,.2)); light('POINT',(.55,-.35,.75),5,(1,.84,.58),.04); motes(420,(0,-.2,.5),(1.1,.8,.5),a=.0008,b=.0035); c=cam((0,-1,.3),(0,0,.1),42,1,3.2)
    def up(u,t):
        k=sm((t-1.0)/3.2); z=.015+.26*k; tw=.0025*math.sin(t*37)*sm((t-3.6)/.5); G.location=(tw,0,z); G.rotation_euler=(.10*math.sin(t*.9)*k,.08*k,0); W_((0,0,.045),(tw,0,z+.005),.035*(1-k),.008*(1-k),t); dv.reset()
        for sd,sx in(('L',1),('R',-1)): dv.point('upperarm01.'+sd,(sx*.55,-.70,-.55)); dv.point('lowerarm01.'+sd,(-sx*.42,-.62,-.72)); dv.x('upperleg01.'+sd,-70); dv.x('lowerleg01.'+sd,96)
        dv.x('spine03',26); dv.x('head',26); dv.apply((0,0,0),(0,0,0),(0,0,0)); h=(dv.world('wrist.L',True)+dv.world('wrist.R',True))/2; M=Matrix.Translation(V((0,0,z+.05))-h+V((0,.02,0))); dv.rig.matrix_world=M@dv.rig.matrix_world; bpy.context.view_layer.update(); a=lv((.62,-1.15,.50),(.40,-1.20,.24),sm(u)); aim(c,a,lv((0,0,.20),(0,0,.20),sm(u))); c.data.dof.focus_distance=(a-V((0,-.05,.1))).length
    return up
if __name__=='__main__': run()
