"3D scenes for parts 3 to 7"
from shots3 import *
def hover(d,p,t,ph=0,yaw=0,arms='down',look=-8,pitch=6):
    d.reset()
    for sd,sx in(('L',1),('R',-1)):
        if arms=='down': d.point('upperarm01.'+sd,(sx*.55,-.20,-.70+.04*math.sin(t*.9+ph))); d.point('lowerarm01.'+sd,(sx*.25,-.60,-.45))
        elif arms=='ready': d.point('upperarm01.'+sd,(sx*.50,-.55,-.45)); d.point('lowerarm01.'+sd,(sx*.05,-.92,.10+.04*math.sin(t+ph)))
        d.x('upperleg01.'+sd,8+6*math.sin(t*1.1+ph+sx)); d.x('lowerleg01.'+sd,24+4*math.sin(t*1.1+ph)); d.x('foot.'+sd,42)
    d.x('head',look); d.apply(V(p)+V((0,0,.05*math.sin(t*.8+ph))),(pitch,2*math.sin(t*.5+ph),yaw))
def submar(m,L=84):
    cr=lambda x,a,b,z0=0,k=40:[(x,a*math.cos(2*math.pi*i/k),z0+b*math.sin(2*math.pi*i/k)) for i in range(k)]; O=[loft('sub',[cr(x*L/84,a,b,z) for x,a,b,z in((-42,.1,.3,.6),(-37,1.0,1.1,.4),(-26,2.4,2.2,0),(-8,3.2,2.8,0),(14,3.2,2.8,0),(28,2.2,2.3,.2),(37,.9,1.7,.7),(42,.1,1.2,1.2))],m),box((0,0,2.7),(64*L/84,2.2,.5),m,bev=.1),loft('tw',[[(x*k,y*k,z) for x,y in((4.6,0),(3.4,1.0),(-2.4,1.25),(-5.2,.6),(-5.2,-.6),(-2.4,-1.25),(3.4,-1.0))] for z,k in((2.6,1.06),(4.4,.98),(5.6,.93),(5.9,.86))],m)]
    O+=[cyl((-1,0,5.6),(-1,0,9.5),.13,m),cyl((.4,0,5.6),(.4,0,8.6),.10,m)]+[tube('rl',[(x*L/84,sy*1.05,2.9),(x*L/84,sy*1.05,3.9)],.025,m) for x in range(-28,30,4) for sy in(1,-1)]+[tube('rl2',[(-28*L/84,sy*1.05,3.9),(0,sy*1.05,3.9),(28*L/84,sy*1.05,3.9)],.02,m) for sy in(1,-1)]; return group(O)
@sc('truc')
def truc(v):
    sm_=mat('subm',(.045,.052,.055),.5,.2,bump=[(1.5,.3),(12,.12)],var=((.09,.06,.035),1.0,.52,.78)); s_=submar(sm_)
    if v=='bow':
        lib.MURK.update(k=.0045,top=(.020,.028,.040),mid=(.016,.024,.036),low=(.006,.010,.016),z0=-.25,z1=.55,gain=1); T=group(append('ship.blend')); s,us=sea(); s_.location=(0,0,-1.9); lr=emat('lr',(1,.12,.05),60); lw=emat('lw',(1,.85,.6),60); b1=ball((0,0,0),(.22,.22,.22),lw,2); p1=light('POINT',(0,0,0),1500,(1,.85,.6),.2); b2=ball((0,0,0),(.2,.2,.2),lr,2); M=[man()[0] for _ in range(3)]
        for m,x,a in zip(M,(-.8,.7,1.9),(90,95,80)): m.location=(x,.1*(x>0),4.0-.0); m.rotation_euler=(0,0,math.radians(a))
        refog(); murk_world(1.0); light('AREA',(-60,-120,90),60000,(.6,.75,1),60,(0,0,3)); c=cam((0,0,0),(0,1,0),32)
        def up(u,t):
            us(t); x=lerp(190,128,u); T.location=(x+0,30,0); T.rotation_euler=(0,0,math.radians(196)); b1.location=(x-62,14,17); p1.location=b1.location; b2.location=(x-40,16,12); s_.location=(0,0,-1.9+.06*math.sin(t)); aim(c,lv((-13,-13,6.2),(-10.5,-10,5.6),sm(u)),lv((20,10,5.5),(22,10,6.5),sm(u)))
        return up
    lib.MURK.update(NIGHT,k=.055,top=(.020,.060,.072),mid=(.005,.024,.032),low=(.0008,.005,.008)); s_.rotation_euler=(math.radians(14),0,0); s_.location=(0,0,-2.2); seabed(-4.6,70,.22); hx=10.5
    hl=light('SPOT',(hx,0,.2),0,(1,.78,.48),.2,(hx,-.8,6)); hl.data.spot_size=1.0; ring=lambda: None
    H_=group([loft('hc',[[(hx+r*math.cos(2*math.pi*i/40),r*math.sin(2*math.pi*i/40),z) for i in range(40)] for r,z in((.55,2.8),(.62,2.8),(.62,3.35),(.55,3.35),(.52,3.3),(.52,2.7))],sm_,False)]); H_.parent=s_; lid=cyl((hx+.85,0,3.45),(hx+.80,0,3.52),.6,sm_,40); lid.parent=s_; lid.location=(0,0,0); gl=emat('hg',(1,.74,.40),9 if v!='dark' else 0); g=cyl((hx,0,2.92),(hx,0,2.95),.54,gl,40); g.parent=s_
    D=[Diver() for _ in range({'rise':4,'hatch':1}.get(v,0))]; TT=torch(D[0],160,.05) if v=='hatch' else None; refog(); murk_world(.6); w=surface(300,bright=1.0,col=(.4,.72,.95)); bpy.data.objects['surface'].location.z=16; light('AREA',(6,-16,14),1800,(.45,.75,1),7,(4,0,0)); light('AREA',(-14,-9,4),700,(.35,.7,1),4,(0,0,1)); motes(700,(8,-5,2),(8,5,4),a=.002,b=.009); bpy.context.view_layer.update(); hp=s_.matrix_world@V((hx,0,3.4)); ln=light('POINT',hp+V((0,0,.5)),320,(1,.74,.42),.3); bb=[ball((0,0,-90),(1,1,1),emat('bb',(.6,.8,.85),.35,.1),1) for _ in range(40)] if v=='rise' else []; rng=random.Random(3); BP=[(rng.uniform(-.5,.5),rng.uniform(-.5,.5),rng.uniform(0,1),rng.uniform(.012,.045)) for _ in bb]; c=cam((0,0,0),(0,1,0),26)
    def up(u,t):
        w.default_value=t*.3
        if v=='silt': aim(c,lv((-22,-26,3),(-14,-21,2.2),sm(u)),lv((2,0,.8),(6,0,1.4),sm(u))); ln.data.energy=320*(1 if (t%3.7)<3.4 else .3)
        elif v=='rise':
            for i,d in enumerate(D): z=1.05*(t+1.5)-2.1*i-.6; z=z if z>-1.6 else -60; d.reset(); [ (d.point('upperarm01.'+sd,(sx*.18,-.10,.98)),d.point('lowerarm01.'+sd,(-sx*.05,-.05,.99)),d.x('upperleg01.'+sd,5+8*math.sin(t*4+i+sx)),d.x('lowerleg01.'+sd,14),d.x('foot.'+sd,45)) for sd,sx in(('L',1),('R',-1))]; d.x('head',-20); d.apply(hp+V((.15*math.sin(i*2+t*.5)*max(0,z),.1*i*max(0,z)*.3,z)),(3,0,50*i))
            for b,(x,y,ph,r) in zip(bb,BP): q=(t*.33+ph)%1; b.location=hp+V((x*(1+2*q),y*(1+2*q),q*8)); b.scale=(r*(1+q),)*3
            aim(c,hp+lv((-5.4,-7.0,1.2),(-4.6,-6.0,2.2),sm(u)),hp+lv((0,0,1.6),(0,0,3.0),sm(u)))
        elif v=='hatch':
            d=D[0]; ln.data.energy=30; gl.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.0; d.swim(t,.25,'reach',-50,.35); d.apply(hp+V((lerp(-2.6,-1.35,sm(u)),-.15,1.15+.05*math.sin(t))),(62,0,95)); TT((.10,0,-.12)); aim(c,hp+lv((3.4,-3.6,2.2),(2.3,-2.9,1.7),sm(u)),hp+lv((-.8,0,.6),(-.35,0,.35),sm(u)))
        else: aim(c,hp+lv((0,-.10,-1.9),(.05,0,-1.0),sm(u)),hp+V((.25*math.sin(t*.2),.6,9)))
    if v=='up':
        for i in range(8): cyl((hx-.42,-.22,1.0+.28*i),(hx-.42,.22,1.0+.28*i),.02,sm_).parent=s_
        g.hide_render=True; ln.data.energy=0; loft('tnk',[[(hx+r*math.cos(2*math.pi*i/40),r*math.sin(2*math.pi*i/40),z) for i in range(40)] for r,z in((.54,.5),(.54,3.3))],sm_,False).parent=s_; [setattr(o,'hide_render',True) for o in s_.children if o.name.startswith(('sub','box'))]
    return up
