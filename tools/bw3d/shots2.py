"3D scenes for the long film. every scene takes a variant v. 12 fps, motion filled in later."
from shots import *
import lib, os, random
Z={}
def sc(name):
    def d(f): Z[name]=f; return f
    return d
def emat(name,col,e,rough=.5):
    m=mat(name,col,rough); q=m.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(*col,1); q.inputs['Emission Strength'].default_value=e; m['fogdone']=0; return m
def cyl(a,b,r,m,n=20):
    o=tube('cyl',[a,V(a).lerp(V(b),.5),b],r,m,4); o.data.bevel_resolution=10; o.data.use_fill_caps=True; return o
def ball(c,s_,m,sub=4):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1,location=c); o=bpy.context.object; o.scale=s_; o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); return o
def group(obs):
    e=link(bpy.data.objects.new('g',None))
    for o in obs:
        if o.parent is None: o.parent=e
    return e
def walker():
    e,rig=man(); bo=mat('trous',(.018,.018,.022),.85); L=[]
    for sx in(-1,1):
        h=link(bpy.data.objects.new('leg',None)); h.parent=e; h.location=(sx*.095,0,.80); k=loft('leg',[[(r*math.cos(t),r*1.1*math.sin(t),z) for t in [2*math.pi*q/20 for q in range(20)]] for z,r in((0,.10),(-.38,.078),(-.72,.075))],bo); k.parent=h; f=ball((0,-.06,-.755),(.052,.13,.045),bo,2); f.parent=h; L.append((h,sx))
    def step(t,rate=.95):
        p=t*rate*2*math.pi
        for h,sx in L: h.rotation_euler=(math.radians(22)*math.sin(p+(sx>0)*math.pi),0,0)
        return .018*abs(math.sin(p))
    for o in list(e.children):
        if o.name.startswith('peak'): o.hide_render=True
    return e,step
def under_light(p,e=1): light('AREA',(p[0]+.4,p[1]-1.2,p[2]+3.2),130*e,(.55,1,.95),1.0,p); light('AREA',(p[0]-1.8,p[1]+.4,p[2]+.7),26*e,(.35,.85,1),.6,p)
# ---------------------------------------------------------------- ships
@sc('fleet')
def fleet(v):
    lib.MURK.update(DAWN,k=.0042); a=group(append('ship.blend')); s,us=sea(); D=[]
    for x,y,k in((170,-34,.60),(250,30,.60)):
        e=link(bpy.data.objects.new('d',None)); 
        for o in list(a.children): q=o.copy(); link(q); q.parent=e
        e.scale=(k,k,k); e.location=(x,y,0); D.append(e)
    wm=emat('foam',(.55,.62,.68),.35,.9); refog(); murk_world(1.05); light('AREA',(120,-160,150),420000,(.8,.9,1),90,(60,0,5)); c=cam((0,0,1),(0,1,0),50)
    def up(u,t):
        us(t); a.location=(lerp(-60,-20,u),4,.25*math.sin(t*.6)); D[0].location=(lerp(120,170,u),-34,.2*math.sin(t*.7)); D[1].location=(lerp(190,235,u),32,.2*math.sin(t*.8)); aim(c,lv((330,-62,2.2),(318,-50,5.5),sm(u)),lv((120,-4,11),(70,0,14),sm(u)))
    return up
@sc('jetty')
def jetty(v):
    lib.MURK.update(DAWN,k=.0052 if v!='night' else .010); append('ship.blend'); s,us=sea(rough=.05); st=mat('stone',(.17,.165,.155),.85,bump=[(.8,.5),(9,.3)],var=((.07,.072,.07),.5,.4,.7)); dk=mat('crane',(.05,.055,.06),.6); box((0,29,0),(420,28,8),st,bev=.2)
    for x in range(-190,200,14): box((x,14.9,1.2),(1.1,.5,5.5),dk)
    for x in(-60,25,120):
        for dx in(-4,4):
            for dy in(-3,3): cyl((x+dx,30+dy,4),(x+dx*.4,30+dy*.4,22),.35,dk)
        box((x,30,23),(7,6,4),dk); cyl((x,30,24),(x-10,8,48),.5,dk); cyl((x-10,8,48),(x-10,8,14),.06,dk)
    for i,x in enumerate(range(-170,180,42)): box((x,58,11),(30,18,14+3*(i%3)),st,bev=.1)
    for x in range(-90,100,26): cyl((x,13.5,6),(x-5,8,9),.09,dk)
    lm=emat('lamp',(1,.62,.28),40 if v=='night' else 12)
    for x in range(-180,190,30): cyl((x,18,4),(x,18,11),.12,dk); ball((x,17.4,11),(.35,.35,.25),lm,2)
    if v=='night':
        for x in range(-180,190,30): light('POINT',(x,16,10.5),2600,(1,.65,.32),.4)
    refog(); murk_world(1.0 if v!='night' else .10); light('AREA',(80,-190,160),420000 if v!='night' else 30000,(.8,.9,1),90,(0,0,5)); c=cam((0,0,1),(0,1,0),32)
    def up(u,t):
        us(t)
        if v=='night': aim(c,lv((-128,-46,5.5),(-112,-38,.55),sm(u)),lv((-40,0,9),(-46,0,5),sm(u)))
        else: aim(c,lv((-190,-118,66),(-150,-92,34),sm(u)),lv((-10,4,6),(0,4,8),sm(u)))
    return up
