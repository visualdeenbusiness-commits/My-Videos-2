from rig import *
import lib, os
S={}
def shot(name,sec):
    def d(f): S[name]=(sec,f); return f
    return d
@shot('under',7)      # tiny man, colossal hull, seen from the deep
def under():
    lib.MURK.update(k=.021,top=(.030,.115,.115),mid=(.006,.034,.040),low=(.0008,.006,.009),gain=1)
    append('ship.blend',skip=('l','c')); dv=Diver(); refog(); murk_world(.5)
    light('SUN',(0,0,50),.9,(.6,1,.95),.3,(6,3,0)); w=surface(500,bright=1.25); sh=shafts(16,((-20,40),(-34,-12)),-.05,22,power=.35,w=(.5,2.2)); motes(700,(2,-20,-12),(9,7,6),a=.004,b=.013); c=cam((0,0,0),(0,1,0),24)
    def up(u,t,f):
        dv.swim(t,1,'trail',-30); p=V((lerp(-1.5,3.2,u),-15.5,-8.6)); dv.apply(p,(90,0,90)); w.default_value=t*.35
        a=lv((9.5,-25,-20.5),(6.5,-24,-19),sm(u)); aim(c,a,lv((-1,-9,-5),(.5,-9.5,-5.5),u)); sh(t,a)
    return up
@shot('face',6)      # he comes out of the murk toward us
def face():
    lib.MURK.update(k=.46,top=(.040,.135,.138),mid=(.008,.042,.048),low=(.001,.007,.010))
    dv=Diver(); refog(); murk_world(.45); light('AREA',(.4,-1.2,3.2),130,(.55,1,.95),1.0,(0,-.4,0)); light('AREA',(-1.8,.4,.7),26,(.35,.85,1),.6,(0,0,.1)); light('AREA',(.75,-2.3,.55),20,(.85,.95,.9),.35,(0,-.75,.1)); motes(500,(0,-1.2,.1),(1.2,1.2,.7)); c=cam((0,-3,0),(0,0,0),50,1.2,2.0)
    def up(u,t,f):
        dv.swim(t,.8,'trail',-74,.5); y=lerp(1.5,.12,1-(1-u)**1.7); dv.apply((lerp(.15,0,u),y,-.02+.03*math.sin(t*1.7)),(78,4*math.sin(t*1.1),0)); h=dv.world('head',True); fc=h.lerp(dv.world('head'),.62); a=lv((.42,-1.70,-.06),(.20,fc.y-.62,fc.z-.03),sm(u)); aim(c,a,fc+V((-.09,0,.0))); c.data.dof.focus_distance=(fc-V(a)).length-.075
    return up
@shot('prop',8)
def prop():
    lib.MURK.update(k=.062,top=(.030,.110,.112),mid=(.005,.030,.036),low=(.0006,.004,.0065))
    append('ship.blend',skip=('l','c')); dv=Diver(); refog(); murk_world(.45)
    light('AREA',(-93.6,-10.5,-1.6),1500,(.60,1,.93),2.2,(-91,-4.6,-4.6)); light('AREA',(-88,-6.5,-8.8),700,(.45,.85,1),1.6,(-91,-4.6,-4.4)); light('AREA',(-97.5,-7.2,-9.5),260,(1,.78,.5),1.2,(-91,-4.6,-5)); light('AREA',(-90,-4.6,-.4),500,(.6,1,.95),2.5,(-91,-4.6,-5))
    for o in bpy.data.objects:
        if o.name.startswith('port'): o.hide_render=True
    motes(800,(-95.5,-8.5,-5),(4,4,3),a=.002,b=.006); c=cam((0,0,0),(1,0,0),26)
    def up(u,t,f):
        dv.swim(t,lerp(.9,.25,u),'reach',-48,.42); p=lv((-95.4,-9.35,-5.9),(-93.1,-7.35,-5.0),1-(1-u)**1.8); dv.apply(p,(74,0,146)); aim(c,lv((-99.6,-9.6,-7.3),(-96.9,-8.6,-6.7),sm(u)),lv((-92.6,-5.6,-4.4),(-91.4,-5.0,-4.3),sm(u)))
    return up
DAWN=dict(k=.012,top=(.115,.145,.175),mid=(.105,.128,.150),low=(.060,.078,.095),z0=-.25,z1=.55,gain=1)
def ripple(m):
    "rings spreading from the spot where he goes under"
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; g=nt.nodes.new('ShaderNodeNewGeometry'); vl=nt.nodes.new('ShaderNodeVectorMath'); vl.operation='LENGTH'; nt.links.new(g.outputs['Position'],vl.inputs[0]); d=vl.outputs['Value']; ph=nt.nodes.new('ShaderNodeValue'); am=nt.nodes.new('ShaderNodeValue'); w=math_(nt,'SINE',math_(nt,'SUBTRACT',math_(nt,'MULTIPLY',d,24.0),ph.outputs[0])); h=math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',w,math_(nt,'EXPONENT',math_(nt,'MULTIPLY',d,-1.3))),am.outputs[0]); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=.02; nt.links.new(h,bp.inputs['Height']); nt.links.new(b.inputs['Normal'].links[0].from_socket,bp.inputs['Normal']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    def u(t,t0): ph.outputs[0].default_value=t*9; am.outputs[0].default_value=.22+1.0*sm((t-t0+1.2)/1.0)*math.exp(-max(0,t-t0)*.35)
    return u
def txt(s_,loc,size,m,font='LiberationMono-Bold.ttf',rot=(0,0,0),align='LEFT'):
    cu=bpy.data.curves.new('t','FONT'); cu.body=s_; cu.size=size; cu.font=bpy.data.fonts.load(f'{R}/tex/{font}',check_existing=True); cu.align_x=align; cu.align_y='CENTER'; cu.materials.append(m); o=link(bpy.data.objects.new('t',cu)); o.location=loc; o.rotation_euler=rot; return o
def box(c,s_,m,rot=0,bev=.004):
    x,y,z=[a/2 for a in s_]; o=mesh('box',[(i*x,j*y,k*z) for i in(-1,1) for j in(-1,1) for k in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False); o.location=c; o.rotation_euler=(0,0,rot)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3
    return o
def loft(name,secs,m,cap=True):
    n=len(secs[0]); vs=[v for q in secs for v in q]; fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(secs)-1) for j in range(n)]
    if cap: fs+=[tuple(range(n))[::-1],tuple(range((len(secs)-1)*n,len(secs)*n))]
    return mesh(name,vs,fs,m)