@sc('screen')
def screen(v):
    lib.MURK.update(k=.0001); bk=mat('bk',(.035,.037,.036),.45,.3,bump=[(40,.08)]); br=mat('br',(.5,.36,.16),.35,1); X=1.0
    box((0,.25,0),(1.5,.5,1.1),bk,bev=.03); [box((x,-.01,z),(.06,.03,.06),br,bev=.01) for x in(-.62,.62) for z in(-.42,.42)]; bz=loft('bz',[[(r*math.cos(2*math.pi*i/96)*1.0,y,r*math.sin(2*math.pi*i/96)) for i in range(96)] for r,y in((.40,-.005),(.40,-.05),(.37,-.06),(.355,-.02))],bk,False)
    for i,x in enumerate((-.60,-.60,-.60,.60,.60,.60)): cyl((x,-.01,(-.22,0,.22)[i%3]),(x,-.07,(-.22,0,.22)[i%3]),.045,mat('kn',(.02,.02,.02),.35),24)
    m=bpy.data.materials.new('crt'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); g=nt.nodes.new('ShaderNodeNewGeometry'); n=N(nt,'ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=95; n.inputs['Detail'].default_value=2; nt.links.new(g.outputs['Position'],n.inputs[0]); n2=N(nt,'ShaderNodeTexNoise'); n2.noise_dimensions='4D'; n2.inputs['Scale'].default_value=3.2; n2.inputs['Detail'].default_value=5; nt.links.new(g.outputs['Position'],n2.inputs[0]); s=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'],s.inputs[0]); sl=math_(nt,'ADD',math_(nt,'MULTIPLY',math_(nt,'SINE',math_(nt,'MULTIPLY',s.outputs[2],1500)),.10),.9); a=math_(nt,'ADD',math_(nt,'MULTIPLY',math_(nt,'POWER',n.outputs[0],3),.9),math_(nt,'MULTIPLY',math_(nt,'POWER',n2.outputs[0],2.2),1.1)); rr=math_(nt,'ADD',math_(nt,'POWER',s.outputs[0],2),math_(nt,'POWER',s.outputs[2],2)); vg=math_(nt,'MAXIMUM',math_(nt,'SUBTRACT',1,math_(nt,'MULTIPLY',rr,6.0)),0.05); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(.42,.66,.72,1); nt.links.new(math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',a,sl),vg),1.7),em.inputs[1]); nt.links.new(em.outputs[0],o.inputs[0]); m['fogdone']=1
    mesh('scr',[(.36*math.cos(2*math.pi*i/96),-.015,.36*math.sin(2*math.pi*i/96)) for i in range(96)],[tuple(range(96))],m,False); LT=[]; lt=[]
    for i,ch in enumerate('AFFRAY'): q=emat('l%d'%i,(.62,.85,.88),0); o_=txt(ch,(-.225+.09*i,-.020,0),.125,q,'LiberationSans-Bold.ttf',rot=(math.pi/2,0,0),align='CENTER'); LT.append(q); lt.append(o_)
    world(col=(.01,.012,.016),strength=.4); light('AREA',(0,-.5,.0),1.2,(.45,.7,.8),.5,(0,0,0)); light('AREA',(-1.2,-1.0,1.0),6,(1,.75,.5),.3,(0,0,0)); m1,_=man(); m1.location=(.95,-1.05,-1.45); m1.rotation_euler=(0,0,math.radians(150)); c=cam((0,-2,0),(0,0,0),40,1.8,3)
    def up(u,t):
        n.inputs['W'].default_value=t*9.7; n2.inputs['W'].default_value=t*.45
        for i,q in enumerate(LT): j=5-i; k=sm((t-1.0-.75*j)/.5) if v=='rev' else 1; q.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=(1.1+.25*math.sin(t*19+i))*k; lt[i].hide_render=k<=.01
        a=lv((.55,-1.95,.16),(.10,-1.30,.04),sm(u)) if v=='rev' else lv((-.28,-1.05,.03),(.16,-.92,.02),sm(u)); aim(c,a,(0,0,0),roll=math.radians(2.5*math.sin(t*.4))); c.data.dof.focus_distance=a.length
    return up
# ---------------------------------------------------------------- the opening under the bow
@sc('bowx')
def bowx(v):
    lib.MURK.update(k=.085,top=(.013,.052,.055),mid=(.006,.030,.034),low=(.001,.007,.010)); hm=mat('plate',(.115,.026,.016),.6,bump=[(1.4,.4),(9,.25),(60,.15)],var=((.040,.040,.026),1.2,.44,.66)); st=mat('tn',(.075,.080,.078),.5,.5,bump=[(4,.2),(40,.1)],var=((.11,.06,.03),2.0,.5,.75)); br=mat('brz',(.55,.36,.14),.32,1,bump=[(8,.1)]); R0=1.05; fz=lambda x,y:.028*y*y+.004*x*x*.2; A=96; vs=[];fs=[]; rs=[R0*1.0]+[R0+.12*(1.32**k) for k in range(17)]
    for r in rs:
        for i in range(A): a=2*math.pi*i/A; x,y=r*math.cos(a),r*math.sin(a); vs.append((x,y,fz(x,y)))
    for j in range(len(rs)-1):
        for i in range(A): fs.append((j*A+i,j*A+(i+1)%A,(j+1)*A+(i+1)%A,(j+1)*A+i))
    mesh('hullb',vs,fs,hm); Htop=3.2; loft('tun',[[(r*math.cos(2*math.pi*i/A),r*math.sin(2*math.pi*i/A),z) for i in range(A)] for r,z in((R0+.07,-.03),(R0+.02,-.06),(R0-.02,.0),(R0-.02,1.6),(R0-.02,Htop))],st,False); mesh('cap',[(R0*math.cos(2*math.pi*i/A),R0*math.sin(2*math.pi*i/A),Htop) for i in range(A)],[tuple(range(A))],st,False)
    for i in range(36): a=2*math.pi*i/36; ball(((R0+.16)*math.cos(a),(R0+.16)*math.sin(a),fz(0,(R0+.16)*math.sin(a))-.006),(.022,.022,.014),st,1)
    for x in(-5.2,-2.6,2.6,5.2): tube('sm',[(x,y,fz(x,y)-.004) for y in(-7,-4,-2,0,2,4,7)],.012,hm)
    P=link(bpy.data.objects.new('P',None)); P.location=(0,0,2.15); hb=ball((0,0,0),(.20,.20,.26),br); hb.parent=P; cyl((0,0,2.2),(0,0,Htop),.11,st); [cyl((0,0,2.7),(R0*math.cos(a),R0*math.sin(a),2.7),.045,st) for a in(.4,2.5,4.6)]
    for k in range(4):
        b=mesh('bl',[(.14*math.cos(w)+r*0,0,0) for w in()] or [(r,wd*(q-.5)*(1.0 if r<.9 else .6),tw*(q-.5)) for r,wd,tw in((.15,.22,.20),(.35,.42,.26),(.6,.58,.24),(.82,.54,.18),(.96,.30,.09)) for q in(0,.33,.66,1)],[(j*4+i,j*4+i+1,(j+1)*4+i+1,(j+1)*4+i) for j in range(4) for i in range(3)],br); b.modifiers.new('s','SOLIDIFY').thickness=.03; b.modifiers.new('ss','SUBSURF').levels=2; b.modifiers['ss'].render_levels=2; b.parent=P; b.rotation_euler=(0,0,math.pi/2*k)
    D=[Diver() for _ in range({'empty':0,'in':1,'blade':1}.get(v,2))]; TT=[torch(d,55,.03) for d in D]; refog(); murk_world(.5); light('AREA',(-6,-9,-1.5),900,(.55,1,.95),3,(0,0,0)); light('AREA',(4,5,-5),260,(.4,.85,1),3,(0,0,0)); tl=light('POINT',(.3,.2,2.95),0,(.65,.9,1),.06); motes(600,(0,-1,-2),(4,3,2),a=.0015,b=.006); c=cam((0,0,-5),(0,0,0),26)
    def up(u,t):
        P.rotation_euler=(0,0,0)
        if v=='keel':
            for i,d in enumerate(D): x=lerp(-6.6,-2.6,u)-1.5*i; d.swim(t+i,.7,'reach',-50,.5); d.apply((x,-.45+.9*i,-1.15),(80,0,90)); TT[i]((.10,0,.06))
            a=lv((-1.6,-2.8,-2.6),(1.2,-2.4,-2.3),sm(u)); aim(c,a,lv((-6,0,-.7),(-2.5,0,-.5),sm(u)))
        elif v=='hole':
            for i,d in enumerate(D): hover(d,(-1.55 if i==0 else 1.75,-.35+.5*i,-2.35-.25*i),t,i*2,yaw=90 if i==0 else -80,look=-34,arms='ready'); TT[i]((0,0,.12))
            tl.data.energy=16; a=lv((-3.0,-5.8,-4.6),(-1.4,-4.9,-4.4),sm(u)); aim(c,a,lv((0,0,-1.6),(0,0,-1.0),sm(u)))
        elif v=='in':
            d=D[0]; z=lerp(-2.6,1.05,sm(u*1.02)); d.reset()
            for sd,sx in(('L',1),('R',-1)): d.point('upperarm01.'+sd,(sx*.22,-.25,.94)); d.point('lowerarm01.'+sd,(-sx*.05,-.25,.96)); d.x('upperleg01.'+sd,6+9*math.sin(t*2.6+sx)); d.x('lowerleg01.'+sd,16+8*math.sin(t*2.6+sx-1)); d.x('foot.'+sd,46)
            d.x('head',-26); d.apply((.05*math.sin(t),.05,z),(2,0,20)); TT[0]((0,0,.10)); aim(c,lv((1.6,-3.0,-5.2),(.5,-1.3,-5.0),sm(u)),(0,0,lerp(-1.4,.6,sm(u))))
        elif v=='blade':
            d=D[0]; tl.data.energy=95; P.rotation_euler=(0,0,.55*max(0,t-2.5)**1.3); hover(d,(.10,-.10,.35),t,0,yaw=25,look=-46); TT[0]((0,-50,0)); aim(c,lv((.62,-.55,-.75),(.35,-.72,-.35),sm(u)),lv((-.05,.10,1.7),(0,.05,1.95),sm(u)))
        else: tl.data.energy=lerp(30,4,u); aim(c,lv((.25,-.5,-2.0),(.9,-2.2,-6.4),sm(u)),(0,0,.4))
    return up
# ---------------------------------------------------------------- Berlin
@sc('tunnel')
def tunnel(v):
    lib.MURK.update(k=.035,top=(.030,.026,.020),mid=(.022,.019,.015),low=(.012,.010,.008)); st=mat('tun',(.20,.205,.20),.42,.6,bump=[(6,.15),(60,.08)],var=((.13,.085,.05),2.0,.55,.8)); sb=mat('bag',(.17,.135,.085),.95,bump=[(60,.5),(300,.2)]); wd=mat('wd',(.10,.065,.035),.7,bump=[(20,.3)]); cb=mat('cb',(.012,.012,.013),.45); br=mat('br',(.5,.36,.16),.4,1); R_=1.02; S=[]; n=48
    for i in range(700): x=-3+i*.045; r=R_+.028*math.cos(i*math.pi/2); S.append([(x,r*math.cos(2*math.pi*k/n),1.0+r*math.sin(2*math.pi*k/n)) for k in range(n)])
    loft('tube',S,st,False); L_=28.0; box((12,0,.10),(32,1.15,.06),wd); rng=random.Random(5)
    for sy in(1,-1):
        for lay in range(2):
            for i in range(62): bg=ball((-2.6+i*.5+.25*lay,sy*(.74+.02*lay),.22+.20*lay),(.27,.17,.105),sb,2); bg.rotation_euler=(rng.uniform(-.1,.1),rng.uniform(-.06,.06),rng.uniform(-.08,.08))
    for k,(y,z) in enumerate(((.88,1.25),(.90,1.13),(.88,1.01),(-.88,1.3),(-.80,1.55))): tube('cbl',[(x,y,z+.02*math.sin(x*1.3+k)) for x in range(-3,30,3)],.028 if k<3 else .05,cb,6)
    lm=emat('tl',(1,.80,.50),40); PL=[]
    for i in range(7): x=1.5+i*4.2; cyl((x,.12,2.0),(x,.12,1.93),.05,cb); ball((x,.12,1.87),(.045,.045,.06),lm,2); PL.append(light('POINT',(x,.12,1.78),46,(1,.78,.48),.05))
    wl=mat('wall',(.16,.15,.13),.9,bump=[(10,.4)]); W_=[]; 
    if v in('cable','shadow','break'):
        # three big cables with clips, and the wall at the end
        for k in range(3): tube('big',[(17.5,-.45+.42*k,.62),(17.6,-.45+.42*k,1.0),(17.7,-.45+.42*k,1.9)],.085,cb,12); [ (tube('w',[(17.52,-.45+.42*k+.02*j,1.05+.05*j),(16.9,-.45+.42*k+.05*j,1.0+.03*j),(16.5,-.7+.1*j,.55)],.006,mat('w%d'%j,((.5,.06,.04),(.55,.45,.08),(.08,.25,.45),(.5,.5,.48))[j%4],.5),10)) for j in range(6)]
        box((16.4,-.62,.52),(.9,.35,.62),mat('amp',(.055,.06,.058),.4,.4),bev=.02); rl=emat('rl',(1,.05,.02),25); ball((16.1,-.43,.75),(.018,)*3,rl,2); ball((16.3,-.43,.75),(.018,)*3,rl,2)
    if v=='break':
        for zz in range(9):
            for yy in range(8): b=box((18.6,-.92+.262*yy+.13*(zz%2),.12+.235*zz),(.16,.25,.22),wl,0,.012); W_.append((b,rng.uniform(.5,1.3),yy,zz))
        bk=light('SPOT',(21.5,.1,1.35),2500,(.95,.97,1),.05,(16,-.05,1.0)); bk.data.spot_size=.7
    M=None
    if v=='shadow': M,_=man(); M.location=(19.4,.0,.13); M.rotation_euler=(0,0,math.radians(-90)); light('AREA',(22.5,0,1.4),260,(1,.82,.55),.9,(17,0,1.1))
    refog(); murk_world(.35); c=cam((0,0,1),(1,0,1),24)
    def up(u,t):
        for i,p in enumerate(PL): p.data.energy=46*(1+.06*math.sin(t*21+i*2)*math.sin(t*2.1+i))
        if v=='glide': aim(c,lv((-1.6,.10,1.25),(6.4,-.05,1.15),u*.5+.5*sm(u)),lv((6,-.05,1.0),(16,0,1.05),sm(u)))
        elif v=='cable': aim(c,lv((14.6,.45,1.45),(15.6,.12,1.22),sm(u)),lv((17.5,-.2,1.0),(17.5,-.30,1.05),sm(u)))
        elif v=='shadow': aim(c,lv((11.5,.15,1.2),(14.4,.0,1.2),sm(u)),(18.5,0,1.12))
        else:
            for b,h,yy,zz in W_:
                d=abs(yy-3.7)+abs(zz-4.6)*.9; t0=1.6+.42*d; k=max(0,t-t0) if d<3.4 else 0; x0=18.6; b.location=(x0-1.5*k*h if k<1.2 else x0-1.8*h,b.location.y,max(.16,.12+.235*zz-4.6*k*k)); b.rotation_euler=(k*2*h,k*3*h,k*h) if k<.9 else b.rotation_euler
            aim(c,lv((13.6,.25,1.15),(14.4,.0,1.2),sm(u)),(18.6,0,1.1))
    return up
@sc('bug')
def bug(v):
    lib.MURK.update(k=.0001); wl=mat('wp',(.16,.13,.095),.85,bump=[(35,.12)],var=((.12,.095,.07),3,.4,.7)); br=mat('bbr',(.62,.44,.19),.28,1,bump=[(80,.05)]); bk=mat('bbk',(.015,.015,.016),.4,.3); sh=emat('sh',(1,.70,.40),1.1,.8); wo=mat('bwo',(.055,.026,.012),.3,bump=[(25,.1)],coat=.4)
    mesh('w',[(-3,0,-1),(3,0,-1),(3,0,3),(-3,0,3)],[(0,1,2,3)],wl,False); box((0,-.35,-.03),(3,.7,.05),wo); box((0,-.012,.02),(6,.03,.12),wo)
    loft('bs',[[(-.05+r*math.cos(2*math.pi*i/48),-.22+r*math.sin(2*math.pi*i/48),z) for i in range(48)] for r,z in((.085,0),(.085,.012),(.03,.03),(.014,.05),(.014,.22),(.022,.24),(.012,.26),(.012,.34))],br); loft('sd',[[(-.05+r*math.cos(2*math.pi*i/64),-.22+r*math.sin(2*math.pi*i/64),z) for i in range(64)] for r,z in((.17,.30),(.10,.50))],sh,False); light('POINT',(-.05,-.22,.38),6.5,(1,.72,.42),.03)
    mx,mz=.115,.165; cyl((mx,-.004,mz),(mx,-.026,mz),.017,bk,40); cyl((mx,-.026,mz),(mx,-.028,mz),.0135,br,40); [ball((mx+.0045*i*math.cos(a),-.0285,mz+.0045*i*math.sin(a)),(.0012,.0008,.0012),bk,1) for i in(1,2) for a in [2*math.pi*k/(6*i) for k in range(6*i)]]; tube('wr',[(mx,-.006,mz-.015),(mx+.01,-.005,mz-.06),(mx+.05,-.005,.092),(.5,-.006,.088),(1.4,-.006,.088)],.0022,bk,16)
    world(col=(.02,.02,.025),strength=.3); light('AREA',(.6,-.9,.7),2.5,(.55,.72,1),.3,(.1,0,.15)); c=cam((0,-1,.3),(0,0,.2),60,.6,3.5)
    def up(u,t): a=lv((-.50,-.62,.30),(.19,-.21,.20),sm(u)); T_=lv((-.02,-.15,.27),(mx+.005,-.02,mz),sm(u*1.15)); aim(c,a,T_); c.data.dof.focus_distance=(a-lv((-.05,-.22,.3),(mx,-.02,mz),sm(u*1.3))).length
    return up
# ---------------------------------------------------------------- shapes in the green water
def blade(d):
    m=mat('kn',(.75,.77,.80),.12,1); h=mat('kh',(.02,.02,.02),.5); G=link(bpy.data.objects.new('kn',None)); a=mesh('kb',[(0,-.012,0),(0,.012,0),(.17,.010,0),(.215,0,0),(.17,-.010,0),(.02,0,.003),(.18,0,.002)],[(0,5,1),(1,5,6,2),(2,6,3),(3,6,4),(4,6,5,0)],m,False); b=cyl((-.11,0,0),(0,0,0),.012,h); [setattr(o,'parent',G) for o in(a,b)]
    def f(rz=0):
        p=d.world('wrist.R',True); q=d.world('finger3-1.R',True); x=(q-p).normalized(); G.location=q+V((0,0,-.030)); G.rotation_mode='QUATERNION'; G.rotation_quaternion=(x+V((0,0,.25))).to_track_quat('X','Z')
    return f
@sc('guard')
def guard(v):
    lib.MURK.update(k={'six':.075,'far':.15}.get(v,.13),top=(.050,.150,.120),mid=(.012,.055,.045),low=(.002,.012,.011),z0=-.35,z1=.75,gain=1); append('ship.blend',skip=('l','c')); n={'six':6,'pass':4,'two':2,'far':1,'behind':2,'young':1,'glint':1,'hand':3}[v]; D=[Diver() for _ in range(n)]; C=Diver() if v in('pass','hand') else None; kb=blade(D[0]) if v in('glint','six','young') else None; refog(); murk_world(.55); w=surface(500,bright=1.9,col=(.50,.90,.72)); Q=V((2,-9,-9.5)); light('AREA',Q+V((1,-3,6)),900,(.6,1,.85),3,Q); light('AREA',Q+V((-6,-3,1)),260,(.4,.9,.75),2,Q); K=light('AREA',Q+V((4,-4,1)),130,(.8,1,.9),1,Q); sh=shafts(12,((-12,18),(-24,-12.5)),-.05,20,col=(.45,.9,.65),power=.16,w=(.4,1.6)); motes(800,Q,(5,4,3),a=.002,b=.007); c=cam((0,0,0),(0,1,0),30)
    def up(u,t):
        w.default_value=t*.35; a=None
        if v=='six':
            for i,d in enumerate(D): hover(d,Q+V((-6.5+2.5*i,1.6*math.sin(i*2.1),-.5*(i%3))),t,i*1.7,yaw=[10,-25,15,-10,25,-20][i],arms='ready' if i%2 else 'down')
            kb(-1.4); a=Q+lv((-8,-8.5,-1.2),(-3.5,-7.8,-.8),sm(u)); aim(c,a,Q+lv((-1.5,0,.1),(1.2,0,.2),sm(u)))
        elif v in('pass','hand'):
            x=lerp(-3.6,3.2,u); C.swim(t,.8,'trail',-30,.5); C.apply(Q+V((x,-1.6,-2.4)),(86,0,90))
            for i,d in enumerate(D):
                p=Q+V((-3+2.4*i,.6*(i%2),.5)); y=math.degrees(math.atan2(x-(p.x-Q.x),2.2)); hover(d,p,t,i*1.7,yaw=y*.8,look=26,arms='down')
            a=Q+lv((3.6,-7.4,-3.6),(4.6,-6.2,-3.2),sm(u)); aim(c,a,Q+V((lerp(-1.4,1.0,u),0,-1.0)))
        elif v=='two':
            for i,d in enumerate(D): d.swim(t+i*.8,.6,'trail',-34,.5); d.apply(Q+V((lerp(-2.8,2.0,u)-1.7*i,.4+.8*i,.6-.7*i)),(82,0,90))
            a=Q+lv((3.8,-6.0,-2.2),(3.2,-5.0,-1.6),sm(u)); aim(c,a,Q+V((0,1,.8)))
        elif v=='far': hover(D[0],Q+V((-1.5,2.2,.2)),t,0,yaw=12); a=Q+lv((3.2,-9.0,-1.4),(2.2,-7.6,-1.0),sm(u)); aim(c,a,Q+V((-1.0,2,.3)))
        elif v=='young': d=D[0]; d.swim(t,.5,'trail',20,.5); z=-.85*t; d.apply(Q+V((0,-3,3.4+z)),(8,0,lerp(-25,20,u))); kb(-1.4+.5*math.sin(t)); a=Q+lv((1.6,-7.4,-.8),(1.3,-6.4,-1.6),sm(u)); aim(c,a,Q+V((0,-3,3.3+z*.96)))
        elif v=='behind':
            B,F=D[1],D[0]; B.swim(t,.12,'reach',-52,.3); B.apply(Q+V((2.4,2.0,.35)),(58,0,96)); F.swim(t,.4,'ready' if 0 else 'fold',-40,.45); f=Q+V((lerp(-4.2,-1.2,sm(u)),.6,-.55)); F.apply(f,(72,0,78)); a=f+lv((-2.6,-1.5,.95),(-2.1,-1.25,.75),sm(u)); aim(c,a,Q+V((1.6,1.6,.30)))
        else:
            d=D[0]; hover(d,Q+V((0,-3,0)),t,0,yaw=18,arms='ready'); d.fingers(62,'R'); d.apply(Q+V((0,-3,.05*math.sin(t*.8))),(6,2*math.sin(t*.5),18)); r=sm((t-1.2)/1.2); kb(-1.5+1.0*r); h=d.world('wrist.R',True); K.location=h+V((1.0,-1.2,1.0+1.4*math.sin(t*1.3))); K.data.energy=60; a=h+lv((-.42,-.85,.20),(-.26,-.62,.12),sm(u)); aim(c,a,h+V((.03,0,.0)))
        sh(t,a)
    return up
# ---------------------------------------------------------------- rooms of 1957
def bodyform(m):
    n,k=90,34; rng=random.Random(6); vs=[]
    def H(x,y):
        z=0
        def g(cx,cy,rx,ry,h): return h*max(0,1-((x-cx)/rx)**2-((y-cy)/ry)**2)**.5
        z=max(g(.35,0,.42,.26,.26),g(-.15,0,.40,.22,.20),g(-.62,.10,.42,.10,.15),g(-.62,-.10,.42,.10,.15),g(-.98,.10,.10,.07,.20),g(-.98,-.10,.10,.07,.20),g(.25,.27,.40,.07,.13),g(.25,-.27,.40,.07,.13)); return z
    for j in range(k+1):
        for i in range(n+1): x=-1.12+2.2*i/n; y=-.52+1.04*j/k; b=sum(H(x+dx,y+dy) for dx in(-.05,0,.05) for dy in(-.05,0,.05))/9; e=max(0,abs(y)-.34); vs.append((x,y*(1 if abs(y)<.36 else .36/abs(y)+.0),(b+.014+.010*math.sin(x*23+y*9)*min(1,b*9)+.006*math.sin(x*51-y*17))-(e*2.6 if e>0 else 0)))
    return mesh('sheet',vs,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(k) for i in range(n)],m)