@sc('turn')
def turn(v):
    lib.MURK.update(DAWN,k=.0006); e=group(append('ship.blend')); s,us=sea(col=(.006,.018,.022),rough=.12,scale=.35)
    fm=bpy.data.materials.new('foam'); fm.use_nodes=True; nt=fm.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); g=nt.nodes.new('ShaderNodeNewGeometry'); n=N(nt,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.09; n.inputs['Detail'].default_value=12; n.inputs['Roughness'].default_value=.7; nt.links.new(g.outputs['Position'],n.inputs[0]); at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='a'; k=math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',n.outputs[0],.40,False),3.2,True); k=math_(nt,'MULTIPLY',k,at.outputs['Fac']); d=nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.62,.70,.72,1); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(k,mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(d.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); fm['fogdone']=1
    NA=180; W_=[]
    for sg in(1,-1):
        vs=[];fs=[]
        for i in range(NA+1):
            for r in(70,82,94,104,112): vs.append((r,i/NA,.12))
        for i in range(NA):
            for j in range(4): q=i*5+j; fs.append((q,q+1,q+6,q+5))
        o=mesh('wake',vs,fs,fm,False); a=o.data.attributes.new('a','FLOAT','POINT'); W_.append((o,a,sg))
    refog(); murk_world(.9); light('SUN',(0,0,50),2.2,(1,.95,.88),.05,(40,60,0)); c=cam((0,0,300),(0,0,0),35)
    def up(u,t):
        us(t*2); an=math.radians(lerp(-20,170,sm(u)**1.0)); a0=math.radians(-20); e.rotation_euler=(0,0,an); 
        for o,a,sg in W_:
            co=[];al=[]
            for i in range(NA+1):
                f=i/NA; th=lerp(a0,an,f)+(0 if sg>0 else math.pi)
                for j,r in enumerate((70,82,94,104,112)): rr=r+(1-f)*8*(j-2)*.5; co+=[rr*math.cos(th),rr*math.sin(th),.12]; al.append((0,.7,1,.7,0)[j]*(f**1.6)*min(1,u*8))
            o.data.vertices.foreach_set('co',co); a.data.foreach_set('value',al); o.data.update()
        aim(c,lv((30,-150,255),(-40,-120,275),sm(u)),(0,0,0),roll=math.radians(lerp(-6,6,u)))
    return up
@sc('hull')
def hull(v):
    lib.MURK.update(k=.026,top=(.035,.13,.13),mid=(.006,.036,.042),low=(.0008,.006,.009),gain=1); append('ship.blend',skip=('l','c')); dv=Diver() if v in('look','margin') else None
    if v=='margin':
        lib.MURK.update(k=.030); sd=mat('silt',(.05,.06,.05),.95,bump=[(.5,.8),(4,.4)]); n=60; rng=random.Random(2); mesh('bed',[(-60+120*i/n,-60+120*j/n,-12.6+.25*math.sin(i*.9)*math.cos(j*.7)+rng.uniform(-.06,.06)) for j in range(n+1) for i in range(n+1)],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],sd)
    refog(); murk_world(.5); light('SUN',(0,0,50),1.1,(.6,1,.95),.3,(6,3,0)); w=surface(500,bright=1.5); sh=shafts(14,((-20,40),(-40,-13)),-.05,20,power=.32,w=(.5,2.2)); c=cam((0,0,0),(0,1,0),24)
    if v=='look': light('AREA',(6,-9,-11.5),260,(.6,1,.95),2,(4,-5,-7)); motes(600,(4,-9,-10),(5,4,3),a=.003,b=.010)
    elif v=='margin': light('AREA',(0,-13,-9),420,(.6,1,.95),3,(0,-3,-10)); motes(600,(0,-8,-10),(8,5,3),a=.003,b=.010)
    else: motes(700,(0,-24,-7),(12,8,6),a=.004,b=.012)
    def up(u,t):
        w.default_value=t*.35
        if v=='slow': a=lv((34,-31,-15),(22,-28,-13),sm(u)); aim(c,a,lv((-6,0,-3),(-14,0,-4),sm(u)))
        elif v=='sink': a=lv((26,-33,2.4),(20,-27,-9.5),sm(u)); aim(c,a,lv((-6,0,5),(-12,-4,-4.5),sm(u)))
        elif v=='look': dv.swim(t,.35,'reach',-62,.4); dv.apply((lerp(3.2,4.4,u),-7.2,lerp(-9.6,-9.15,u)),(62,0,96)); a=lv((9.4,-11.8,-12.6),(7.6,-11.2,-12.0),sm(u)); aim(c,a,lv((2.4,-5.4,-7.7),(2.8,-5.0,-7.2),sm(u)))
        else: dv.swim(t,.7,'trail',-30,.5); dv.apply((lerp(-2.4,1.6,u),-4.2,-9.75),(88,0,90)); a=lv((-.6,-11.2,-9.9),(.6,-9.8,-9.75),sm(u)); aim(c,a,(lerp(-.6,.6,u),0,-9.75))
        sh(t,a)
    return up
@sc('water')
def water(v):
    lib.MURK.update(DAWN,k=.012 if v!='night' else .02); s,us=sea(scale=1.15); append('ship.blend') if v=='near' else None; refog(); murk_world(1.0 if v!='night' else .18); light('AREA',(20,80,60),50000 if v!='night' else 5000,(.75,.88,1),60,(0,0,0)); c=cam((0,0,1),(0,1,0),30)
    def up(u,t):
        us(t)
        if v=='near': aim(c,lv((60,-46,7),(52,-36,1.3),sm(u)),lv((20,-14,2.5),(22,-16,.2),sm(u)))
        else: aim(c,lv((0,-22,9.5),(0,-15,3.0),sm(u)),lv((0,14,-3),(0,2,-.5),sm(u)))
    return up
# ---------------------------------------------------------------- the launch
@sc('slip')
def slip(v):
    lib.MURK.update(DAWN,k=.026 if v=='a' else .02,top=(.10,.125,.15),mid=(.08,.10,.12)); bt=boat(); dv=Diver(); m1,_=man(); m1.parent=bt; m1.location=(-1.2,.25,.75); m1.rotation_euler=(0,0,math.radians(10)); s,us=sea(scale=1.4); rp=ripple(s.data.materials[0]); refog(); murk_world(.95); bt.location=(0,1.28,0); light('AREA',(-3,-6,4),900,(.75,.88,1),1.6,(0,0,.3)).visible_glossy=False; light('AREA',(2.4,-1.2,1.5),110,(1,.72,.45),.5,(0,0,.4)).visible_glossy=False; c=cam((0,-3,.5),(0,0,.4),42,3.2,2.8)
    def up(u,t):
        us(t); T=2.0 if v=='a' else 3.0; rp(t,T+1.2); d=max(0,t-T); z=lerp(.0,-1.12,sm((t-.2)/2.2))-.16*max(0,t-T-.8)**1.7+.012*math.sin(t*2); dv.reset(); k=1-sm((t-T)/.8)
        dv.point('upperarm01.L',V((.7,-.5,-.35)).lerp(V((.55,.10,-.55)),k)); dv.point('lowerarm01.L',V((.15,-.95,.05)).lerp(V((.35,.45,.10)),k)); dv.point('upperarm01.R',(-.6,-.5,-.5)); dv.point('lowerarm01.R',(-.1,-.95,.0)); dv.x('head',-4+8*k)
        for sd in'LR': dv.x('upperleg01.'+sd,8*math.sin(t*3+(sd=='L')*3)); dv.x('lowerleg01.'+sd,18)
        dv.apply((0,-.28,z),(5,0,-24+10*u),(0,0,0)); bt.location.z=.04*math.sin(t*1.1); a=lv((-1.5,-3.6,.55),(-1.05,-3.0,.42),sm(u)) if v=='a' else lv((1.9,-3.4,1.7),(1.1,-2.7,.75),sm(u)); aim(c,a,lv((0,0,.75),(0,-.2,.22),sm(u))); c.data.dof.focus_distance=(V((0,-.3,.4))-a).length
    return up
@sc('launch')
def launch(v):
    lib.MURK.update(DAWN,k=.0085); append('ship.blend'); bt=boat(); m1,_=man(); m1.parent=bt; m1.location=(-2.7,-.2,.75); m1.rotation_euler=(0,0,math.radians(150)); dv=Diver(); s,us=sea(scale=1.2); refog(); murk_world(1.05); light('AREA',(60,-160,120),150000,(.78,.9,1),70,(0,-30,0)); c=cam((0,0,1),(0,1,0),30)
    P=V((30,-74,0)); f=light('AREA',(26,-80,4),260,(.8,.9,1),2,P); f.visible_glossy=False
    def up(u,t):
        us(t); bt.location=P+V((0,0,.05*math.sin(t*1.1))); bt.rotation_euler=(math.radians(1.8*math.sin(t*.9)),0,math.radians(18))
        dv.reset(); dv.point('upperarm01.L',(.45,-.6,-.6)); dv.point('lowerarm01.L',(-.3,-.8,-.2)); dv.point('upperarm01.R',(-.45,-.6,-.6)); dv.point('lowerarm01.R',(.3,-.8,-.2)); dv.x('head',18)
        if v=='set': dv.apply((0,0,0),(0,0,200),(0,0,0)); dv.rig.matrix_world=bt.matrix_world@Matrix.Translation((-1.75,.1,.78))@Euler((0,0,math.radians(-100))).to_matrix().to_4x4(); m1.rotation_euler=(math.radians(12),0,math.radians(82))
        else: dv.apply((0,0,-30))
        if v=='wide': aim(c,lv((44,-118,3.2),(40,-109,4.4),sm(u)),lv((26,-30,14),(24,-30,16),sm(u)))
        elif v=='two': dv.rig.matrix_world=bt.matrix_world@Matrix.Translation((-1.5,.25,.78))@Euler((0,0,math.radians(150))).to_matrix().to_4x4(); aim(c,lv((14,-92,2.2),(18,-88,2.4),sm(u)),lv((30,-70,3.6),(30,-70,3.2),sm(u)))
        elif v=='set': aim(c,lv((25.6,-81.5,2.5),(26.4,-80.2,2.3),sm(u)),lv((28,-74.8,1.75),(28,-74.8,1.70),sm(u)))
        else: aim(c,lv((56,-100,2.4),(62,-108,5.0),sm(u)),lv((28,-70,3.5),(24,-60,5),sm(u)))
    return up