def man(seat=False,torch=False):
    "sailor in a duffel coat and cap, seen mostly in silhouette"
    e=bpy.data.objects.new('man',None); link(e); obs=append('body.blend',('rig','face','hands','eye_l','eye_r','suit')); suit=[o for o in obs if o.name.startswith('suit')][0]; rig=[o for o in obs if o.type=='ARMATURE'][0]; P=[]
    for b,d in (('upperarm01.L',(.25,-.1,-.95)),('upperarm01.R',(-.25,-.15,-.95)),('lowerarm01.L',(-.05,-.45,-.85)),('lowerarm01.R',(.0,-.9 if torch else -.45,-.15 if torch else -.85))):
        pb=rig.pose.bones[b]; pb.rotation_mode='QUATERNION'; bn=rig.data.bones[b]; d0=(bn.tail_local-bn.head_local).normalized(); pr=rig.pose.bones[b.replace('lower','upper')]; Q=Quaternion(); 
        if 'lower' in b: B=rig.data.bones[pr.name].matrix_local.to_quaternion(); Q=B@pr.rotation_quaternion@B.inverted()
        t=Q.inverted()@V(d).normalized(); B=bn.matrix_local.to_quaternion(); pb.rotation_quaternion=B.inverted()@d0.rotation_difference(t)@B
    coat=mat('coat',(.020,.021,.024),.9,bump=[(60,.3)]); suit.data.materials.clear(); suit.data.materials.append(coat)
    def el(z,a,b,y=0,amp=.0): return [(a*(1+amp*math.sin(7*t+z*9))*math.cos(t),y+b*(1+amp*math.sin(7*t+z*9))*math.sin(t),z) for t in [2*math.pi*k/36 for k in range(36)]]
    c=loft('coat',[el(.62,.27,.21,.0,.06),el(.80,.255,.20,0,.05),el(1.0,.235,.18,0,.03),el(1.15,.225,.17),el(1.30,.235,.165),el(1.40,.215,.14),el(1.46,.13,.11,-.01),el(1.52,.095,.095,-.02),el(1.55,.085,.09,-.02)],coat); 
    cap=loft('cap',[el(1.665,.092,.108,-.045),el(1.70,.098,.115,-.045),el(1.715,.135,.150,-.05),el(1.735,.125,.14,-.05),el(1.745,.03,.03,-.05)],mat('cap',(.55,.55,.55) if torch else (.02,.02,.025),.7))
    pk=loft('peak',[[(.09*math.cos(t),-.10-.075*math.sin(t),z-.02*math.sin(t)) for t in [math.pi*k/16 for k in range(17)]] for z in (1.672,1.678)],mat('peak',(.01,.01,.012),.25))
    for sd in ('L','R'):
        a=rig.matrix_world@rig.pose.bones['upperarm01.'+sd].head; bpy.context.view_layer.update(); a=rig.pose.bones['upperarm01.'+sd].head; b=rig.pose.bones['lowerarm01.'+sd].head; w=rig.pose.bones['wrist.'+sd].head; tube('slv',[a,a.lerp(b,.5),b,b.lerp(w,.5),b.lerp(w,.95)],.062,coat).parent=e
    for o in [c,cap,pk]+list(obs):
        if o.parent is None: o.parent=e
    return e,rig
def boat():
    "navy launch, 9 m, bow toward +x"
    e=link(bpy.data.objects.new('boat',None)); hu=mat('bhull',(.03,.038,.045),.35,bump=[(3,.15)],coat=.3); wd=mat('deck',(.10,.075,.05),.6,bump=[(40,.3)]); wh=mat('cab',(.16,.17,.17),.4,bump=[(12,.1)]); gl=mat('cwin',(.01,.012,.015),.05); L=[]
    S=[]
    for i in range(19):
        u=i/18; x=-4.5+9*u; b=1.25*(1-max(0,(u-.55)/.45)**2.2)*(.86+.14*min(1,u/.2)); sh=.85+.45*max(0,u-.3)**1.6; b=max(b,.03); S.append([(x+.35*max(0,u-.8)*z*2,y*b,z) for y,z in ((0,-.45),(.75,-.25),(.97,.1),(1,sh),(1.03,sh+.05),(.90,sh+.05),(.90,sh-.15),(-.90,sh-.15),(-.90,sh+.05),(-1.03,sh+.05),(-1,sh),(-.97,.1),(-.75,-.25))])
    L.append(loft('hull',S,hu)); L.append(box((-.3,0,.72),(7,2.0,.05),wd))
    L.append(box((.9,0,1.42),(1.9,1.55,1.35),wh,bev=.06)); L.append(box((.9,0,2.13),(2.2,1.75,.07),wh,bev=.03))
    for y in (-.79,.79):
        for x in (.45,1.25): L.append(box((x,y,1.72),(.55,.02,.42),gl))
    for y in (-.4,.4): L.append(box((1.86,y,1.72),(.02,.6,.42),gl)); L.append(box((-.06,y,1.72),(.02,.5,.42),gl))
    L.append(tube('mast',[(.3,0,2.1),(.3,0,3.6)],.03,wh)); L.append(tube('stay',[(.3,0,3.5),(4.2,0,1.4)],.008,wh)); L.append(tube('stay',[(.3,0,3.5),(-4.2,0,1.0)],.008,wh))
    lm=mat('lamp',(1,.6,.25),.4); b=lm.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.55,.2,1); b.inputs['Emission Strength'].default_value=30; bpy.ops.mesh.primitive_uv_sphere_add(radius=.05,location=(.3,0,3.62)); l=bpy.context.object; l.data.materials.append(lm); L.append(l); q=light('POINT',(.3,0,3.75),60,(1,.6,.28),.1); L.append(q); q=light('POINT',(.9,0,1.75),18,(1,.62,.3),.1); L.append(q)
    for x in (-3,-1,2.4): L.append(tube('fend',[(x,-1.32,.75),(x,-1.36,.2)],.09,mat('rub',(.01,.01,.01),.8)))
    for o in L: o.parent=e
    return e
def sea(col=(.006,.012,.016),rough=.07,size=900,scale=1.0):
    m,u=seamat(col,rough,scale); o=mesh('sea',[(-size,-size,0),(size,-size,0),(size,size,0),(-size,size,0)],[(0,1,2,3)],m,False); return o,u