@sc('mort')
def mort(v):
    lib.MURK.update(k=.0001); X,Y,H_=4.6,4.4,2.9; tl=mat('tile',(.34,.36,.35),.22,bump=[(3,.04)]); nt=tl.node_tree; b=nt.nodes['Principled BSDF']; bk=N(nt,'ShaderNodeTexBrick'); bk.inputs['Scale'].default_value=3.4; bk.offset=0; bk.inputs['Color1'].default_value=(.36,.38,.37,1); bk.inputs['Color2'].default_value=(.33,.35,.34,1); bk.inputs['Mortar'].default_value=(.10,.10,.095,1); bk.inputs['Mortar Size'].default_value=.012; bk.inputs['Brick Width'].default_value=.5; bk.inputs['Row Height'].default_value=.5; g=nt.nodes.new('ShaderNodeNewGeometry'); s=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'],s.inputs[0]); cb=nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(math_(nt,'ADD',s.outputs[0],s.outputs[1]),cb.inputs[0]); nt.links.new(s.outputs[2],cb.inputs[1]); nt.links.new(cb.outputs[0],bk.inputs[0]); nt.links.new(bk.outputs[0],b.inputs['Base Color'])
    pl=mat('plas',(.20,.21,.20),.9,bump=[(20,.06)]); fl=mat('mf',(.085,.085,.082),.22,bump=[(4,.15)]); st=mat('mst',(.55,.57,.58),.3,1,bump=[(30,.05)]); sh=mat('sheet',(.62,.63,.62),.9,bump=[(60,.12)]); dk=mat('mdk',(.03,.032,.035),.5)
    mesh('f',[(0,0,0),(X,0,0),(X,Y,0),(0,Y,0)],[(0,1,2,3)],fl,False)
    for q in([(0,Y,0),(X,Y,0),(X,Y,H_),(0,Y,H_)],[(0,0,0),(0,Y,0),(0,Y,H_),(0,0,H_)],[(X,0,0),(X,Y,0),(X,Y,H_),(X,0,H_)]): mesh('w',q,[(0,1,2,3)],tl,False)
    mesh('c',[(0,0,H_),(X,0,H_),(X,Y,H_),(0,Y,H_)],[(0,3,2,1)],pl,False); cx,cy=2.3,2.5; box((cx,cy,.88),(2.35,.78,.05),st,bev=.02); [cyl((cx+dx,cy+dy,0),(cx+dx,cy+dy,.86),.03,st) for dx in(-.95,.95) for dy in(-.28,.28)]; bf=bodyform(sh); bf.location=(cx,cy,.91)
    box((.35,3.9,.95),(.5,.7,.05),st,bev=.01); [cyl((x,y,0),(x,y,.95),.02,st) for x in(.14,.56) for y in(3.6,4.2)]; box((3.9,4.2,.88),(.9,.38,.22),mat('snk',(.5,.5,.48),.25),bev=.05); tube('tap',[(3.9,4.38,1.0),(3.9,4.34,1.35),(3.9,4.2,1.33),(3.9,4.18,1.24)],.014,st)
    L=link(bpy.data.objects.new('L',None)); L.location=(cx,cy,H_); o=[cyl((0,0,0),(0,0,-.85),.008,dk),loft('lsh',[[(r*math.cos(2*math.pi*i/48),r*math.sin(2*math.pi*i/48),z) for i in range(48)] for z,r in((-.83,.04),(-.88,.10),(-1.0,.27),(-1.01,.275),(-1.0,.26))],dk,False),ball((0,0,-.95),(.05,.05,.06),emat('mb',(1,.88,.66),40),2)]; kl=light('SPOT',(0,0,-.97),420,(1,.88,.68),.05,None); kl.data.spot_size=2.0; kl.data.spot_blend=.6; kl.rotation_euler=(0,0,0); o.append(kl); [setattr(q,'parent',L) for q in o]
    M,_=man(); M.location=(2.15,1.55,0); M.rotation_euler=(math.radians(7),0,math.radians(184)); [setattr(q,'hide_render',True) for q in M.children if q.name.startswith(('cap','peak'))]; hr=ball((0,-.035,1.70),(.088,.105,.085),mat('hair',(.02,.017,.014),.7),3); hr.parent=M
    if v in('sheet',): M.hide_render=True; [setattr(q,'hide_render',True) for q in M.children_recursive]
    world(col=(.02,.024,.03),strength=.35); light('AREA',(.4,.4,2.6),9,(.5,.68,1),.8,(cx,cy,.9)); c=cam((1,.3,1.6),(cx,cy,1),28,2.4,3.2)
    def up(u,t):
        s_=.05*math.sin(t*1.4)*math.exp(-t*.12) if v!='move' else lerp(0,.42,sm((t-1.5)/3)); L.rotation_euler=(0,s_,0)
        if v=='wide': aim(c,lv((.55,.18,1.75),(.95,.45,1.62),sm(u)),lv((2.35,2.5,1.0),(2.3,2.5,1.0),sm(u))); f=V((2.2,1.7,1.2))
        elif v=='sheet': aim(c,lv((1.35,1.15,1.62),(2.75,1.35,1.50),sm(u)),lv((2.1,2.5,.95),(2.95,2.5,.95),sm(u))); f=V((2.8,2.5,1))
        else: aim(c,lv((3.9,.35,1.55),(3.6,.70,1.45),sm(u)),lv((2.2,2.4,1.0),(2.2,2.4,1.05),sm(u))); f=V((2.3,2.3,1.1))
        c.data.dof.focus_distance=(f-c.location).length
    return up