# ---------------------------------------------------------------- wooden piles
@sc('piles')
def piles(v):
    lib.MURK.update(k=.17 if v!='surf' else .05,top=(.050,.130,.095),mid=(.010,.040,.034),low=(.001,.007,.007)); wd=mat('pile',(.055,.042,.028),.85,bump=[(6,.8),(40,.5)],var=((.025,.050,.022),1.6,.42,.62)); wr=mat('wire',(.05,.035,.022),.8,bump=[(300,.3)]); wd2=mat('weed',(.03,.055,.018),.6); rng=random.Random(7); T_=[]
    if v=='surf': lib.MURK.update(DAWN,k=.045)
    for i in range(-5,6):
        for j in range(-1,8):
            if v!='surf' and (j<0 and i in(-1,0,1) or (i==0 and j<3) or (i==-1 and j<2)): continue
            x=i*1.75+rng.uniform(-.15,.15); y=j*1.75+rng.uniform(-.15,.15); r=rng.uniform(.15,.20); lean=rng.uniform(-.12,.12); o=loft('p',[[(x+lean*z/6+r*(1+.10*math.sin(3*t+z*2)+.05*math.sin(9*t))*math.cos(t),y+r*(1+.10*math.sin(3*t+z*2))*math.sin(t),z) for t in [2*math.pi*k/22 for k in range(22)]] for z in [(-7+q*.5) for q in range(18)]],wd)
            for _ in range(5 if v!='surf' else 0): z=rng.uniform(-4,-.4); a=rng.uniform(0,6.28); L=rng.uniform(.08,.30); px,py=x+r*math.cos(a),y+r*math.sin(a); tube('w',[(px,py,z),(px+.05*math.cos(a),py+.05*math.sin(a),z-L*.5),(px+.03,py,z-L)],.004,wd2,5)
    for j in range(0,7):
        for q in(0,1): z=-1.1-2.0*((j+q)%2)-q*.4; box((0,j*1.75+.22,z),(19,.14,.24),wd,0,.02)
    for i in(-3,-1,2,4): cyl((i*1.75,-1,-3.6),(i*1.75+1.6,7,-.6),.09,wd)
    for k in range(16):
        x=rng.uniform(-4,4); y=rng.uniform(-.8,5); z=rng.uniform(-3,-.6); tube('wr',[(x,y,z)]+[(x+rng.uniform(-1.2,1.2),y+rng.uniform(-.7,.7),z-rng.uniform(0,1.0)) for _ in range(4)],rng.choice((.007,.011,.018)),wr,14)
    dv=None
    if v=='surf':
        s,us=sea(scale=1.8); box((0,5,2.3),(24,15,.35),wd); refog(); murk_world(.8); light('AREA',(0,-14,6),900,(.75,.88,1),6,(0,3,0)).visible_glossy=False
    else:
        dv=Diver(); refog(); murk_world(.42); w=surface(200,bright=1.6,col=(.6,.85,.62)); light('AREA',(0,-3,3),700,(.7,1,.8),3,(0,1,-2)); light('AREA',(-3,-3,-1),90,(.6,1,.85),1.5,(0,2,-2)); motes(700,(0,1.2,-2),(3.5,3,1.6),a=.0015,b=.006); sh=shafts(10,((-4,4),(-1,4)),-.05,6,col=(.5,.8,.5),power=.10,w=(.08,.35))
    sp=light('SPOT',(0,0,0),700,(1,.88,.66),.03,(0,1,0)); sp.data.spot_size=math.radians(38 if v=='surf' else 46); sp.data.spot_blend=.8; f1=light('AREA',(0,0,0),9,(.6,1,.9),.4,(0,1,0)); c=cam((0,-3,-2),(0,0,-2),28); tube('near',[(-1.2,-1.35,-1.1),(-.3,-1.45,-1.75),(.6,-1.3,-1.5),(1.5,-1.4,-2.2)],.012,wr,20) if v=='wire' else None
    if v=='surf': sp.data.energy=2200
    def up(u,t):
        if v=='surf':
            us(t); a=lv((-3.4,-4.6,.75),(2.0,-4.1,.6),u); aim(c,a,a+V((.12*math.sin(t*.7),5,-.10))); sp.location=a+V((.3,-.2,.5)); tg=a+V((2.2*math.sin(t*.8),6,-.7)); sp.rotation_mode='QUATERNION'; sp.rotation_quaternion=(tg-sp.location).to_track_quat('-Z','Y'); f1.location=(0,0,30); return
        w.default_value=t*.4; stuck=v in('stuck','pull'); dv.swim(t,.5 if stuck else .8,'reach',-46,.75 if stuck else .5)
        if v=='find': p=V((lerp(-.9,-.75,u),lerp(-1.6,.75,u),-2.0)); a=lv((1.25,1.1,-1.75),(.75,2.45,-1.85),sm(u)); tg=p+V((.12,.35,.05))
        elif v=='wide': p=V((lerp(-.9,.6,u),.85,-2.1)); a=lv((-.4,-1.6,-1.9),(-.9,-5.2,-1.2),sm(u)); tg=p+V((.2,.3,.1))
        elif v=='wire': p=V((lerp(-.8,-.5,u),lerp(.2,.9,u),-1.9)); a=lv((.9,-2.1,-1.9),(-.3,-2.0,-1.75),sm(u)); tg=p+V((.1,.2,.1))
        else:
            j=.05*math.sin(t*7)*(1 if v=='pull' else sm((t-1.5)/.5)); p=V((-.85+j,.55,-1.95+.03*math.sin(t*5))); a=lv((.55,1.75,-1.62),(.30,1.55,-1.70),sm(u)); tg=p+V((.05,.45,.10)); dv.point('upperarm01.L',(.55,-.65,.35+.2*math.sin(t*6))); dv.point('lowerarm01.L',(-.1,-.7,.7+.3*math.sin(t*6+1)))
        dv.apply(p,(76,6*math.sin(t*1.1),180+(-8 if not stuck else 34))); h=dv.world('head',True); sw=.9*math.sin(t*(.9 if not stuck else 3.1)); sp.location=h+V((.1,.15,.05)); T1=h+V((sw,2.6,-.25+.25*math.sin(t*.7))); sp.rotation_mode='QUATERNION'; sp.rotation_quaternion=(T1-sp.location).to_track_quat('-Z','Y'); f1.location=h+V((.6,-.9,.7)); f1.rotation_mode='QUATERNION'; f1.rotation_quaternion=(h-f1.location).to_track_quat('-Z','Y'); aim(c,a,tg); sh(t,a)
    return up