@shot('dawn',8.5)
def dawn():
    lib.MURK.update(DAWN); append('ship.blend'); bt=boat(); bt.location=(56,-92,0); bt.rotation_euler=(0,0,math.radians(24)); m1,_=man(); m2,_=man(torch=True)
    for m,p,r in ((m1,(-1.6,.35,.75),200),(m2,(-3.0,-.3,.75),165)): m.parent=bt; m.location=p; m.rotation_euler=(0,0,math.radians(r))
    s,us=sea(); refog(); murk_world(1.1); light('AREA',(20,60,120),60000,(.75,.88,1),80,(40,-40,0)); c=cam((0,0,1),(0,1,0),35,38,8)
    def up(u,t,f):
        us(t); bt.location=(56-1.2*u,-92,.05*math.sin(t*1.1)); bt.rotation_euler=(math.radians(2.2*math.sin(t*.9)),math.radians(1.1*math.sin(t*1.3+1)),math.radians(24)); aim(c,lv((47,-112,1.15),(50.5,-108,1.7),sm(u)),lv((57,-60,7.5),(60,-55,9.5),sm(u)))
    return up
@shot('bow',6)
def bow():
    lib.MURK.update(DAWN,k=.0135); append('ship.blend'); s,us=sea(); refog(); murk_world(1.0); light('AREA',(150,-90,90),110000,(.78,.9,1),50,(90,0,5)); c=cam((0,0,1),(0,1,0),24)
    def up(u,t,f): us(t); aim(c,lv((128,-15,.9),(118.5,-11.5,1.2),sm(u)),lv((99,-1,8.0),(98,-1,9.5),sm(u)))
    return up
@shot('sink',14)
def sink():
    lib.MURK.update(DAWN,k=.03,top=(.15,.18,.21),mid=(.12,.145,.165)); dv=Diver(); bt=boat(); s,us=sea(col=(.004,.010,.012),scale=1.6); rp=ripple(s.data.materials[0]); refog(); murk_world(1.1); bt.location=(-2.4,3.6,0); bt.rotation_euler=(0,0,math.radians(12)); light('AREA',(-2.5,-1,3.2),160,(.75,.88,1),1.4,(0,-.1,.2)); light('AREA',(2.0,1.4,1.2),60,(1,.72,.45),.5,(0,0,.2)); light('AREA',(.75,-1.9,.75),9,(.8,.9,1),.3,(0,-.1,.1)); c=cam((0,-1,0),(0,0,0),55,1.3,2.2)
    def up(u,t,f):
        us(t); rp(t,10.9); dv.reset(); 
        for sd,sx in (('L',1),('R',-1)): dv.point('upperarm01.'+sd,(sx*.7,-.5,-.35)); dv.point('lowerarm01.'+sd,(sx*.15,-.95,.05+.1*math.sin(t*2+sx)))
        d=max(0,t-9.3); br=math.sin(t*2*math.pi/2.1)*(1 if t<9 else 0); z=-1.503+.018*math.sin(t*1.3)+.008*br-.17*d**1.7
        dv.x('head',-6+5*math.sin(t*.8)); dv.x('neck01',-4); dv.apply((0,0,z),(4+3*math.sin(t*.7),2.5*math.sin(t*1.2),-14+8*math.sin(t*.35)),(0,0,0)); bt.location.z=.05*math.sin(t*1.1); a=lv((.42,-1.66,.20),(.32,-1.46,.17),sm(u)); aim(c,a,lv((-.05,0,.085),(-.03,0,.075),sm(u)))
        c.data.dof.focus_distance=1.35
    return up