def lady(k=1):
    e,_=man(); b=mat('wc',(.03,.025,.028),.9,bump=[(60,.3)]); [setattr(q,'hide_render',True) for q in e.children if q.name.startswith(('cap','peak'))]; o=[loft('skirt',[[(a*math.cos(2*math.pi*i/36),b_*math.sin(2*math.pi*i/36),z) for i in range(36)] for z,a,b_ in((.36,.31,.27),(.62,.29,.24),(.9,.26,.21),(1.02,.20,.17))],b),ball((0,-.02,1.70),(.115,.125,.10),b,3),loft('hat',[[(r*math.cos(2*math.pi*i/36),-.03+r*math.sin(2*math.pi*i/36),z) for i in range(36)] for z,r in((1.71,.17),(1.725,.18),(1.74,.12),(1.80,.105),(1.825,.02))],b)]+[cyl((sx*.075,0,.02),(sx*.075,0,.4),.042,b) for sx in(-1,1)]
    for q in o: q.parent=e
    e.scale=(.93*k,)*3; return e
@sc('corr')
def corr(v):
    lib.MURK.update(k=.012,top=(.03,.032,.034),mid=(.022,.024,.026),low=(.01,.011,.012)); wl=mat('cwl',(.23,.24,.22),.6,bump=[(10,.04)]); lo=mat('clo',(.055,.075,.068),.35,bump=[(10,.04)]); fl=mat('cfl',(.055,.05,.045),.10,bump=[(2,.05)]); dk=mat('cdk',(.05,.045,.04),.45); L_=22; W2=1.25; Hh=2.9
    mesh('f',[(-W2,0,0),(W2,0,0),(W2,L_,0),(-W2,L_,0)],[(0,1,2,3)],fl,False); mesh('c',[(-W2,0,Hh),(W2,0,Hh),(W2,L_,Hh),(-W2,L_,Hh)],[(0,3,2,1)],wl,False)
    for sx in(-1,1):
        mesh('w',[(sx*W2,0,1.25),(sx*W2,L_,1.25),(sx*W2,L_,Hh),(sx*W2,0,Hh)],[(0,1,2,3)],wl,False); mesh('w2',[(sx*(W2-.004),0,0),(sx*(W2-.004),L_,0),(sx*(W2-.004),L_,1.25),(sx*(W2-.004),0,1.25)],[(0,1,2,3)],lo,False); box((sx*W2,L_/2,1.27),(.05,L_,.05),dk)
        for y in(3,7.5,12,16.5): box((sx*(W2+.02),y,1.05),(.10,1.0,2.1),dk,bev=.01); box((sx*(W2+.03),y,1.05),(.13,1.16,2.26),wl,bev=.01)
    lm=emat('cl',(1,.92,.75),14)
    for y in(4,9,14): cyl((0,y,Hh),(0,y,Hh-.35),.01,dk); ball((0,y,Hh-.45),(.13,.13,.12),lm,3); light('POINT',(0,y,Hh-.62),26 if v!='far' else 12,(1,.88,.68),.12)
    # lit doorway at the end
    mesh('e1',[(-W2,L_,0),(-.62,L_,0),(-.62,L_,Hh),(-W2,L_,Hh)],[(0,1,2,3)],wl,False); mesh('e2',[(.62,L_,0),(W2,L_,0),(W2,L_,Hh),(.62,L_,Hh)],[(0,1,2,3)],wl,False); mesh('e3',[(-.62,L_,2.25),(.62,L_,2.25),(.62,L_,Hh),(-.62,L_,Hh)],[(0,1,2,3)],wl,False); mesh('gl',[(-2,L_+1.5,0),(2,L_+1.5,0),(2,L_+1.5,3),(-2,L_+1.5,3)],[(0,1,2,3)],emat('gl',(.85,.93,1),3.2),False); light('AREA',(0,L_+1.2,1.4),420,(.82,.91,1),1.2,(0,L_-8,.8))
    P=[]
    if v in('lady',): P=[(lady(),0)]
    elif v=='lady2': P=[(lady(.97),.34),(lady(1.03),-.36)]
    elif v=='cap': m,_=walker(); P=[(m,0)]
    elif v=='three': m,_=walker(); P=[(lady(),.62),(m,-.0),(lady(.97),-.62)]
    elif v=='far': m,_=walker(); P=[(m,0)]
    refog(); murk_world(.3); c=cam((0,0,1.4),(0,10,1.2),40)
    def up(u,t):
        for i,(e,x) in enumerate(P): y=(L_-1.4-(.9*t if v!='far' else 0)) if v!='three' else L_-3.5; e.location=(x,y-.3*i*(v!='three'),.015*abs(math.sin(t*5)) if v not in('far','three') else 0); e.rotation_euler=(0,.02*math.sin(t*5) if v not in('far','three') else 0,0)
        aim(c,lv((.55,3.2,1.25),(.25,6.0,1.3),sm(u)) if v!='far' else lv((-.4,1.0,1.2),(-.2,4.2,1.25),sm(u)),(0,L_-2,1.12))
    return up