# ---------------------------------------------------------------- town
@sc('street')
def street(v):
    lib.MURK.update(DAWN,k=.026,top=(.060,.085,.125),mid=(.075,.098,.130),low=(.05,.065,.085)); br=mat('brick',(.055,.040,.034),.85,bump=[(5,.4),(40,.3)],var=((.030,.026,.026),1.2,.4,.65)); wh=mat('sill',(.20,.20,.19),.7); gl=mat('gl',(.010,.014,.02),.06); rf=mat('roof',(.022,.024,.028),.7,bump=[(6,.6)]); cob=mat('cob',(.028,.031,.036),.22,bump=[(9,.9),(60,.3)],coat=.5); pv=mat('pave',(.05,.052,.055),.35,bump=[(3,.3)]); em=emat('win',(1,.60,.26),2.6); dk=mat('irn',(.012,.012,.014),.4); rng=random.Random(11)
    mesh('road',[(-3,-20,0),(3,-20,0),(3,120,0),(-3,120,0)],[(0,1,2,3)],cob,False)
    for sx in(-1,1):
        box((sx*3.9,50,.06),(1.8,140,.14),pv); y=-14
        while y<110:
            W_=rng.uniform(5,7); Hh=rng.uniform(6.2,8.6); box((sx*8.8,y+W_/2,Hh/2),(8,W_-.05,Hh),br,bev=.02); mesh('rf',[(sx*4.6,y,Hh),(sx*4.6,y+W_,Hh),(sx*8.8,y+W_,Hh+2.2),(sx*8.8,y,Hh+2.2)],[(0,1,2,3)],rf,False); box((sx*8.2,y+.6,Hh+2.6),(.8,.9,2.0),br)
            for fl in(1.7,4.4)+((6.9,) if Hh>8 else ()):
                for q in(.27,.73):
                    yy=y+W_*q; lit=rng.random()<.07; box((sx*4.79,yy,fl),(.06,1.0,1.5),em if lit else gl,bev=0); box((sx*4.76,yy,fl-.80),(.14,1.2,.10),wh); box((sx*4.76,yy,fl+.80),(.12,1.2,.12),wh); box((sx*4.75,yy,fl),(.05,.05,1.5),wh,bev=0); box((sx*4.75,yy,fl),(.05,1.0,.05),wh,bev=0)
            box((sx*4.78,y+W_*.5,1.1),(.08,.95,2.1),dk); y+=W_
    lm=emat('lampg',(1,.70,.36),26)
    for i,y in enumerate(range(-4,110,17)):
        sx=1 if i%2 else -1; cyl((sx*3.25,y,0),(sx*3.25,y,4.1),.05,dk); ball((sx*3.25,y,4.3),(.15,.15,.2),lm,2); light('POINT',(sx*3.05,y,4.2),240,(1,.68,.36),.15)
    n={'three':3,'two':2,'hotel':1,'window':0}.get(v,1); M=[]
    for i in range(n): e,st=walker(); M.append((e,st,(-.9,.0,.95)[i] if n==3 else (-.45,.45)[i] if n==2 else -3.7,i))
    if v=='window': hw=box((-4.70,9.2,4.4),(.08,1.0,1.5),em,bev=0); pl=light('AREA',(-4.3,9.2,4.4),40,(1,.62,.28),.8,(0,8,0))
    if v=='hotel': dl=light('AREA',(-4.5,24.4,2.3),160,(1,.70,.36),.8,(-3.4,24,0)); sg=box((-4.35,24.4,3.05),(.9,.10,.5),dk)
    refog(); murk_world(.75); light('AREA',(0,70,30),9000,(.55,.70,1),25,(0,0,0)); c=cam((0,0,1),(0,1,0),40)
    def up(u,t):
        for e,st,x,i in M: d=1.25*t; e.location=(x+.05*i,(5.5 if v!='hotel' else 13)+d+.4*i,.02+st(t+.23*i)); e.rotation_euler=(0,0,math.pi)
        if v=='window':
            on=t<2.4; b=em.node_tree.nodes['Principled BSDF']; hw.hide_render=not on; pl.data.energy=40 if on else 0; aim(c,lv((2.2,.8,1.5),(1.7,2.0,1.6),sm(u)),lv((-4.7,9.6,4.0),(-4.7,9.4,4.2),sm(u)))
        elif v=='hotel': aim(c,lv((1.2,6.2,1.45),(.6,9.0,1.5),sm(u)),lv((-3.4,20,1.5),(-3.6,24,1.8),sm(u)))
        elif v=='two': aim(c,lv((.3,.6,.75),(.2,.2,1.9),sm(u)),lv((0,16,1.4),(0,18,1.6),sm(u)))
        else: aim(c,lv((1.7,-1.0,.55),(1.3,1.8,.7),sm(u)),lv((-.3,14,1.5),(-.2,18,1.6),sm(u)))
    return up
@sc('cane')
def cane(v):
    lib.MURK.update(k=.0001); wd=mat('malacca',(.10,.040,.014),.25,bump=[(50,.12)],var=((.045,.018,.008),9,.4,.65),coat=.5); sv=mat('silver',(.75,.74,.72),.22,1,bump=[(60,.05)]); go=mat('gold',(.95,.60,.18),.24,1,bump=[(200,.04)]); stl=mat('blade',(.70,.72,.75),.12,1); fl=mat('tbl',(.020,.018,.017),.35,bump=[(20,.1)],coat=.2)
    H=link(bpy.data.objects.new('H',None)); S_=link(bpy.data.objects.new('S',None)); c12=lambda r,x:[(x,r*math.cos(t),r*math.sin(t)) for t in [2*math.pi*k/40 for k in range(40)]]
    sh=loft('shaft',[c12(r,x) for x,r in((.0,.0108),(.02,.0112),(.30,.0102),(.85,.0085),(.86,.006))],wd); sh.parent=S_; col=loft('collar',[c12(r,x) for x,r in((-.001,.0118),(.0,.0126),(.012,.0126),(.014,.0120),(.018,.0126),(.024,.0126),(.025,.0115))],sv); col.parent=S_
    hd=loft('hand',[c12(r,x) for x,r in((-.001,.0118),(-.004,.0128),(-.012,.0120),(-.05,.0125),(-.085,.0145),(-.105,.0170),(-.112,.0160),(-.116,.010),(-.117,.001))],sv); hd.parent=H
    for i in range(9): q=loft('rg',[c12(r,-.02-.007*i+d) for d,r in((-.0012,.0121),(0,.0136),(.0012,.0121))],sv); q.parent=H
    bl=mesh('blade',[(0,-.0052,0),(0,0,.0016),(0,.0052,0),(0,0,-.0016),(.46,-.0036,0),(.46,0,.0011),(.46,.0036,0),(.46,0,-.0011),(.50,0,0)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,8),(5,6,8),(6,7,8),(7,4,8)],stl,False); bl.parent=H
    cr=[]; X=-.118; B=ball((X-.0045,0,0),(.0068,.0165,.0125),go); cr.append(B)
    for s_ in(1,-1):
        for k in range(4): a=math.radians(-50+34*k); y,z=math.cos(a),math.sin(a); cr.append(tube('lg',[(X-.003,s_*.013*y,.010*z),(X-.009,s_*(.022*y),.017*z+.003),(X-.001,s_*(.030*y),.025*z)],.0013,go,8))
        cr.append(tube('arm',[(X-.005,s_*.011,.008),(X-.010,s_*.017,.016),(X-.007,s_*.012,.024)],.0021,go,8)); cr.append(ball((X-.007,s_*.0095,.027),(.0030,.0036,.0062),go,3)); cr.append(ball((X-.010,s_*.004,.0105),(.0014,.0014,.0014),mat('eye',(.01,.01,.01),.1),2))
    for o in cr: o.parent=H
    G=link(bpy.data.objects.new('G',None)); H.parent=G; S_.parent=G
    mesh('tbl',[(-2,-2,-.019),(2,-2,-.019),(2,2,-.019),(-2,2,-.019)],[(0,1,2,3)],fl,False); world(col=(.01,.012,.016),strength=.5); k1=light('AREA',(-.35,-.30,.40),5.0,(1,.86,.66),.10,(-.05,0,0)); light('AREA',(.35,.45,.22),4.0,(.55,.75,1),.25,(0,0,0)); light('AREA',(.0,.0,.6),1.2,(1,.95,.9),.5,(0,0,0)); c=cam((0,-.3,.1),(0,0,0),70,.3,4)
    def up(u,t):
        if v=='blade':
            G.rotation_euler=(0,0,0); d=sm((t-3.6)/2.2)*.30; S_.location=(d,0,0); H.location=(-.02*sm((t-3.6)/2.2),0,0)
            a=lv((-.30,-.10,.115),(-.20,-.23,.10),sm(t/3.6)).lerp(V((-.235,-.185,.115)),sm((t-3.2)/3)); T_=lv((-.115,0,.004),(-.09,0,0),sm(t/3.6)).lerp(V((.03,0,0)),sm((t-3.2)/3)); aim(c,a,T_); c.data.dof.focus_distance=(T_-a).length
        else:
            S_.location=(0,0,0); an=lerp(-60,40,sm(u)); k1.location=(.5*math.sin(math.radians(an))-.1,-.25,.32); k1.rotation_mode='QUATERNION'; k1.rotation_quaternion=(V((-.11,0,0))-k1.location).to_track_quat('-Z','Y'); a=lv((-.27,-.07,.09),(-.235,-.10,.075),sm(u)); aim(c,a,(-.112,0,.004)); c.data.dof.focus_distance=(V((-.118,0,.004))-a).length
    return up