def dial():
    "luminous wrist depth gauge in feet, lying in the xy plane, 0 at lower left"
    br=mat('gb',(.42,.30,.12),.28,1,bump=[(90,.15)],var=((.10,.09,.05),14,.4,.65)); fc=mat('gf',(.012,.013,.014),.55,bump=[(200,.05)]); lu=mat('lume',(.55,.75,.42),.6); q=lu.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(.45,.95,.40,1); q.inputs['Emission Strength'].default_value=.55; rd=mat('red',(.55,.02,.012),.5); q=rd.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(1,.05,.02,1); q.inputs['Emission Strength'].default_value=.5
    def ring(r0,r1,z0,z1,m,n=128): return loft('ring',[[(r*math.cos(t),r*math.sin(t),z) for t in [2*math.pi*k/n for k in range(n)]] for r,z in ((r1,z0),(r1*1.01,(z0+z1)/2),(r1*.985,z1),((r0+r1)/2,z1+.0012),(r0,z1),(r0*.985,z0+.004))],m,False)
    ring(.0295,.0345,-.012,.006,br)
    for i in range(48): t=2*math.pi*i/48; o=box((.0350*math.cos(t),.0350*math.sin(t),0),(.0016,.0022,.010),br,t,.0004)
    mesh('face',[(.0297*math.cos(2*math.pi*k/96),.0297*math.sin(2*math.pi*k/96),0) for k in range(96)],[tuple(range(96))],fc,False)
    A=lambda ft: math.radians(225-270*ft/60)
    for ft in range(0,61,2):
        a=A(ft); L=.0042 if ft%10==0 else .0022; w=.0009 if ft%10==0 else .0005; o=box((.0265*math.cos(a),.0265*math.sin(a),.0003),(L,w,.0004),rd if ft>33 else lu,a,0)
    arc=[A(33+27*k/40) for k in range(41)]; mesh('arc',[(r*math.cos(a),r*math.sin(a),.0004) for a in arc for r in (.0283,.0292)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(40)],rd,False)
    for ft in range(0,61,10): a=A(ft); txt(str(ft),(.0200*math.cos(a),.0200*math.sin(a),.0004),.0058,rd if ft>33 else lu,'LiberationSans-Bold.ttf',align='CENTER')
    txt('DEPTH',(0,-.0085,.0004),.0030,lu,'LiberationSans-Bold.ttf',align='CENTER'); txt('FEET',(0,-.0125,.0004),.0026,lu,'LiberationSans-Bold.ttf',align='CENTER')
    nd=mesh('needle',[(-.006,-.0011,.002),(-.006,.0011,.002),(.0225,0,.002),(-.006,-.0011,.0026),(-.006,.0011,.0026),(.0225,0,.0026)],[(3,5,4),(0,1,2),(0,2,5,3),(1,4,5,2)],lu,False); bpy.ops.mesh.primitive_cylinder_add(radius=.0022,depth=.003,location=(0,0,.0025)); bpy.context.object.data.materials.append(br)
    g=bpy.data.materials.new('gg'); g.use_nodes=True; nt=g.node_tree; b=nt.nodes['Principled BSDF']; o=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; tr=nt.nodes.new('ShaderNodeBsdfTransparent'); gs=nt.nodes.new('ShaderNodeBsdfGlossy'); gs.inputs['Roughness'].default_value=.03; mx=nt.nodes.new('ShaderNodeMixShader'); fr=nt.nodes.new('ShaderNodeFresnel'); nt.links.new(fr.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(gs.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
    n=96; dm=loft('glass',[[(.0296*c_*math.cos(2*math.pi*k/n),.0296*c_*math.sin(2*math.pi*k/n),.0052+.0032*(1-c_*c_)) for k in range(n)] for c_ in (1,.85,.7,.5,.3,.1,.01)],g,False)
    return nd,A
@shot('gauge',8)
def gauge():
    lib.MURK.update(k=.9,top=(.05,.16,.16),mid=(.008,.042,.048),low=(.001,.006,.009)); nd,A=dial(); rb=mat('rsl',(.012,.013,.015),.34,bump=[(16,.35),(500,.05)],coat=.15); st=mat('rst',(.02,.02,.02),.6,bump=[(300,.2)])
    S=[]; rng=random.Random(4)
    for i in range(120):
        x=-.22+.40*i/119; r=.040+.010*max(0,-x)*3+.0016*math.sin(x*210)+.0012*math.sin(x*95+1); S.append([(x,r*1.12*math.cos(t)+.0008*math.sin(3*t+x*120),-.050+r*math.sin(t)+.0008*math.sin(5*t+x*160)) for t in [2*math.pi*k/64 for k in range(64)]])
    loft('sleeve',S,rb)
    for dx in (0,): loft('strap',[[(x,.0475*1.12*math.cos(t),-.050+.0445*math.sin(t)) for t in [2*math.pi*k/64 for k in range(64)]] for x in (-.0135,-.0130,.0130,.0135)],st,False)
    refog(); murk_world(.5); light('AREA',(-.42,.22,.30),1.9,(.6,1,.95),.10,(0,0,0)); light('AREA',(.35,.1,.12),.35,(1,.8,.55),.05,(0,0,0)); fl=light('AREA',(.02,-.25,.30),.5,(.8,1,.95),.05,(0,0,0)); motes(160,(0,0,.08),(.16,.16,.07),a=.0002,b=.0006,e=.3); c=cam((0,-.1,.1),(0,0,0),60,.12,5.6)
    def up(u,t,f):
        ft=lerp(19,31.5,sm(min(1,t/4.6)))+ (max(0,t-4.6)**1.1)*2.1+.35*math.sin(t*5.1)*math.exp(-((t*1.3)%1)*2); nd.rotation_euler=(0,0,A(ft)); fl.data.energy=.45+.15*math.sin(t*2.3)
        sh=V((.0009*math.sin(t*3.1),.0009*math.sin(t*2.3+1),.0007*math.sin(t*4.1))); a=lv((-.050,-.108,.128),(.012,-.066,.096),sm(u))+sh; aim(c,a,lv((-.012,.002,0),(.007,.004,0),sm(u))+sh*.5,roll=math.radians(lerp(-8,3,sm(u)))); c.data.dof.focus_distance=(a-V((.004,.006,0))).length
    return up
TW=80
@shot('hand',7)
def hand():
    lib.MURK.update(k=.40,top=(.07,.22,.21),mid=(.010,.050,.055),low=(.001,.007,.010)); dv=Diver(); W=-.98
    hm=mat('plate',(.115,.026,.016),.62,bump=[(2.2,.5),(18,.35),(90,.25)],var=((.030,.050,.022),2.3,.44,.60),spec=.3); g=[]; nx,nz=60,36
    vs=[(-2.4+4.8*i/nx,W+.006*math.sin(i*.31)+.004*math.sin(j*.4),-.9+3.2*j/nz) for j in range(nz+1) for i in range(nx+1)]; mesh('plate',vs,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)],hm)
    rng=random.Random(5); pts=[]; wy=lambda x,z:W+.006*math.sin((x+2.4)*nx/4.8*.31)+.004*math.sin((z+.9)*nz/3.2*.4)
    for z in (.62,.70,1.62,1.70): pts+=[(-2.3+.085*i,z) for i in range(55)]
    for x in (-1.25,-1.17,.62,.70): pts+=[(x,-.8+.085*i) for i in range(36)]
    vs=[];fs=[]
    for x,z in pts:
        k=len(vs); r=.017; y0=wy(x,z)-.003; vs.append((x,y0+.013,z))
        for q,h in ((.55,.0115),(.9,.006),(1,-.002)): vs+=[(x+r*q*math.cos(2*math.pi*a/12),y0+h,z+r*q*math.sin(2*math.pi*a/12)) for a in range(12)]
        fs+=[(k,k+1+a,k+1+(a+1)%12) for a in range(12)]+[(k+1+12*l+a,k+13+12*l+a,k+13+12*l+(a+1)%12,k+1+12*l+(a+1)%12) for l in (0,1) for a in range(12)]
    mesh('rivets',vs,fs,hm)
    bar=mat('barn',(.34,.33,.27),.8,bump=[(60,.5)]); vs=[];fs=[]
    for _ in range(26):
        cx,cz=rng.uniform(-2,1.6),rng.uniform(-.5,2)
        for _ in range(rng.randint(3,16)):
            x,z=rng.gauss(cx,.07),rng.gauss(cz,.06); r=rng.uniform(.005,.013); k=len(vs); y0=wy(x,z)-.004
            for q,h in ((1,-.001),(.72,.55*r),(.45,.75*r),(.32,.35*r)): vs+=[(x+r*q*math.cos(2*math.pi*a/9)*(1+.1*math.sin(a*3)),y0+h,z+r*q*math.sin(2*math.pi*a/9)) for a in range(9)]
            fs+=[(k+9*l+a,k+9+9*l+a,k+9+9*l+(a+1)%9,k+9*l+(a+1)%9) for l in range(3) for a in range(9)]+[tuple(k+27+a for a in range(9))]
    mesh('barn',vs,fs,bar); wd=mat('weed',(.03,.055,.018),.6,bump=[(40,.3)]); W_=[]
    for _ in range(70): x,z=rng.uniform(-1.9,1.4),rng.uniform(-.4,1.9); L=rng.uniform(.04,.13); W_.append(tube('w',[(x,W,z),(x+.01,W+.02,z-L*.4),(x+.02+rng.uniform(-.02,.02),W+.03,z-L)],.0018,wd,6))
    refog(); murk_world(.5); light('AREA',(-1.1,-.25,2.5),42,(.55,1,.95),.5,(.1,W,1.2)); light('AREA',(1.6,.2,1.9),24,(.4,.85,1),.7,(0,-.4,1.3)); light('AREA',(-.8,.15,1.25),5,(1,.8,.55),.25,(.1,-.8,1.3)); motes(260,(0,-.6,1.2),(.9,.35,.6),a=.0008,b=.003); c=cam((0,0,0),(1,0,0),40,.8,2.4)
    def up(u,t,f):
        dv.reset(); s=lerp(-.30,.16,sm(u)); 
        dv.point('upperarm01.L',(.10,-.80,-.02)); dv.point('lowerarm01.L',(-.30,-.95,.30)); dv.point('wrist.L',(-.12,-.12,.98),twist=TW); dv.point('upperarm01.R',(-.5,-.3,-.8)); dv.point('lowerarm01.R',(-.1,-.6,-.7)); dv.x('head',4,(0,0,1)); dv.x('neck01',6)
        for sd in 'LR': dv.x('upperleg01.'+sd,14+8*math.sin(t*2+(sd=='L')*3)); dv.x('lowerleg01.'+sd,25)
        dv.apply((s,.06+.012*math.sin(t*1.3),1.0+.02*math.sin(t*1.7)),(6,0,8),(0,0,1.0)); h=dv.world('finger3-1.L'); dv.rig.matrix_world=Matrix.Translation((0,W+.034-h.y,0))@dv.rig.matrix_world; bpy.context.view_layer.update(); h=dv.world('finger3-1.L'); a=lv((-.95,-.52,h.z+.04),(-.62,-.58,h.z+.08),sm(u)); aim(c,a,lv(h,dv.world('head'),.16)); c.data.dof.focus_distance=max(.2,(h-V(a)).length)
    return up