# ---------------------------------------------------------------- the old man's story
@sc('table')
def table(v):
    lib.MURK.update(k=.0001); wo=mat('tw',(.060,.028,.013),.32,bump=[(25,.12)],var=((.035,.016,.008),7,.4,.65),coat=.4); st=mat('dst',(.72,.74,.77),.14,1); go=mat('dgo',(.85,.60,.22),.25,1,bump=[(120,.05)]); iv=mat('iv',(.55,.50,.40),.3,coat=.4); en=mat('en',(.45,.012,.010),.16,coat=.8); sv=mat('dsv',(.70,.70,.70),.25,1); cl=mat('clth',(.10,.018,.016),.95,bump=[(150,.4)])
    mesh('tb',[(-1.2,-.7,0),(1.2,-.7,0),(1.2,.75,0),(-1.2,.75,0)],[(0,1,2,3)],wo,False); D=link(bpy.data.objects.new('D',None)); O=[mesh('bl',[(0,-.0115,.0),(0,0,.0035),(0,.0115,0),(0,0,-.0035),(.17,-.0095,0),(.17,0,.003),(.17,.0095,0),(.17,0,-.003),(.225,0,0)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,8),(5,6,8),(6,7,8),(7,4,8)],st,False)]; c12=lambda r,x:[(x,r*math.cos(t),r*math.sin(t)) for t in [2*math.pi*k/40 for k in range(40)]]
    O+=[loft('gp',[c12(r,x) for x,r in((-.012,.012),(-.03,.0125),(-.06,.0145),(-.085,.013),(-.095,.012))],iv),loft('pm',[c12(r,x) for x,r in((-.095,.012),(-.098,.0165),(-.110,.017),(-.114,.012),(-.115,.001))],go)]+[loft('rr',[c12(r,x) for x,r in((x_-.0012,.0125),(x_,.0155),(x_+.0012,.0125))],go) for x_ in(-.03,-.045,-.060,-.075)]+[loft('gd',[[(-.006+.004*sg,y,.0065*math.cos(a_)*1.0) if 0 else (-.006+.0055*math.cos(a_),y+.0,.0055*math.sin(a_)) for a_ in [2*math.pi*k/16 for k in range(16)]] for y in(-.043,-.040,-.02,0,.02,.040,.043) for sg in(0,)],go)]+[ball((-.006,s*.044,0),(.008,.008,.008),go,3) for s in(1,-1)]
    for o in O: o.parent=D
    # five pointed star
    SP=[];n=10
    for i in range(n): r=.026 if i%2==0 else .0115; a=math.pi/2+math.pi*i/5; SP.append((r*math.cos(a),r*math.sin(a),0))
    S_=link(bpy.data.objects.new('S',None)); a=mesh('star',SP+[(0,0,.007)],[(i,(i+1)%n,n) for i in range(n)],en,False); b=mesh('stb',[(x*1.16,y*1.16,-.0015) for x,y,_ in SP]+[(x*1.02,y*1.02,.0012) for x,y,_ in SP],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n))],sv,False); q=cyl((0,0,.0045),(0,0,.0078),.0062,sv,32); [setattr(o,'parent',S_) for o in(a,b,q)]; S_.location=(.15,.10,.0125); S_.rotation_euler=(0,0,.25); box((.15,.10,.005),(.11,.10,.012),cl,.25,.004)
    G,_=(None,None); gl=cyl((-.33,.12,0),(-.33,.12,.085),.030,mat('tea',(.10,.03,.008),.08),32)
    M=seated(); M.location=(.02,1.12,-1.12); M.rotation_euler=(math.radians(10),0,0)
    lamp=emat('tl2',(1,.80,.50),20); sh=mat('tls',(.02,.03,.025),.35,.3); cyl((-.05,.18,.62),(-.05,.18,1.4),.006,sh); loft('ls',[[(-.05+r*math.cos(2*math.pi*i/48),.18+r*math.sin(2*math.pi*i/48),z) for i in range(48)] for z,r in((.64,.03),(.60,.06),(.53,.17),(.525,.17))],sh,False); ball((-.05,.18,.55),(.032,.032,.036),lamp,2); k=light('SPOT',(-.05,.18,.53),70,(1,.80,.52),.03,(-.05,.10,0)); k.data.spot_size=2.2; k.data.spot_blend=.5
    world(col=(.008,.009,.012),strength=.4); light('AREA',(.9,-.4,.6),1.4,(.4,.6,1),.3,(0,0,0)); light('AREA',(-.8,1.6,1.0),2.5,(.35,.5,.9),.4,(0,1.1,.4)); c=cam((0,-.6,.3),(0,0,0),50,.5,4)
    def up(u,t):
        if v=='wide': D.location=(-.05,.02,.0165); D.rotation_euler=(0,0,.35); aim(c,lv((.30,-1.15,.42),(.10,-.95,.36),sm(u)),lv((.02,.28,.10),(.02,.28,.11),sm(u))); c.data.dof.focus_distance=1.35
        else: D.location=(-.05,.0,.0165+.0); D.rotation_euler=(.0,0,lerp(-.35,1.0,sm(u))); a=lv((-.22,-.30,.20),(.12,-.26,.16),sm(u)); aim(c,a,lv((.0,.02,.01),(.06,.05,.01),sm(u))); c.data.dof.focus_distance=(a-V((.03,.03,.015))).length
    return up