@sc('room')
def room(v):
    lib.MURK.update(k=.0001); wl=mat('wall',(.17,.18,.16),.9,bump=[(30,.05)],var=((.13,.14,.125),1.5,.4,.7)); fl=mat('floor',(.050,.028,.015),.35,bump=[(20,.1)],coat=.3); wh=mat('sheet',(.52,.53,.54),.85,bump=[(5,.6),(30,.25)]); wo=mat('wood',(.075,.036,.017),.35,bump=[(25,.15)],coat=.3); lea=mat('leather',(.075,.032,.014),.45,bump=[(150,.4)],coat=.2); br=mat('brass',(.7,.5,.2),.3,1); bk_=mat('blk',(.02,.02,.022),.5); cur=mat('cur',(.10,.11,.12),.9,bump=[(8,.3)]); rug=mat('rug',(.07,.022,.020),.95,bump=[(120,.6)])
    X,Y,Hh=3.6,4.2,2.6
    mesh('fl',[(0,0,0),(X,0,0),(X,Y,0),(0,Y,0)],[(0,1,2,3)],fl,False); mesh('ce',[(0,0,Hh),(X,0,Hh),(X,Y,Hh),(0,Y,Hh)],[(0,3,2,1)],wl,False); mesh('bw',[(0,Y,0),(X,Y,0),(X,Y,Hh),(0,Y,Hh)],[(0,1,2,3)],wl,False); mesh('rw',[(X,0,0),(X,Y,0),(X,Y,Hh),(X,0,Hh)],[(0,3,2,1)],wl,False)
    y0,y1,z0,z1=1.5,2.7,.9,2.15 # window in the left wall
    for a,b,p,q in((0,y0,0,Hh),(y1,Y,0,Hh),(y0,y1,0,z0),(y0,y1,z1,Hh)): mesh('lw',[(0,a,p),(0,b,p),(0,b,q),(0,a,q)],[(0,1,2,3)],wl,False)
    for yy in(y0,(y0+y1)/2,y1): box((0,yy,(z0+z1)/2),(.06,.05,z1-z0),wo,bev=0)
    for zz in(z0,(z0+z1)/2,z1): box((0,(y0+y1)/2,zz),(.06,y1-y0,.05),wo,bev=0)
    for s_,yc in((-1,y0-.12),(1,y1+.12)):
        n=30; mesh('cur',[(.10+.035*math.sin(i*1.35),yc-.2+.4*i/n,z) for z in(.35,2.3) for i in range(n+1)],[(i,i+1,n+2+i,n+1+i) for i in range(n)],cur)
    box((X/2,Y-.03,.09),(X,.05,.18),wo); box((X-.03,Y/2,.09),(.05,Y,.18),wo)
    # bed along the back wall
    box((2.35,3.2,.32),(2.1,1.15,.18),wo); [cyl((x,y,0),(x,y,.95 if x>3 else .6),.035,br) for x in(1.32,3.40) for y in(2.68,3.72)]; cyl((3.4,2.68,.93),(3.4,3.72,.93),.03,br); cyl((1.32,2.68,.58),(1.32,3.72,.58),.03,br)
    n=40; rng=random.Random(3); f=lambda x,y:.60+.030*math.sin(x*5+y*3)+.018*math.sin(y*13+x*4)-.35*max(0,(2.72-y)/.12)**1.2*(y<2.72); mesh('mat',[(1.36+2.0*i/n,2.60+1.12*j/n,max(.22,f(1.36+2.0*i/n,2.60+1.12*j/n))) for j in range(n+1) for i in range(n+1)],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],wh); ball((3.0,3.2,.70),(.26,.40,.10),wh)
    box((1.9,1.5,.006),(1.7,1.1,.012),rug)
    CASE=[box((2.05,3.12,.80),(.72,.44,.24),lea,.12,.03)]+[box((2.05+dx,2.90+dx*.12,.82),(.05,.03,.07),br,.12,.004) for dx in(-.2,.2)]+[tube('hd',[(1.97,2.885,.84),(1.99,2.85,.87),(2.10,2.86,.87),(2.13,2.90,.84)],.012,lea,8)]
    # chair with the cane
    cx,cy=1.0,3.35
    for dx in(-.2,.2):
        for dy in(-.2,.2): cyl((cx+dx,cy+dy,0),(cx+dx,cy+dy,.46 if dy<0 else 1.0),.02,wo)
    box((cx,cy,.46),(.46,.46,.04),wo)
    for z in(.66,.82,.97): box((cx,cy+.2,z),(.42,.025,.06),wo)
    CN=[cyl((cx+.36,cy-.32,.0),(cx+.17,cy-.02,.80),.011,wo),cyl((cx+.17,cy-.02,.80),(cx+.145,cy+.02,.91),.014,mat('sv',(.8,.8,.78),.2,1)),ball((cx+.143,cy+.022,.925),(.018,.016,.013),mat('gd',(.95,.6,.15),.2,1),3)]
    box((3.25,2.25,.33),(.5,.42,.62),wo); lb=cyl((3.25,2.25,.64),(3.25,2.25,.86),.03,br); ls=emat('shade',(1,.62,.30),2.2 if v in('eve',) else 0); loft('sh',[[(3.25+r*math.cos(t),2.25+r*math.sin(t),z) for t in [2*math.pi*k/32 for k in range(32)]] for z,r in((.84,.15),(1.02,.09))],ls,False)
    if v=='eve': light('POINT',(3.25,2.25,.95),34,(1,.62,.30),.08)
    if v=='empty':
        for o in CASE+CN: o.hide_render=True
    day=v in('door','empty'); world(col=(.45,.55,.70),strength=.7 if day else .35); light('AREA',(1.6,.4,2.45),14 if day else 7,(.7,.8,1),1.2,(2,3.2,.6)); wlt=light('AREA',(-1.4,2.1,2.4),190 if day else 60,(1,.93,.82) if day else (1,.55,.26),1.0,(2.2,2.9,.4)); 
    door=light('AREA',(2.6,-.6,1.5),0,(1,.88,.68),.9,(2.0,3,.7)); c=cam((1.8,.3,1.5),(1.8,3,1),24,2.8,4)
    def up(u,t):
        if v=='eve': aim(c,lv((2.55,.25,1.45),(2.05,.75,1.30),sm(u)),lv((1.9,3.2,.80),(1.55,3.2,.74),sm(u))); wlt.data.energy=lerp(190,130,u)
        elif v=='door': door.data.energy=150*sm((t-.8)/1.6); wlt.data.energy=170; aim(c,lv((2.9,.2,1.5),(2.6,.6,1.45),sm(u)),lv((1.75,3.2,.75),(1.7,3.2,.75),sm(u)))
        else: door.data.energy=150*(1-sm((t-4.6)/1.4)); wlt.data.energy=170; aim(c,lv((2.35,.75,1.40),(2.8,.2,1.5),sm(u)),lv((1.6,3.2,.70),(1.7,3.2,.8),sm(u)))
        c.data.dof.focus_distance=2.6
    return up