@shot('alone',7)
def alone():
    lib.MURK.update(k=.055,top=(.022,.085,.088),mid=(.004,.024,.028),low=(.0004,.003,.0045)); dv=Diver(); refog(); murk_world(.6); light('AREA',(0,2,12),900,(.6,1,.95),5,(0,0,0)); motes(500,(0,0,1),(5,5,4),a=.002,b=.008); w=surface(300,bright=2.0); bpy.data.objects['surface'].location.z=9; c=cam((0,0,0),(0,1,0),32)
    def up(u,t,f): w.default_value=t*.3; dv.swim(t,.9,'trail',-20,.5); dv.apply((lerp(-.9,1.0,u),0,lerp(.25,-.35,u)),(100,0,90)); aim(c,lv((.5,-5.0,-2.2),(1.0,-13.5,-4.6),sm(u)),lv((0,0,.3),(.6,0,.9),sm(u)))
    return up
@shot('lost',9)
def lost():
    lib.MURK.update(k=.30,top=(.05,.16,.16),mid=(.007,.036,.040),low=(.0012,.0085,.012),z0=-1.0,z1=.35); dv=Diver(); refog(); murk_world(.5); light('AREA',(.3,-.8,3.4),120,(.6,1,.95),.7,(0,0,0)); light('AREA',(-1.6,.6,1.0),14,(.4,.85,1),.5,(0,0,0)); motes(500,(0,0,.4),(1.5,1.5,1.4),a=.001,b=.004); c=cam((0,0,2),(0,0,0),40)
    def up(u,t,f):
        k=1-sm((t-1.2)/2.2); ph=t*5; dv.reset(); fl=sm((t-2)/4)
        for sd,sx,o in (('L',1,0),('R',-1,3.1)):
            dv.x('upperleg01.'+sd,-10*fl+18*k*math.sin(ph+o)); dv.x('lowerleg01.'+sd,18+22*fl+14*k*math.sin(ph+o-1)); dv.x('foot.'+sd,40); dv.x('fin1.'+sd,14*k*math.sin(ph+o-2)-6*fl)
            dv.point('upperarm01.'+sd,V((sx*.5,-.3,-.8)).lerp(V((sx*.85,-.62,.32)),fl)); dv.point('lowerarm01.'+sd,V((sx*.1,-.7,-.5)).lerp(V((sx*.30,-.92,.30)),fl)); dv.point('wrist.'+sd,V((sx*.1,-.7,-.5)).lerp(V((sx*.2,-.75,-.15)),fl))
        dv.x('neck01',lerp(0,-16,fl)); dv.x('head',lerp(0,-20,fl)); z=lerp(.35,-.05,sm(t/2.5))-max(0,t-2.2)**1.5*.24; dv.apply((.05*math.sin(t*.6),0,z),(-90+8*math.sin(t*.5),6*math.sin(t*.4),lerp(14,40,u)),(0,0,1.15)); aim(c,(.12,.10,2.05),(.02,lerp(.38,.30,u),-1),roll=math.radians(lerp(0,14,u)))
    return up
@shot('wait',7)
def wait():
    lib.MURK.update(DAWN,k=.017,top=(.075,.095,.115),mid=(.070,.087,.104),low=(.038,.050,.062)); bt=boat(); m2,_=man(torch=True); m2.parent=bt; m2.location=(-3.0,-.55,.75); m2.rotation_euler=(0,0,math.radians(25)); m1,_=man(); m1.parent=bt; m1.location=(-1.7,.2,.75); m1.rotation_euler=(0,0,math.radians(-20)); s,us=sea(); refog(); murk_world(1.0); light('AREA',(0,60,90),26000,(.7,.86,1),60,(0,0,0)); sp=light('SPOT',(0,0,2),3500,(1,.86,.62),.05,(5,-8,0)); sp.data.spot_size=math.radians(13); sp.data.spot_blend=.6; c=cam((0,0,1),(0,1,0),32)
    # soft visible beam
    bm=bpy.data.materials.new('beam'); bm.use_nodes=True; nt=bm.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'],sx.inputs[0]); lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; f_=math_(nt,'POWER',math_(nt,'SUBTRACT',1.0,lw.outputs['Facing']),2.5); d_=math_(nt,'EXPONENT',math_(nt,'MULTIPLY',sx.outputs[2],.22)); fe=math_(nt,'ADD',math_(nt,'MULTIPLY',sx.outputs[2],1/7.2),1.0,True); d_=math_(nt,'MULTIPLY',d_,math_(nt,'POWER',fe,1.6)); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(1,.82,.55,1); nt.links.new(math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',f_,d_),.16),em.inputs[1]); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); ad=nt.nodes.new('ShaderNodeAddShader'); nt.links.new(em.outputs[0],ad.inputs[0]); nt.links.new(tr.outputs[0],ad.inputs[1]); nt.links.new(ad.outputs[0],o.inputs[0])
    bo=loft('beam',[[((.05+.10*d)*math.cos(t),(.05+.10*d)*math.sin(t),-d) for t in [2*math.pi*k/48 for k in range(48)]] for d in (0,1,2,4,6,8,9.1)],bm,False); bo.visible_shadow=False; bo.visible_diffuse=False; bo.visible_glossy=False
    def up(u,t,f):
        us(t); bt.location.z=.05*math.sin(t*1.1); bt.rotation_euler=(math.radians(2*math.sin(t*.9)),0,math.radians(8)); bpy.context.view_layer.update(); p=bt.matrix_world@V((-2.95,-.95,1.95)); an=math.radians(-100+34*math.sin(t*.75)); tg=p+V((9*math.cos(an),9*math.sin(an),-p.z)); sp.location=p; q=(tg-p).to_track_quat('-Z','Y'); sp.rotation_mode='QUATERNION'; sp.rotation_quaternion=q; bo.location=p; bo.rotation_mode='QUATERNION'; bo.rotation_quaternion=q
        aim(c,lv((-7,-15,2.0),(-13,-30,9.0),sm(u)),lv((-1,0,1.2),(0,-3,.6),sm(u)))
    return up