# ---------------------------------------------------------------- the fishing boat
def fboat():
    e=link(bpy.data.objects.new('fb',None)); hb=mat('fbh',(.16,.17,.17),.6,bump=[(5,.3)],var=((.06,.075,.085),1.6,.45,.6)); wd=mat('fbw',(.10,.075,.05),.7,bump=[(30,.3)]); L=[]
    for i in range(17): u=i/16; x=-2.6+5.2*u; b=.95*math.sin(math.pi*(.20+.66*u))**.8 if u<.98 else .10; z=.50+.28*u**2.2; L.append([(x+.3*u*u*q,b*y,h) for y,h,q in((0,-.30,0),(.72,-.16,0),(1,z-.0,1),(.93,z,1),(.85,z-.28,.6),(-.85,z-.28,.6),(-.93,z,1),(-1,z,1),(-.72,-.16,0))])
    o=[loft('hl',L,hb)]+[box((x,0,.40),(.28,1.5,.04),wd) for x in(-1.5,0,1.2)]+[cyl((-1.9,.2,.3),(-1.9,.2,1.0),.03,wd)]; [setattr(q,'parent',e) for q in o]; return e
def capman(torch=False):
    e,_=man(torch=torch); [setattr(q,'hide_render',True) for q in e.children if q.name.startswith(('cap','peak'))]; h=ball((0,-.03,1.72),(.105,.12,.085),mat('wool',(.035,.032,.03),.95,bump=[(120,.5)]),3); h.parent=e; return e