# ---------------------------------------------------------------- the breathing set, on its own
@sc('bag')
def bag(v):
    lib.MURK.update(k=.0001); rb=mat('rub',(.050,.036,.026),.46,bump=[(9,.12),(260,.05)],coat=.12); st=mat('st',(.62,.64,.66),.28,1,bump=[(80,.08)]); br=mat('brs',(.75,.52,.22),.28,1); tn=mat('tin',(.26,.27,.27),.4,.8,bump=[(50,.1)]); fl=mat('tb',(.016,.017,.019),.32,bump=[(12,.1)],coat=.2); lt=emat('breath',(.45,.9,1.0),14); wt=mat('powder',(.72,.72,.70),.9,bump=[(180,.8)])
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6,radius=1); BG=bpy.context.object; me=BG.data
    for q in me.vertices: x,y,z=q.co; k=abs(z)**1.0; w_=1-.10*abs(y)**4; q.co=(x*w_*.155,y*.215,math.copysign(abs(z)**.75,z)*.060*(1+.10*math.sin(y*9+x*4)*(1-abs(x))))
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(rb); BG.location=(0,0,.06); tube('seam',[(.156*math.cos(a)*(1-.10*abs(math.sin(a))**4),.217*math.sin(a),.06) for a in [2*math.pi*i/40 for i in range(41)]],.0035,rb,4)
    for s_ in(1,-1): cyl((-.10,s_*.0,.10),(.10,s_*.0,.10),.006,rb)
    cn=cyl((-.0,.30,.045),(-.0,.47,.045),.045,tn); [cyl((0,y,.045),(0,y+.012,.045),.048,br) for y in(.30,.458)]
    bt=cyl((-.20,-.16,.034),(-.20,.13,.034),.034,st); ball((-.20,-.16,.034),(.034,.03,.034),st); cyl((-.20,.13,.034),(-.20,.17,.034),.013,br); tube('w1',[(-.20,.17,.034),(-.16,.20,.05),(-.10,.13,.09)],.006,rb,14)
    P=[(0,.20,.09),(0,.25,.075),(0,.30,.045),(0,.47,.045),(.02,.53,.06),(.10,.56,.075),(.22,.50,.085),(.30,.36,.085),(.315,.20,.075)]; hose('h',[(0,.47,.045)]+P[4:],.018,rb,.010); cyl((0,.19,.085),(0,.30,.045),.016,rb); mp=[cyl((.315,.20,.075),(.315,.14,.075),.020,br),ball((.315,.118,.075),(.032,.020,.018),rb,4)]
    # cut-away glass tin showing the powder for the 'spent' variant
    cn.hide_render=True; g=bpy.data.materials.new('gls'); g.use_nodes=True; nt=g.node_tree; ou=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; tr=nt.nodes.new('ShaderNodeBsdfTransparent'); gs=nt.nodes.new('ShaderNodeBsdfGlossy'); gs.inputs['Roughness'].default_value=.05; mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.10; nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(gs.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],ou.inputs[0]); cyl((0,.312,.045),(0,.458,.045),.0455,g); pw=cyl((0,.318,.045),(0,.452,.045),.040,wt); pc=wt.node_tree.nodes['Principled BSDF']
    B=[ball((0,0,-1),(.0065,.0065,.0065),lt,2) for _ in range(9)]
    def path(q):
        q%=2; q=q if q<1 else 2-q; f=q*(len(P)-1); i=min(len(P)-2,int(f)); return V(P[i]).lerp(V(P[i+1]),f-i)
    mesh('tb',[(-3,-3,0),(3,-3,0),(3,3,0),(-3,3,0)],[(0,1,2,3)],fl,False); world(col=(.012,.016,.022),strength=.5); light('AREA',(-.5,-.4,.7),11,(1,.90,.76),.22,(0,.15,0)); light('AREA',(.7,.8,.5),9,(.45,.72,1),.35,(0,.2,0)); pl=light('POINT',(0,0,.3),.25,(.4,.85,1),.02); c=cam((0,-.5,.5),(0,.2,.03),45,.7,5.6)
    def up(u,t):
        br_=.5+.5*math.sin(t*2*math.pi/3.6); k=.86+.20*br_; BG.scale=(.96+.05*br_,1,k)
        for i,b in enumerate(B): q=(t/3.6)*2+ -.055*i; b.location=path(q)+V((0,0,.030 if .33<(q%2 if q%2<1 else 2-q%2)*8/8<0 else .024)); s_=.0065*(1-.07*i); b.scale=(s_,)*3
        pl.location=path((t/3.6)*2)+V((0,0,.09)); e=sm(u) if v!='flow' else .05*u; g_=lerp(.72,.10 if v=='gone' else .22,e) if v!='gone' else lerp(.30,.07,e); pc.inputs['Base Color'].default_value=(g_,g_*.98,g_*.94,1)
        if v=='flow': aim(c,lv((-.42,-.42,.62),(.40,-.28,.58),sm(u)),lv((.04,.14,.03),(.08,.24,.04),sm(u)))
        else: aim(c,lv((-.24,.14,.24),(-.12,.17,.20),sm(u)),lv((0,.36,.045),(0,.385,.045),sm(u)))
        c.data.dof.focus_distance=(c.location-V((.03,.30,.05))).length
    return up