@shot('net',8.5)
def net():
    lib.MURK.update(k=.085,top=(.040,.100,.072),mid=(.009,.034,.029),low=(.001,.007,.007)); rp=mat('rope',(.07,.06,.04),.9,bump=[(200,.4)]); G=link(bpy.data.objects.new('G',None)); rad=lambda v:(.62*math.sin(math.pi*min(1,v*1.02+.02))**.8*(1-.35*v)+.03)
    H=2.3; n=26
    for s_ in (1,-1):
        for k in range(n):
            pts=[]
            for i in range(26): v=i/25; a=2*math.pi*k/n+s_*v*2.4; r=rad(v)*(1+.05*math.sin(5*a+3*v)); pts.append((r*math.cos(a),r*math.sin(a),v*H))
            tube('n',pts,.0042,rp,3).parent=G
    tube('rope',[(0,0,H-.05),(.01,0,H+3),(0,0,H+14)],.016,rp).parent=G
    rb=mat('dr',(.011,.012,.013),.42,bump=[(7,.6),(40,.3)],coat=.1); S=[]
    for i in range(40):
        v=i/39; r=.40*math.sin(math.pi*(v*.94+.03))**.6*(1-.25*v); S.append([(r*(1+.13*math.sin(3*t+v*7)+.06*math.sin(7*t-v*15))*math.cos(t)*1.1+.06*math.sin(v*6),r*(1+.13*math.sin(3*t+v*7))*math.sin(t)*.8,.10+v*1.45) for t in [2*math.pi*k/40 for k in range(40)]])
    loft('dark',S,rb).parent=G; obs=append('body.blend',('finL',)); f0=obs[0]; 
    for md in list(f0.modifiers):
        if md.type=='ARMATURE': f0.modifiers.remove(md)
    f0.parent=None; f0.matrix_world=Matrix(); co=np.array([v.co[:] for v in f0.data.vertices]); ce=V(co.mean(0)); hol=link(bpy.data.objects.new('fh',None)); hol.parent=G; f0.parent=hol; f0.location=-ce; hol.scale=(1.15,)*3; hol.location=(-.62,-.25,.62); hol.rotation_euler=(math.radians(75),math.radians(20),math.radians(-60))
    hb=mat('fb',(.02,.02,.02),.6); L=[]
    for i in range(15): u=i/14; x=-4+8*u; b=1.3*math.sin(math.pi*(.12+.80*u))**.6; L.append([(x,b*y,z) for y,z in ((-1,.4),(-.8,-.15),(0,-.55),(.8,-.15),(1,.4))])
    loft('fboat',L,hb).location=(.8,1.2,7.0); refog(); murk_world(.55); w=surface(300,bright=1.7,col=(.62,.82,.62)); bpy.data.objects['surface'].location.z=7.1; light('AREA',(0,1,9),1400,(.75,1,.8),3,(0,0,0)); light('AREA',(-3,-4,1),60,(.6,1,.9),1.5,(0,0,1.5)); motes(500,(0,-1,1.5),(3,3,2.5),a=.0015,b=.006); sh=shafts(9,((-4,4),(-1,5)),6.9,9,col=(.55,.8,.5),power=.07,w=(.15,.6)); c=cam((0,0,0),(0,1,0),32)
    def up(u,t,f): w.default_value=t*.4; z=lerp(-2.0,1.3,u)+.10*math.sin(t*2.2); G.location=(.05*math.sin(t*.9),0,z); G.rotation_euler=(math.radians(4*math.sin(t*.8)),math.radians(4*math.sin(t*1.1)),t*.05-.45); a=lv((-1.5,-4.3,-1.6),(-1.0,-3.3,-1.2),sm(u)); aim(c,a,(0,0,z+lerp(1.6,1.0,sm(u)))); sh(t,a)
    return up
@shot('men',4.5)
def men():
    lib.MURK.update(DAWN,k=.030,top=(.115,.14,.165),mid=(.10,.12,.14)); bt=boat(); dv=Diver(); m1,_=man(); m2,_=man()
    for m,p,ro in ((m1,(-1.5,-.62,.75),6),(m2,(-2.75,-.55,.75),32)): m.parent=bt; m.location=p; m.rotation_euler=(math.radians(9),0,math.radians(ro))
    s,us=sea(scale=1.3); refog(); murk_world(1.0); light('AREA',(-8,-14,9),900,(.75,.88,1),5,(-1,-2,1)).visible_glossy=False; light('AREA',(-4.4,-2.2,1.9),45,(1,.75,.5),.6,(-3.2,-3.4,0)); c=cam((0,0,1),(0,1,0),38,4.2,2.8)
    def up(u,t,f):
        us(t); bt.location.z=.04*math.sin(t*1.1); bt.rotation_euler=(math.radians(1.6*math.sin(t*.9)),0,0); dv.reset(); dv.x('head',-26); dv.x('neck01',-10); dv.apply((-3.25,-3.6,-1.44+.03*math.sin(t*1.7)),(0,2*math.sin(t),182),(0,0,0)); a=lv((-3.55,1.35,3.15),(-3.15,.95,3.05),sm(u)); aim(c,a,(-2.55,-2.6,.75)); c.data.dof.focus_distance=lerp(2.6,(dv.world('head')-V(a)).length,sm((t-.8)/1.6))
    return up