@sc('fnet')
def fnet(v):
    night=v=='night'; lib.MURK.update(DAWN,k=.0065 if not night else .012); 
    if not night: lib.MURK.update(top=(.30,.33,.35),mid=(.24,.27,.29),low=(.12,.14,.155))
    else: lib.MURK.update(top=(.020,.028,.042),mid=(.015,.022,.034),low=(.006,.010,.016))
    F=fboat(); a,b=capman(True),capman(); a.parent=F; b.parent=F; a.location=(-.55,.15,-.02); b.location=(.65,.15,-.02); a.rotation_euler=(math.radians(16),0,math.radians(8)); b.rotation_euler=(math.radians(18),0,math.radians(-10)); s,us=sea(col=(.010,.016,.018) if not night else (.004,.009,.012),scale=1.3); rp=ripple(s.data.materials[0]) if v in('surf','night') else None; ro=mat('nro',(.09,.08,.055),.9,bump=[(200,.4)]); N_=[]
    for i in range(16):
        for sg in(1,-1): N_.append(tube('n',[(-.9+.11*i,-.80,.62),(-.9+.11*i+sg*.16,-1.02,.32),(-.9+.11*i+sg*.05,-1.10,.0),(-.9+.11*i-sg*.2,-1.4,-.5)],.006,ro,6))
    for z,y in((.55,-.86),(.40,-.96),(.25,-1.03),(.10,-1.08)): N_.append(tube('nh',[(-.95,y,z),(-.1,y-.03,z-.02),(.9,y,z)],.006,ro,10))
    for i in range(6): N_.append(ball((-.8+.32*i,-.90,.56),(.05,.05,.035),mat('cork',(.20,.12,.06),.8),2))
    [setattr(q,'parent',F) for q in N_]; dk=None
    if v in('surf','night'): rb=mat('drk',(.004,.0045,.005),.62,bump=[(5,.9),(22,.6)],spec=.15); dk=ball((0,0,0),(.55,.20,.13),rb,5); [setattr(q,'co',q.co*(1+.16*math.sin(q.co.x*7+q.co.y*5)+.10*math.sin(q.co.y*11-q.co.x*9+q.co.z*6))) for q in dk.data.vertices]
    if night: lm=emat('nl',(1,.68,.34),45); q=ball((1.4,0,1.25),(.05,.05,.07),lm,2); q.parent=F; p=light('POINT',(1.4,0,1.35),60,(1,.68,.34),.08); p.parent=F; z=cyl((1.4,0,.4),(1.4,0,1.2),.02,ro); z.parent=F
    refog(); murk_world(1.0); light('AREA',(-30,-60,60),16000 if not night else 1500,(.9,.95,1),40,(0,0,0)); c=cam((0,-6,1),(0,0,.5),38)
    def up(u,t):
        us(t); F.location=(0,0,.03*math.sin(t*1.2)); F.rotation_euler=(math.radians(2.5*math.sin(t*1.0)-(2 if v!='wide' else 0)),0,math.radians(4)); pl=.06*math.sin(t*2.4); a.rotation_euler=(math.radians(16+8*math.sin(t*2.4)),0,math.radians(8)); b.rotation_euler=(math.radians(18+8*math.sin(t*2.4+.7)),0,math.radians(-10))
        if v=='pull': aim(c,lv((-3.4,-5.4,1.1),(-2.4,-4.6,.85),sm(u)),lv((0,0,.85),(0,-.2,.75),sm(u)))
        elif v=='wide': a.rotation_euler=(0,0,.1); b.rotation_euler=(0,0,-.3); aim(c,lv((-6,-26,2.0),(-9,-46,4.5),sm(u)),lv((0,0,1.0),(0,0,1.8),sm(u)))
        elif v=='stand': k=sm((t-1)/2.5); a.rotation_euler=(math.radians(16*(1-k)),0,.1); b.rotation_euler=(math.radians(18*(1-k)),0,-.2); aim(c,lv((-4.4,-5.2,.9),(-3.8,-5.0,1.0),sm(u)),(0,0,1.0))
        elif v=='surf': d=sm((t-1.5)/3); dk.location=(.1,-1.75,lerp(-.42,-.075,d)+.02*math.sin(t*1.7)); dk.rotation_euler=(.1*math.sin(t),.05,.25); rp(t,3.2); aim(c,lv((-1.6,-4.0,.75),(-1.0,-3.4,.50),sm(u)),lv((0,-1.6,.12),(.05,-1.7,.05),sm(u)))
        else: d=sm((t-2.5)/4); dk.location=(.2,lerp(-1.15,-1.75,sm((t-1)/2)),lerp(.35,.02,sm((t-1)/2))-1.0*max(0,t-4)**1.4*.22); dk.rotation_euler=(.2,0,.2); rp(t,3.6); aim(c,lv((-6.5,-12,2.2),(-5.0,-9.5,1.9),sm(u)),(0,-.4,.7))
    return up