@sc('compass')
def compass(v):
    lib.MURK.update(k=.9,top=(.05,.16,.16),mid=(.008,.042,.048),low=(.001,.006,.009)); br=mat('gb',(.30,.31,.32),.30,1,bump=[(90,.15)],var=((.08,.08,.08),14,.4,.65)); fc=mat('gf',(.010,.011,.012),.55); lu=emat('lume',(.42,.92,.38),.75); rd=emat('red',(1,.05,.02),.8); rb=mat('rsl',(.012,.013,.015),.34,bump=[(16,.35),(500,.05)],coat=.15)
    ring=lambda r0,r1,z0,z1,m,n=128: loft('ring',[[(r*math.cos(t),r*math.sin(t),z) for t in [2*math.pi*k/n for k in range(n)]] for r,z in((r1,z0),(r1*1.01,(z0+z1)/2),(r1*.985,z1),((r0+r1)/2,z1+.0012),(r0,z1),(r0*.985,z0+.004))],m,False)
    ring(.0295,.0345,-.012,.006,br); mesh('face',[(.0297*math.cos(2*math.pi*k/96),.0297*math.sin(2*math.pi*k/96),0) for k in range(96)],[tuple(range(96))],fc,False)
    for d in range(0,360,10): a=math.radians(90-d); L=.0042 if d%90==0 else .0024 if d%30==0 else .0014; box((.0265*math.cos(a),.0265*math.sin(a),.0003),(L,.0008 if d%30==0 else .0004,.0004),lu,a,0)
    for d,s_ in((0,'N'),(90,'E'),(180,'S'),(270,'W')): a=math.radians(90-d); txt(s_,(.0192*math.cos(a),.0192*math.sin(a),.0004),.0072,rd if s_=='N' else lu,'LiberationSans-Bold.ttf',align='CENTER')
    nd=link(bpy.data.objects.new('nd',None)); a=mesh('n1',[(-.0016,0,.0022),(.0016,0,.0022),(0,.0205,.0022)],[(0,1,2)],rd,False); b=mesh('n2',[(-.0016,0,.0022),(.0016,0,.0022),(0,-.0205,.0022)],[(0,2,1)],lu,False); a.parent=nd; b.parent=nd; bpy.ops.mesh.primitive_cylinder_add(radius=.0022,depth=.003,location=(0,0,.0025)); bpy.context.object.data.materials.append(br)
    S=[]
    for i in range(120): x=-.22+.40*i/119; r=.040+.010*max(0,-x)*3+.0016*math.sin(x*210)+.0012*math.sin(x*95+1); S.append([(x,r*1.12*math.cos(t)+.0008*math.sin(3*t+x*120),-.050+r*math.sin(t)+.0008*math.sin(5*t+x*160)) for t in [2*math.pi*k/64 for k in range(64)]])
    loft('sleeve',S,rb); refog(); murk_world(.5); light('AREA',(-.42,.22,.30),1.9,(.6,1,.95),.10,(0,0,0)); light('AREA',(.35,.1,.12),.35,(1,.8,.55),.05,(0,0,0)); fl=light('AREA',(.02,-.25,.30),.5,(.8,1,.95),.05,(0,0,0)); mo=motes(260,(0,0,.08),(.30,.16,.07),a=.0002,b=.0007,e=.4); c=cam((0,-.1,.1),(0,0,0),60,.12,5.6)
    def up(u,t):
        mo.location=(-.10+.05*t,0,0); lost_=v=='lost'; nd.rotation_euler=(0,0,math.radians((26+5*math.sin(t*1.3)+2*math.sin(t*3.1)) if not lost_ else (26+70*t*sm(t/3)*.55+14*math.sin(t*1.7)))); sh=V((.0009*math.sin(t*3.1),.0009*math.sin(t*2.3+1),.0007*math.sin(t*4.1)))*(1 if not lost_ else 2.2); a=lv((-.050,-.108,.128),(.012,-.076,.104),sm(u))+sh if not lost_ else lv((.010,-.080,.108),(.030,-.055,.092),sm(u))+sh; aim(c,a,lv((-.008,.002,0),(.003,.003,0),sm(u))+sh*.5,roll=math.radians(lerp(-8,3,sm(u)) if not lost_ else lerp(3,34,sm(u)))); d=(a-V((.004,.006,0))).length; c.data.dof.focus_distance=d*(1 if not lost_ else lerp(1,.74,sm((t-2)/4))); fl.data.energy=.45
    return up
# ---------------------------------------------------------------- him
@sc('dface')
def dface(v):
    if v in('surf','pop'): return surfface(v)
    lib.MURK.update(k=.46 if v!='drift' else .62,top=(.040,.135,.138),mid=(.008,.042,.048),low=(.001,.007,.010)); dv=Diver(); refog(); murk_world(.45); light('AREA',(.4,-1.2,3.2),130,(.55,1,.95),1.0,(0,-.4,0)); light('AREA',(-1.8,.4,.7),26,(.35,.85,1),.6,(0,0,.1)); k3=light('AREA',(.75,-2.3,.55),20,(.85,.95,.9),.35,(0,-.75,.1)); motes(500,(0,-1.0,.1),(1.2,1.2,.7)); c=cam((0,-3,0),(0,0,0),50,1.2,2.0)
    def up(u,t):
        dv.swim(t,.8 if v=='come' else .15,'trail',-74,.5); y=lerp(1.2,.12,1-(1-u)**1.7) if v=='come' else 0; rl=0 if v=='come' else 14*math.sin(t*.5)*sm(t/2); dv.apply((0,y,-.02+.03*math.sin(t*1.7)-(0 if v=='come' else .02*t)),(78,rl,0 if v=='come' else 6*math.sin(t*.4))); h=dv.world('head',True); fc=h.lerp(dv.world('head'),.62); a=lv((.42,-1.60,-.06),(.20,fc.y-.62,fc.z-.03),sm(u)) if v=='come' else V((lerp(.30,.12,sm(u)),fc.y-.62,fc.z-.02)); aim(c,a,fc+V((-.05,0,0)),roll=0 if v=='come' else math.radians(lerp(0,16,sm(u)))); d=(fc-a).length-.075; c.data.dof.focus_distance=d if v=='come' else d*(1+.55*sm((t-2.5)/3)*(.5+.5*math.sin(t*1.4))); 
        if v=='drift': k3.data.energy=lerp(20,5,sm(u))
    return up
def surfface(v):
    lib.MURK.update(DAWN,k=.03,top=(.15,.18,.21),mid=(.12,.145,.165)); dv=Diver(); bt=boat(); s,us=sea(col=(.004,.010,.012),scale=1.6); rp=ripple(s.data.materials[0]); refog(); murk_world(1.1); bt.location=(-2.4,3.4,0); bt.rotation_euler=(0,0,math.radians(12)); light('AREA',(-2.5,-1,3.2),160,(.75,.88,1),1.4,(0,-.1,.2)); light('AREA',(2.0,1.0,1.2),60,(1,.72,.45),.5,(0,0,.2)); light('AREA',(.75,-1.9,.75),9,(.8,.9,1),.3,(0,-.1,.1)); c=cam((0,-1,0),(0,0,0),50,1.3,2.2)
    def up(u,t):
        us(t); rp(t,.6 if v=='pop' else -9); dv.reset(); P=2*math.pi/1.25; b=math.sin(t*P)
        [(dv.point('upperarm01.'+k_,(q*.7,-.5,-.40)),dv.point('lowerarm01.'+k_,(q*.15,-.95,-.02+.08*math.sin(t*2+q)))) for k_,q in(('L',1),('R',-1))]; z=-1.49+.020*b+.015*math.sin(t*1.3)
        if v=='pop': z=lerp(-2.1,-1.46,1-(1-min(1,max(0,t-.5)/.45))**2)+.05*math.exp(-max(0,t-.95)*3)*math.sin(max(0,t-.95)*9)+.02*b*sm(t-1)
        dv.x('head',6+7*b*.5-6*math.sin(t*.6)); dv.x('neck01',3+3*b); dv.apply((0,0,z),(6,3*math.sin(t*1.1),-10+14*math.sin(t*.4)),(0,0,0)); a=lv((.62,-1.75,.30),(.34,-1.35,.16),sm(u)) if v=='surf' else lv((-.7,-2.0,.35),(-.45,-1.55,.22),sm(u)); aim(c,a,(-.03,0,.10)); c.data.dof.focus_distance=(V((0,-.1,.1))-a).length
    return up