@shot('sailors',7)
def sailors():
    "seen from the water: three figures at the rail, high above him, looking straight down"
    lib.MURK.update(DAWN,k=.028,top=(.215,.250,.285),mid=(.13,.155,.18),low=(.03,.04,.052),z0=-.15,z1=.60); dv=Diver(); st=mat('steel',(.11,.12,.125),.5,bump=[(1.6,.25),(14,.12)],var=((.055,.045,.038),1.1,.50,.74)); dk=mat('dk',(.05,.055,.058),.55)
    n=60; mesh('side',[(-16+32*i/n,-.75-.10*(1-z/3.1)-.35*max(0,abs(i/n-.5)*2-.8),z) for z in(-1,.3,1.6,3.1) for i in range(n+1)],[(j_*(n+1)+i,j_*(n+1)+i+1,(j_+1)*(n+1)+i+1,(j_+1)*(n+1)+i) for j_ in range(3) for i in range(n)],st); box((0,1.9,3.05),(32,5.2,.12),dk); box((0,-.74,3.14),(32,.08,.12),st)
    em=mat('port',(1,.7,.35),.4); bn=em.node_tree.nodes['Principled BSDF']; bn.inputs['Emission Color'].default_value=(1,.60,.26,1); bn.inputs['Emission Strength'].default_value=5
    for x in(-6.4,-3.9,3.5,6.2):
        bpy.ops.mesh.primitive_cylinder_add(radius=.15,depth=.05,location=(x,-.83,1.95),rotation=(math.pi/2,0,0),vertices=40); bpy.context.object.data.materials.append(em); bpy.ops.mesh.primitive_torus_add(major_radius=.17,minor_radius=.03,location=(x,-.86,1.95),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(st)
    for h in(3.55,3.95,4.32): tube('rail',[(-16,-.68,h),(0,-.68,h-.012),(16,-.68,h)],.017 if h<4.3 else .026,st)
    for i in range(-8,9): tube('post',[(i*1.9+.95,-.68,3.1),(i*1.9+.95,-.68,4.33)],.024,st)
    M=[]
    for x,y,a in((-1.25,-.22,14),(-.25,-.25,2),(.85,-.18,-16)):
        m,rg=man(); m.location=(x,y,3.11); m.rotation_euler=(math.radians(9),0,math.radians(a)); M.append(m)
    for o in list(bpy.data.objects):
        if o.name.startswith('peak'): bpy.data.objects.remove(o)
    tube('mast',[(3.2,2.4,3),(3.2,2.4,17)],.12,st); tube('yard',[(1.2,2.4,12),(5.2,2.4,12)],.05,st)
    for x in(-9,9): tube('wire',[(3.2,2.4,16.5),(x,1.2,4)],.012,st)
    s,us=sea(col=(.004,.010,.012),scale=1.5); rp=ripple(s.data.materials[0]); refog(); murk_world(1.0); light('AREA',(-3,-8.4,3.4),150,(.75,.88,1),1.2,(0,-6,.2)).visible_glossy=False; light('AREA',(2.6,-4.4,1.3),60,(1,.70,.42),.5,(0,-6.1,.1)).visible_glossy=False; c=cam((0,-6,.2),(0,0,3),25,1.6,3.5)
    def up(u,t,f):
        us(t); rp(t,5.6); dv.reset(); dv.x('head',-24*sm(t/2.0)+4); dv.x('neck01',-9*sm(t/2.0))
        for sd,sx in (('L',1),('R',-1)): dv.point('upperarm01.'+sd,(sx*.7,-.5,-.35)); dv.point('lowerarm01.'+sd,(sx*.15,-.95,.05))
        d=max(0,t-4.4); dv.apply((.12,-6.10,-1.47+.018*math.sin(t*1.5)-.16*d**1.7),(3,2*math.sin(t),180),(0,0,0)); a=lv((-.55,-7.95,.30),(-.40,-7.62,.28),sm(u)); aim(c,a,a+V((.10,1,lerp(.262,.278,sm(u))))); c.data.dof.focus_distance=lerp(1.5,6.4,sm((t-1.4)/1.3))
    return up
def desk():
    lib.MURK.update(k=.0001); wd=mat('wood',(.055,.026,.012),.32,bump=[(30,.10)],coat=.4); nt=wd.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(2.2,34,1); nt.links.new(tc.outputs['Object'],mp.inputs[0]); n=N(nt,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.4; n.inputs['Detail'].default_value=9; n.inputs['Distortion'].default_value=.6; nt.links.new(mp.outputs[0],n.inputs[0]); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.018,.008,.004,1); r.color_ramp.elements[1].color=(.10,.046,.02,1); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.68; nt.links.new(n.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color']); mesh('desk',[(-2,-2,0),(2,-2,0),(2,2,0),(-2,2,0)],[(0,1,2,3)],wd,False); world(None,(.010,.014,.020),1)
def sheet(w,h,loc,rot,m,curl=.0004,seed=0):
    n=24; rng=random.Random(seed); a=rng.uniform(0,6); o=mesh('sheet',[((i/n-.5)*w,(j/n-.5)*h,curl*(1+math.sin(i*.28+a)*math.sin(j*.21+a))+.010*max(0,(i+j)/n/2-.86)**1.4*4) for j in range(n+1) for i in range(n+1)],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],m); uv=o.data.uv_layers.new()
    for l in o.data.loops: v=l.vertex_index; uv.data[l.index].uv=((v%(n+1))/n,(v//(n+1))/n)
    o.location=loc; o.rotation_euler=(0,0,rot); return o
def pap(name,c=(.62,.56,.44)): return mat(name,c,.85,bump=[(9,.10),(500,.06)],var=((c[0]*.72,c[1]*.68,c[2]*.60),5,.45,.75))
@shot('file',9.5)
def file():
    desk(); fo=pap('fold',(.40,.27,.13)); sheet(.36,.26,(0,0,.002),math.radians(4),fo,seed=1); box((.095,.142,.003),(.11,.03,.001),fo,math.radians(4),0); ink=mat('ink',(.012,.012,.014),.7); r4=math.radians(4); txt('CRABB  L.K.P.',(.050,.1405,.0040),.0115,ink,rot=(0,0,r4))
    sheet(.21,.27,(.075,-.012,.006),math.radians(1.5),pap('pg'),seed=2); L=["NAME        Lionel Kenneth Philip CRABB","KNOWN AS    \"Buster\"","BORN        28 January 1909","RANK        Commander, R.N.V.R. (retired)","AWARDS      George Medal,  O.B.E.","","19 APRIL 1956","PORTSMOUTH HARBOUR"]
    for i,l in enumerate(L):
        if l: txt(l,(-.020,.095-.0135*i,.0070),.0052,ink,rot=(0,0,math.radians(1.5))).visible_shadow=False
    ph=bpy.data.materials.new('photo'); ph.use_nodes=True; nt=ph.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.22; b.inputs['Coat Weight'].default_value=.35; im=nt.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(R+'/tex/crabb.png'); mu=nt.nodes.new('ShaderNodeMixRGB'); mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; mu.inputs[2].default_value=(.86,.80,.68,1); nt.links.new(im.outputs[0],mu.inputs[1]); nt.links.new(mu.outputs[0],b.inputs['Base Color'])
    pr=math.radians(-5); sheet(.128,.166,(-.080,.004,.0100),pr,mat('white',(.70,.66,.56),.35),seed=3); sheet(.114,.1517,(-.080,.004,.0112),pr,ph,seed=3); st=mat('clip',(.55,.55,.55),.22,1); X=lambda x,y:(-.080+x*math.cos(pr)-y*math.sin(pr),.004+x*math.sin(pr)+y*math.cos(pr),.0135); tube('clip',[X(-.035,.060),X(-.035,.092),X(-.032,.096),X(-.027,.092),X(-.027,.055),X(-.030,.051),X(-.0325,.055),X(-.0325,.086)],.0006,st,16)
    pen=tube('pen',[(.20,-.10,.006),(.33,-.02,.006)],.0052,mat('pen',(.01,.01,.012),.12,coat=1)); light('SPOT',(-.30,.42,.62),7.5,(1,.74,.46),.02,(-.03,0,0),spot_size=math.radians(33),spot_blend=.7); light('AREA',(.9,-.4,.5),1.2,(.4,.6,1),.3,(0,0,0)); sh=mesh('shadow',[(-.09,-.2,0),(.09,-.2,0),(.09,.2,0),(-.09,.2,0)],[(0,1,2,3)],ink,False); sh.visible_camera=False; c=cam((0,-.3,.3),(0,0,0),50,.3,2.8)
    def up(u,t,f): a=lv((.10,-.24,.165),(-.085,-.175,.185),sm(u)); aim(c,a,lv((.045,.050,0),(-.078,.018,.01),sm(u*1.15))); c.data.dof.focus_distance=(V(a)-lv((.03,.05,.01),(-.075,.03,.013),sm(u*1.15))).length; sh.location=(-.55+1.1*u,.22,.32); 
    return up
@shot('paper',11.6)
def paper():
    desk(); sheet(.21,.297,(0,0,.002),0,pap('pg',(.66,.60,.48)),seed=5); ink=mat('ink',(.014,.014,.018),.7); rp=mat('redp',(.50,.018,.012),.75,bump=[(900,.6)]); z=.0030
    txt('ADMIRALTY',(0,.112,z),.0085,ink,align='CENTER'); txt('29 April 1956',(.028,.092,z),.0050,ink)
    L=["Commander L. K. P. CRABB, R.N.V.R., has not","returned from a test dive.  The dive took place","in connection with trials of certain underwater","apparatus.   The location was","","Commander Crabb is presumed to have drowned."]
    for i,l in enumerate(L):
        if l: txt(l,(-.080,.066-.0125*i,z),.0050,ink).visible_shadow=False
    txt('STOKES BAY.',(.0115,.066-.0125*3,z),.0050,ink).visible_shadow=False; y=.066-.0125*3; line=[(.0095+.0315*i/20,y+.00025*math.sin(i*1.1)-.0008+.0016*i/20,z+.0002) for i in range(21)]
    pc=link(bpy.data.objects.new('P',None)); pm=mat('pbody',(.32,.012,.01),.3,coat=.6); wm=mat('pw',(.55,.36,.18),.7); d=V((.45,-.30,.84)).normalized(); o=tube('p',[d*.022,d*.17],.0037,pm); o.parent=pc; q=d.to_track_quat('Z','Y'); k=loft('tip',[[q@V((r*math.cos(t),r*math.sin(t),h)) for t in [2*math.pi*j/24 for j in range(24)]] for r,h in ((.0005,0),(.0012,.005))],rp); k.parent=pc; k=loft('tipw',[[q@V((r*math.cos(t),r*math.sin(t),h)) for t in [2*math.pi*j/24 for j in range(24)]] for r,h in ((.0012,.005),(.0037,.023))],wm); k.parent=pc
    segs=[tube('rl',[line[i],line[i+1]],.00036,rp,2) for i in range(20)]
    for o in segs: o.visible_shadow=False
    light('SPOT',(-.32,.34,.50),5.5,(1,.76,.48),.03,(0,.02,0),spot_size=math.radians(34),spot_blend=.75); light('AREA',(.8,-.5,.5),.9,(.4,.6,1),.3,(0,0,0)); c=cam((0,-.3,.3),(0,0,0),60,.3,3.2)
    def up(u,t,f):
        s=max(0,min(1,(t-7.75)/.8)); i=s*20
        for j,o in enumerate(segs): o.hide_render=not(j<i)
        k=min(19,int(i)); p=V(line[k]).lerp(V(line[k+1]),i-k if i<20 else 1); ap=sm((t-6.6)/1.1); aw=sm((t-9.0)/1.2); pc.location=p+V((.16,-.06,.10))*(1-ap)+V((.10,-.08,.05))*aw; a=lv((-.085,-.115,.130),(.018,-.040,.095),sm(u*1.1)); aim(c,a,lv((-.050,.060,0),(.022,y+.004,0),sm(u*1.75)),roll=math.radians(lerp(5,-2,u))); c.data.dof.focus_distance=(V(a)-lv((-.045,.062,z),(.026,y,z),sm(u*1.75))).length
    return up
def run(name,frames,out,w,h,spp,prefix='',sec=None):
    clear(); sc,f=S[name]; sc=sec or sc; tot=int(round(sc*24)); up=f(); setup(w,h,spp); s=bpy.context.scene; import time
    for fr in frames(tot):
        s.cycles.seed=fr; up(fr/max(1,tot-1),fr/24,fr); s.render.filepath=f'{out}/{prefix}{name}_{fr:04d}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('RT',name,fr,round(time.time()-t,1),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='still':
        us=[float(x) for x in (sys.argv[3] if len(sys.argv)>3 else '.1,.5,.9').split(',')]
        for n in sys.argv[2].split(','): run(n,lambda T:[int(x*(T-1)) for x in us],R+'/st',960,540,12)
    else: # name sec a b out
        n,sec,a,b,o=sys.argv[1:6]; os.makedirs(o,exist_ok=True); run(n,lambda T:range(int(a),min(int(b),T)),o,int(sys.argv[7]),int(sys.argv[7])*9//16,int(sys.argv[6]),sec=float(sec))