@sc('wreck')
def wreck(v):
    lib.MURK.update(k=.0035,top=(.40,.30,.20),mid=(.34,.22,.13),low=(.16,.10,.06),z0=-.25,z1=.55,gain=1); e=group(append('ship.blend')); ru=mat('rst',(.16,.065,.028),.85,bump=[(1.5,.5),(12,.3)],var=((.060,.045,.038),.35,.42,.62)); 
    for o in e.children_recursive:
        if o.type=='MESH': [o.data.materials.__setitem__(i,ru) for i in range(len(o.data.materials))]
        if o.type=='LIGHT' or o.name.startswith('port'): o.hide_render=True
    e.rotation_euler=(math.radians(7),math.radians(-1.6),0); s,us=sea(col=(.020,.022,.018),scale=1.2); sp=[light('POINT',p,0,(.75,.88,1),.3) for p in((62,-9.5,6),(20,-10.5,5),(-20,-10,8))]; sk=emat('sprk',(1,.62,.25),70); rng=random.Random(2); SP=[(ball((0,0,-90),(.10,.10,.10),sk,1),rng.randrange(3),rng.uniform(-1,1),rng.uniform(-1.4,.1),rng.uniform(.4,2.4),rng.uniform(0,1)) for _ in range(90)]; PL=[box((40+7*i,-10.4,5),(5.5,.25,4.2),ru) for i in range(3)] if v=='plates' else []; refog(); murk_world(1.0); light('SUN',(0,0,60),1.6,(1,.72,.45),.06,(-60,60,30)); c=cam((0,0,1),(0,1,0),30)
    def up(u,t):
        us(t); P=[q.location for q in sp]
        for i,q in enumerate(sp): q.data.energy=9000*(1 if math.sin(t*19+i*2)+math.sin(t*43+i)>-.5 else .1)*(1 if (t+i*1.3)%4<3 else 0)
        for b,i,x,y,z,ph in SP: q=(t*1.1+ph)%1; on=(t+i*1.3)%4<3; b.location=P[i]+V((x*q*2.6,y*q*2.2,z*q*2-5.5*q*q)) if on else V((0,0,-90))
        for i,b in enumerate(PL): k=max(0,t-1.5-1.6*i); b.location=(40+7*i,-10.4-.5*k,5-3.2*k*k); b.rotation_euler=(-.35*k,0,.05*k)
        if v=='wide': aim(c,lv((150,-120,9),(118,-105,14),sm(u)),lv((20,0,9),(10,0,10),sm(u)))
        else: aim(c,lv((82,-44,3.5),(74,-40,4.0),sm(u)),lv((46,-6,5),(46,-6,4.5),sm(u)))
    return up
@sc('second')
def second(v):
    lib.MURK.update(k=.085,top=(.028,.100,.100),mid=(.006,.034,.040),low=(.0008,.006,.009)); append('ship.blend',skip=('l','c')); d,e=Diver(),Diver(); Q=V((0,-15,-8.6)); T1=torch(d,40,.035); lm=emat('l2',(.85,1,.92),30); b2=ball((0,0,-90),(.10,.10,.10),lm,2); p2=light('POINT',(0,0,-90),420,(.8,1,.9),.1); refog(); murk_world(.5); light('AREA',Q+V((1,-2,5)),260,(.55,1,.95),1.6,Q); light('AREA',Q+V((3,-4,0)),70,(.4,.85,1),1.2,Q); w=surface(500,bright=1.2); motes(700,Q,(7,4,3),a=.0015,b=.006); c=cam((0,0,0),(0,1,0),32)
    def up(u,t):
        w.default_value=t*.35; x=lerp(-1.6,2.6,u); d.swim(t,.8,'trail',-30,.5); d.apply(Q+V((x,0,0)),(88,0,90)); T1((.45,-.1,.15)); g=lerp(-13,-7.5,sm(u)) if v=='follow' else -7.0; e.swim(t+.6,.8,'trail',-30,.5); y=Q+V((x+g,2.4,.7+.15*math.sin(t*.7))); e.apply(y,(86,0,90)); k=sm((t-1.2)/2.5) if v=='follow' else 1-sm((t-2.6)/.5); b2.location=y+V((1.35,-.1,-.05)); p2.location=b2.location; p2.data.energy=420*k; lm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=30*k; [setattr(o,'hide_render',v=='gone' and t>3.2) for o in e.obs]
        aim(c,Q+V((x,0,0))+lv((3.4,-3.3,-.5),(2.7,-2.7,-.2),sm(u)),Q+V((x-.9,.4,.15)))
    return up
@sc('rise')
def rise(v):
    lib.MURK.update(k=.10,top=(.055,.180,.170),mid=(.009,.050,.054),low=(.001,.008,.011)); d=Diver(); refog(); murk_world(.5); w=surface(300,bright=2.3); bpy.data.objects['surface'].location.z=5.2; ku=light('AREA',(0,-.5,5),420,(.6,1,.95),1.4,(0,0,0)); light('AREA',(-2.5,-2,-1.5),30,(.4,.85,1),1,(0,0,0)); sh=shafts(9,((-3,3),(-1,4)),5.1,9,power=.12,w=(.15,.7)); motes(700,(0,0,1.5),(3,3,4),a=.0012,b=.005); bb=[ball((0,0,-90),(1,1,1),emat('bbs',(.75,.9,.95),.7,.08),2) for _ in range(9)]; rng=random.Random(9); BP=[(rng.uniform(-.15,.15),rng.uniform(-.15,.15),.35*i+rng.uniform(0,.2),rng.uniform(.012,.035)) for i in range(9)]; c=cam((0,0,0),(0,0,1),30)
    def up(u,t):
        w.default_value=t*.3; d.reset(); k=.10*math.sin(t*.6)
        for sd,sx in(('L',1),('R',-1)): d.point('upperarm01.'+sd,(sx*.92,-.05+.4*k*(sx>0),-.10)); d.point('lowerarm01.'+sd,(sx*.80,.20+k*(sx>0),-.20)); d.x('upperleg01.'+sd,-6+6*math.sin(t*.7+sx)); d.x('lowerleg01.'+sd,18); d.x('foot.'+sd,38)
        d.x('head',10); z=lerp(-.4,3.4,u) if v=='up' else lerp(2.6,-1.5,u**1.2); d.apply((.15*math.sin(t*.4),0,z),(-78+6*math.sin(t*.4),7*math.sin(t*.35),lerp(-20,24,u))); h=d.world('head',True)
        for b,(x,y,q,r) in zip(bb,BP): s_=t-1.0-q; b.location=h+V((x+.05*math.sin(t*6+q*9),y,.8*s_)) if v=='down' and s_>0 else V((0,0,-90)); b.scale=(r,r,r*.8)
        a=lv((.9,-2.1,z-2.2),(.4,-1.2,z-2.9),sm(u)) if v=='up' else lv((1.4,-3.2,1.2),(1.1,-2.6,1.9),sm(u)); aim(c,a,(0,0,z+.1),roll=math.radians(lerp(-6,10,u))); sh(t,a)
    return up
@sc('berth')
def berth(v):
    up0=Z['jetty']('night' if v=='night' else 'day'); c=bpy.context.scene.camera; sh=[o for o in bpy.data.objects if o.type in('MESH','LIGHT','EMPTY') and o.name.split('.')[0] not in()]
    names=set(); 
    with bpy.data.libraries.load(f'{R}/ship.blend',link=False) as(a,b): names=set(a.objects)
    ship=[o for o in bpy.data.objects if o.name in names]; G=group([o for o in ship if o.parent is None])
    def up(u,t):
        up0(u,t)
        if v=='leave': G.location=(lerp(0,95,u**1.4),-2-3*u,0); aim(c,lv((-60,-46,14),(-40,-30,6),sm(u)),lv((20,6,6),(30,10,4),sm(u)))
        else: G.location=(0,0,-900); aim(c,lv((-60,-90,60),(-10,-22,9),sm(u)),lv((-8,6,0),(0,6,.5),sm(u)))
    return up
if __name__=='__main__': run()