@sc('depth')
def depth(v):
    lib.MURK.update(k=.17,top=(.035,.12,.125),mid=(.006,.034,.040),low=(.0006,.0045,.007),z0=-.6,z1=.8); dv=Diver(); refog(); murk_world(.5); ku=light('AREA',(.3,-.8,5),260,(.6,1,.95),1.2,(0,0,0)); kf=light('AREA',(-2.2,-1.6,.8),30,(.4,.85,1),.8,(0,0,0)); w=surface(200,bright=2.2); SF=bpy.data.objects['surface']; motes(700,(0,0,-2),(3,3,5),a=.0015,b=.006); c=cam((0,-5,0),(0,0,0),34)
    def up(u,t):
        w.default_value=t*.3; dv.swim(t,.35,'trail',10,.45); z=-1.0*t*.95; dv.apply((.1*math.sin(t*.6),0,z),(4*math.sin(t*.7),5*math.sin(t*.5),lerp(-20,25,u))); SF.location.z=3.2; ku.location=(.3,-.8,z+5); kf.location=(-2.2,-1.6,z+.8); ku.data.energy=lerp(260,30,sm(u)); kf.data.energy=lerp(30,8,sm(u)); aim(c,(lerp(1.4,.9,u),-4.4,z+lerp(-.9,1.3,sm(u))),(0,0,z-.1))
    return up
@sc('float')
def float_(v):
    lib.MURK.update(DAWN,k=.012); dv=Diver(); s,us=sea(col=(.003,.012,.015),rough=.05,scale=1.3); rp=ripple(s.data.materials[0]); st=mat('steel',(.11,.12,.125),.5,bump=[(1.6,.25),(14,.12)]); 
    for sx in(-1,1):
        o=loft('stern',[[(sx*(7.5+k)*1+ (0),y,z) for y,z in((-60,-.5),(-60,5),(18-1.5*k,5),(20-1.5*k,2.5),(18-2*k,-.5))] for k in(0,12)],st)
    refog(); murk_world(1.0); light('AREA',(-6,-10,9),1800,(.78,.9,1),4,(0,0,0)).visible_glossy=False; light('AREA',(8,30,40),30000,(.78,.9,1),25,(0,0,0)).visible_glossy=False; c=cam((0,0,20),(0,0,0),35)
    def up(u,t):
        us(t); rp(t,-20); dv.reset(); k=.12*math.sin(t*.8)
        for sd,sx in(('L',1),('R',-1)):
            dv.point('upperarm01.'+sd,(sx*.90,.10+.5*k*(sx>0),-.25)); dv.point('lowerarm01.'+sd,(sx*.80,.05+k*(sx>0),-.45)); dv.x('upperleg01.'+sd,-4+5*math.sin(t*.9+sx)); dv.x('lowerleg01.'+sd,10); dv.x('foot.'+sd,35)
        dv.apply((.12*math.sin(t*.4),.03*t,-.085+.03*math.sin(t*1.2)),(-88+2*math.sin(t*1.1),4*math.sin(t*.9),lerp(8,-6,u)),(0,0,1.0))
        if v=='high': aim(c,lv((.5,-3,24),(.2,-1.2,11),sm(u)),(0,.1,0),roll=math.radians(lerp(-10,4,u)))
        else: aim(c,lv((2.4,-2.6,1.5),(1.5,-2.0,2.4),sm(u)),lv((.1,.25,0),(0,.3,0),sm(u)))
    return up
@sc('sailb')
def sailb(v):
    "from behind and above three men at the rail, down to the water between two ships"
    lib.MURK.update(DAWN,k=.022,top=(.20,.235,.27),mid=(.13,.155,.18),low=(.035,.046,.058)); st=mat('steel',(.11,.12,.125),.5,bump=[(1.6,.25),(14,.12)],var=((.055,.045,.038),1.1,.50,.74)); dk=mat('dk',(.05,.055,.058),.55); box((0,2.6,3.05),(32,6.6,.12),dk); box((0,-.74,3.14),(32,.08,.12),st); box((0,-.72,1.4),(32,.1,3.4),st)
    for h in(3.55,3.95,4.32): tube('rail',[(-16,-.68,h),(0,-.68,h-.012),(16,-.68,h)],.017 if h<4.3 else .026,st)
    for i in range(-8,9): tube('post',[(i*1.9+.95,-.68,3.1),(i*1.9+.95,-.68,4.33)],.024,st)
    for x,y,a in((-1.45,-.22,10),(-.45,-.25,-4),(1.25,-.18,-20)): m,rg=man(); m.location=(x,y,3.11); m.rotation_euler=(math.radians(10),0,math.radians(a))
    e=group(append('ship.blend')); e.scale=(.6,)*3; e.location=(20,-34,0); dv=Diver(); s,us=sea(col=(.004,.010,.012),scale=1.5); refog(); murk_world(1.0); light('AREA',(-6,-20,14),2600,(.78,.9,1),6,(0,0,3)).visible_glossy=False; c=cam((0,3,5),(0,-6,0),30,3.4,3.5)
    def up(u,t):
        us(t); dv.reset()
        for sd,sx in(('L',1),('R',-1)): dv.point('upperarm01.'+sd,(sx*.95,-.15,.05)); dv.point('lowerarm01.'+sd,(sx*.85,-.25,.35))
        dv.apply((.35,-11.5,-.09+.03*math.sin(t)),(-88,3*math.sin(t),60),(0,0,1.0)); a=lv((.75,2.9,5.55),(.55,1.55,5.25),sm(u)); aim(c,a,lv((.1,-8,1.2),(.3,-11,.1),sm(u))); c.data.dof.focus_distance=lerp(2.4,13,sm((t-2)/2.2))
    return up
def extra(base,fn):
    def b(v):
        up0=S[base][1](); c=bpy.context.scene.camera
        def up(u,t): up0(u,t,0); fn(c,u,t,v)
        return up
    return b
def _prop(c,u,t,v):
    if v=='b': aim(c,lv((-87.6,-9.4,-6.6),(-88.4,-6.9,-3.6),sm(u)),lv((-91.4,-4.9,-4.6),(-91.8,-5.2,-4.6),sm(u)))
    else: aim(c,lv((-95.0,-8.0,-4.35),(-94.2,-8.1,-4.75),sm(u)),lv((-92.2,-6.3,-4.9),(-91.8,-6.0,-4.8),sm(u)))
def _under(c,u,t,v): p=V((lerp(-1.5,3.2,u),-15.5,-8.6)); aim(c,p+lv((-4.6,-1.7,1.0),(-3.3,-1.2,.55),sm(u)),p+V((3.0,1.2,-.1)))
Z['propx']=extra('prop',_prop); Z['underx']=extra('under',_under)
Z['hand']=extra('hand',lambda c,u,t,v:None); Z['gauge']=extra('gauge',lambda c,u,t,v:None)
def run():
    a=sys.argv; name,v=(a[2] if a[1]=='still' else a[1]).split('-'); clear(); up=Z[name](v)
    if a[1]=='still':
        sec=float(a[3]); us_=[float(x) for x in a[4].split(',')]; setup(int(a[5]) if len(a)>5 else 800,(int(a[5]) if len(a)>5 else 800)*9//16,int(a[6]) if len(a)>6 else 12); os.makedirs(R+'/st2',exist_ok=True)
        for u in us_: up(u,u*sec); bpy.context.scene.render.filepath=f'{R}/st2/{name}-{v}_{u:.2f}.png'; bpy.ops.render.render(write_still=True)
    else:
        sec,A,B,out,spp,w=float(a[2]),int(a[3]),int(a[4]),a[5],int(a[6]),int(a[7]); setup(w,w*9//16,spp); import time
        n=int(round(sec*12))
        for f in range(A,B): t=time.time(); up(min(1,f/max(1,n-1)),f/12); bpy.context.scene.cycles.seed=f; bpy.context.scene.render.filepath=f'{out}/{name}-{v}_{f:04d}.png'; bpy.ops.render.render(write_still=True); print('RT',f,round(time.time()-t,1),flush=True)
if __name__=='__main__': run()
