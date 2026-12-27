from shots import *
import lib, json, os
BK=[]      # things that move: get baked to keyframes so the renderer can blur them
TJ=json.load(open(R+'/times4.json'))
def bk(o): BK.append(o); return o
def imgmat(name,src,seq=0,rough=.55,coat=.05,tint=(1,.955,.87),gain=1.0,cont=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.25
    im=nt.nodes.new('ShaderNodeTexImage'); im.extension='EXTEND'
    if seq:
        i=bpy.data.images.load(f'{R}/tex/seq/{src}/0001.jpg'); i.source='SEQUENCE'; im.image=i; u=im.image_user; u.frame_duration=seq; u.frame_start=1; u.frame_offset=0; u.use_auto_refresh=True; u.use_cyclic=False
    else: im.image=bpy.data.images.load(f'{R}/tex/{src}',check_existing=True)
    mu=nt.nodes.new('ShaderNodeMixRGB'); mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; mu.inputs[2].default_value=(*[t*gain for t in tint],1); nt.links.new(im.outputs[0],mu.inputs[1])
    k=nt.nodes.new('ShaderNodeValue'); k.name='k'; k.outputs[0].default_value=0
    bs=nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(k.outputs[0],bs.inputs[0]); nt.links.new(mu.outputs[0],bs.inputs[1]); bs.inputs[2].default_value=(0,0,0,1); nt.links.new(bs.outputs[0],b.inputs['Base Color'])
    cw=math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',1.0,k.outputs[0]),coat); nt.links.new(cw,b.inputs['Coat Weight']); nt.links.new(math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',1.0,k.outputs[0]),.5),b.inputs['Specular IOR Level'])
    nt.links.new(im.outputs[0],b.inputs['Emission Color']); nt.links.new(math_(nt,'MULTIPLY',k.outputs[0],1.05),b.inputs['Emission Strength'])
    m['shader']=1; return m,k,im
def grid(name,w,h,m,z=lambda x,y:0,n=20,uv=(0,0,1,1),thick=0,jag=None):
    vs=[]; 
    for j in range(n+1):
        for i in range(n+1):
            x=(i/n-.5)*w; y=(j/n-.5)*h
            if jag and i==0: x+=jag[j%len(jag)]
            vs.append((x,y,z(x,y)))
    o=mesh(name,vs,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],m); u=o.data.uv_layers.new()
    for l in o.data.loops: p=o.data.vertices[l.vertex_index].co; u.data[l.index].uv=(uv[0]+(uv[2]-uv[0])*(p.x/w+.5),uv[1]+(uv[3]-uv[1])*(p.y/h+.5))
    if thick: s=o.modifiers.new('s','SOLIDIFY'); s.thickness=thick; s.offset=-1
    return o
WHITE=None
class Thing:
    "something lying on the desk that can slide in"
    def __init__(s,loc,rot): s.e=bk(link(bpy.data.objects.new('T',None))); s.loc=V(loc); s.rot=math.radians(rot); s.e.location=loc; s.e.rotation_euler=(0,0,s.rot); s.kids=[]
    def add(s,o,loc=(0,0,0),rot=0): o.parent=s.e; o.location=loc; o.rotation_euler=(0,0,math.radians(rot)); return o
    def slide(s,t,t0,frm=(-.7,-.2),dur=.46,spin=28,lift=.07):
        u=max(0,min(1,(t-t0)/dur)); e=1-(1-u)**3.6; w=t-t0-dur; wob=math.exp(-w*9)*math.sin(w*30)*.006 if w>0 else 0
        s.e.location=s.loc+V((frm[0]*(1-e),frm[1]*(1-e),lift*(1-e)**.8)); s.e.rotation_euler=(math.radians(-10)*(1-e),math.radians(7)*(1-e),s.rot+math.radians(spin)*(1-e)+wob)
def photo(src,w,h,loc,rot,seq=0,uv=(0,0,1,1),border=.006,old=True,**k):
    s=Thing(loc,rot); cz=lambda x,y:.0016*((x/w*2)**2*(y/h*2)**2)+.0006*(x/w*2)**2
    pm=mat('ph_w',(.74,.70,.60) if old else (.78,.77,.73),.45,bump=[(300,.04)],coat=.15); s.add(grid('pw',w+2*border,h+2*border,pm,cz,14,thick=.0007),(0,0,.0004)); m,kk,im=imgmat('ph',src,seq,**k); s.k=kk; s.im=im; s.add(grid('pi',w,h,m,cz,14,uv),(0,0,.0009)); s.w,s.h=w,h; bk(kk); return s
def strip(text,size,loc,rot,font='special-elite.ttf',hl=True,ink=(.03,.028,.03),col=(.70,.62,.45)):
    s=Thing(loc,rot); im=mat('ink',ink,.75); t=txt(text,(0,0,.0016),size,im,font,align='CENTER'); bpy.context.view_layer.update(); w=t.dimensions.x+size*1.3; h=size*1.75; rng=random.Random(len(text)); 
    pm=mat('strip',col,.8,bump=[(400,.05)]); n=30; vs=[]
    for i in range(n+1):
        x=(i/n-.5)*w
        for y in(-.5,.5): vs.append((x+(rng.uniform(-.0006,.0006) if i in(0,n) else 0),y*h+rng.uniform(-.00025,.00025),.0007+.0010*(2*x/w)**4))
    o=mesh('strip',vs,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)],pm); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.0005; so.offset=-1; s.add(o); s.add(t,(0,-size*.03,.0016)); t.visible_shadow=False; s.w=w; s.h=h; s.hw=t.dimensions.x+size*.5
    s.hl=None
    if hl:
        ym=mat('yel',(.86,.66,.015),.6); q=ym.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(1,.72,.02,1); q.inputs['Emission Strength'].default_value=.10
        y=mesh('hl',[(0,-h*.40,0),(1,-h*.42,0),(1,h*.38,0),(0,h*.41,0)],[(0,1,2,3)],ym,False); s.add(y,(-s.hw/2,0,.0013)); s.hl=bk(y); y.scale=(1e-4,1,1)
    return s
def mark(s,t,t0,dur=.55): s.hl.scale=(max(1e-4,s.hw*sm((t-t0)/dur)),1,1)
def sweep(o,t,t0,w,dur=.55): o.scale=(max(1e-4,w*sm((t-t0)/dur)),1,1)
def vw(c,d,tilt=34,yaw=0):
    ti,ya=math.radians(tilt),math.radians(yaw); c=V(c); return c+V((math.sin(ya)*math.sin(ti),-math.cos(ya)*math.sin(ti),math.cos(ti)))*d,c
def fill(p,lens=35,over=.97,dy=0):
    "camera pose where the photo fills the whole 16:9 screen"
    a=p.w*over*lens/36; c=p.loc+V((-math.sin(p.rot)*dy*p.h,math.cos(p.rot)*dy*p.h,0)); return vw(c,a,.6,math.degrees(p.rot))
def q5(u): u=max(0,min(1,u)); return u*u*u*(u*(6*u-15)+10)
def fly(t,K):
    "K: (time, (loc,tgt), roll). quick glides between poses, never dead still"
    if t<=K[0][0]: return K[0][1][0],K[0][1][1],K[0][2]
    for a,b in zip(K,K[1:]):
        if t<=b[0]:
            u=(t-a[0])/(b[0]-a[0]); e=q5(u) if (a[1][0]-b[1][0]).length>.10 else u; return a[1][0].lerp(b[1][0],e),a[1][1].lerp(b[1][1],e),lerp(a[2],b[2],e)
    return K[-1][1][0],K[-1][1][1],K[-1][2]
def camset(c,t,K,f=None,shake=0):
    a,b,r=fly(t,K); s=V((math.sin(t*1.3),math.cos(t*1.07),math.sin(t*.9+1)))*.0009
    if shake: s+=V((math.sin(t*61),math.sin(t*53+1),math.sin(t*47)))*shake
    aim(c,a+s,b+s*.4,math.radians(r)); c.data.dof.focus_distance=max(.03,(a-b).length if f is None else (a-V(f)).length)
def dcam(lens=35,f=4.0): c=cam((0,-.3,.5),(0,0,0),lens,.4,f); bk(c); return c
def props(lampx=.05,lamp=17,cone=62,fillc=1.4,x=0):
    desk(); wm=bpy.data.materials['wood']; wb=wm.node_tree.nodes['Principled BSDF']; wb.inputs['Coat Weight'].default_value=.0; wb.inputs['Roughness'].default_value=.46; wb.inputs['Specular IOR Level'].default_value=.32
    for q in wm.node_tree.nodes:
        if q.type=='BUMP': q.inputs['Strength'].default_value=.05; q.inputs['Distance'].default_value=.0015
    L=light('SPOT',(x+lampx-.26,.46,.66),lamp,(1,.74,.46),.03,(x+lampx,.0,0),spot_size=math.radians(cone),spot_blend=.85); light('AREA',(x+1.0,-.5,.6),fillc,(.35,.55,1),.4,(x,0,0)); light('AREA',(x-1.1,-.3,.7),fillc*.5,(.45,.6,1),.4,(x,0,0)); return L
def clutter(items):
    for it in items:
        k=it[0]
        if k=='paper':
            m,_,_=imgmat('typ','typed.jpg',rough=.8,coat=0); 
            for i in range(it[4] if len(it)>4 else 3): o=grid('pp',.21,.294,m,lambda x,y:.002*(1+math.sin(x*30+y*17)),12,thick=.0004); o.location=(it[1]+.006*math.sin(i*5),it[2]+.005*i,.001+.0026*i); o.rotation_euler=(0,0,math.radians(it[3]+4*math.sin(i*3)))
        elif k=='can':
            bl=mat('can',(.020,.022,.026),.30,.85,bump=[(30,.08)]); n=72; C=lambda r,z:[(it[1]+r*math.cos(2*math.pi*j/n),it[2]+r*math.sin(2*math.pi*j/n),z) for j in range(n)]
            for z0 in ((0,.026) if len(it)<4 else (0,)): loft('can',[C(.082,z0),C(.085,z0+.002),C(.085,z0+.020),C(.083,z0+.022),C(.080,z0+.0225),C(.078,z0+.0205),C(.03,z0+.0205),C(.028,z0+.022),C(.001,z0+.022)],bl)
        elif k=='lamp':
            br=mat('brass',(.33,.20,.07),.22,1,bump=[(50,.05)]); n=64; C=lambda r,z:[(it[1]+r*math.cos(2*math.pi*j/n),it[2]+r*math.sin(2*math.pi*j/n),z) for j in range(n)]
            loft('lamp',[C(.085,0),C(.088,.006),C(.080,.013),C(.055,.017),C(.030,.024),C(.014,.034),C(.009,.05),C(.009,.40)],br)
        elif k=='pencil':
            d=V((math.cos(math.radians(it[3])),math.sin(math.radians(it[3])),0)); a=V((it[1],it[2],.004)); tube('pcl',[a,a+d*.15],.0037,mat('pr',(.30,.014,.010),.3,coat=.5)); tube('pcl2',[a-d*.016,a],.0022,mat('pw2',(.55,.36,.18),.7)); 
def redpencil(tipm=None):
    rp=mat('redp',(.50,.018,.012),.75,bump=[(900,.6)]); pc=bk(link(bpy.data.objects.new('P',None))); pm=mat('pbody',(.32,.012,.01),.3,coat=.6); wm=mat('pwd',(.55,.36,.18),.7); d=V((.45,-.30,.84)).normalized(); tube('p',[d*.022,d*.17],.0037,pm).parent=pc; q=d.to_track_quat('Z','Y')
    for R0,mm in ((((.0005,0),(.0012,.005)),rp),(((.0012,.005),(.0037,.023)),wm)): loft('tip',[[q@V((r*math.cos(t),r*math.sin(t),h)) for t in [2*math.pi*j/24 for j in range(24)]] for r,h in R0],mm).parent=pc
    return pc,rp
def redline(p0,p1,m,wob=.0005,r=.0006,n=24):
    P=[V(p0).lerp(V(p1),i/n)+V((0,wob*math.sin(i*1.3),0)) for i in range(n+1)]; s=[tube('rl',[P[i],P[i+1]],r,m,2) for i in range(n)]
    for o in s: o.visible_shadow=False
    return P,s
def drawline(pc,P,segs,t,t0,dur,away=(.16,-.10,.10)):
    s=max(0,min(1,(t-t0)/dur)); i=s*len(segs)
    for j,o in enumerate(segs): o.hide_render=not(j<i)
    k=min(len(segs)-1,int(i)); p=P[k].lerp(P[k+1],min(1,i-k)); a=sm((t-t0+.45)/.45); b=sm((t-t0-dur-.12)/.5); pc.location=p+V(away)*3*(1-a)+V((.30,-.16,.16))*b
# ---------------------------------------------------------------- the hotel register
PW,PH_=.225,.300
def pz(x,y=0): u=max(0,min(1,(x+PW/2)/PW)); return .004+.0125*(math.sin(math.pi*min(1,u*1.0))**.7)*(1-.45*u)+.0008*math.sin(y*24)*u
JAG=[.0,.0022,-.0012,.0030,.0008,-.0020,.0016,.0034,-.0006,.0012,.0026,-.0016,.0004]
def book(right,under=None):
    lt=mat('leather',(.028,.012,.009),.45,bump=[(120,.25),(18,.1)]); box((0,0,.002),(.485,.325,.0055),lt,bev=.002)
    ed=mat('edges',(.58,.50,.36),.9,bump=[(900,.4)])
    for sd in(-1,1):
        for i in range(5): o=grid('blk',PW+.002-.0006*i,PH_-.001*i,ed,lambda x,y,s=sd:pz(x*s,y)*(1-.13*(5-i))-.0012,16); o.location=(sd*(PW/2+.001),0,.0006*i)
    ml,_,_=imgmat('pgl','reg_l.jpg',rough=.85,coat=0); o=grid('pl',PW,PH_,ml,lambda x,y:pz(-x,y),24); o.location=(-PW/2-.001,0,.0012)
    if under: mu_,_,_=imgmat('pgu',under,rough=.85,coat=0); o=grid('pu',PW,PH_,mu_,pz,24); o.location=(PW/2+.001,0,.0007)
    m,_,_=imgmat('pgr',right,rough=.85,coat=0); return m
def pg(u,v): x=(u-.5)*PW; y=(.5-v)*PH_; return V((x+PW/2+.001,y,pz(x,y)+.0012))
@shot('reg',10)
def reg():
    E=TJ['reg']; BK.clear(); props(.10,15,58); m=book('reg_a.jpg'); o=grid('pr',PW,PH_,m,pz,24); o.location=(PW/2+.001,0,.0012); clutter([('lamp',-.20,.40),('can',.42,.24),('paper',-.42,.05,14)])
    y0=(315+122*5+42)/2000
    def slices(src,u0,u1,v0,v1,n,lift):
        mm,_,_=imgmat(src,src,rough=.85,coat=0); out=[]
        for q in range(n):
            a,b=u0+(u1-u0)*q/n,u0+(u1-u0)*(q+1)/n; vs=[pg(a+(b-a)*x,v) for v in [v1+(v0-v1)*k/6 for k in range(7)] for x in(0,1)]; o=mesh('sl',[p+V((0,0,lift)) for p in vs],[(2*k,2*k+1,2*k+3,2*k+2) for k in range(6)],mm,False); uv=o.data.uv_layers.new()
            for l in o.data.loops: vi=l.vertex_index; uv.data[l.index].uv=((a,b)[vi%2],1-(v1+(v0-v1)*(vi//2)/6))
            o.visible_shadow=False; out.append(o)
        return out
    U0,U1=.215,.402; W1=slices('reg_b.jpg',U0,U1,y0-.030,y0+.026,46,.00012); Y1=slices('reg_y.jpg',U0,U1,y0-.024,y0+.019,46,.00024)
    pen=bk(link(bpy.data.objects.new('pen',None))); d=V((.52,-.34,.78)).normalized(); q=d.to_track_quat('Z','Y'); bk_=mat('penb',(.010,.010,.012),.10,coat=1); go=mat('gold',(.75,.48,.14),.18,1)
    for R0,mm in ((((.0002,0),(.0014,.006),(.0026,.014)),go),(((.0026,.014),(.0048,.022),(.0060,.05),(.0062,.09),(.0055,.13),(.004,.137)),bk_),(((.0066,.068),(.0066,.071)),go)): loft('pen',[[q@V((r*math.cos(t),r*math.sin(t),h)) for t in [2*math.pi*j/32 for j in range(32)]] for r,h in R0],mm).parent=pen
    c=dcam(50,5.0); nm=pg(.30,y0)
    K=[(0,vw((.03,.02,0),.62,40,-6),-3),(E['in'],vw((.05,.00,0),.50,42,-4),-2),(E['write']-.1,vw(nm+V((.012,.0,0)),.185,44,6),2),(E['mark'],vw(nm+V((.016,.001,0)),.160,40,3),1),(E['end'],vw(nm+V((.018,.001,0)),.142,37,1),0)]
    def up(u,t,f):
        s=max(0,min(1,(t-E['write'])/E['wdur'])); y=sm((t-E['mark'])/.6)
        for i,o in enumerate(W1): o.hide_render=not(i<s*46)
        for i,o in enumerate(Y1): o.hide_render=not(i<y*46)
        tip=pg(U0+(U1-U0)*s,y0+.004)+V((0,.0022*math.sin(t*34) if 0<s<1 else 0,.0004)); a=sm((t-E['write']+.6)/.6); b=sm((t-E['write']-E['wdur']-.15)/.6); pen.location=tip+V((.12,-.09,.09))*(1-a)+V((.14,-.10,.08))*b
        camset(c,t,K)
    return up
@shot('tear',6)
def tear():
    E=TJ['tear']; BK.clear(); L=props(.10,15,58); m=book('reg_b.jpg','reg_c.jpg'); clutter([('lamp',-.20,.40),('can',.42,.24),('paper',-.42,.05,14)])
    n=24; p=bk(link(bpy.data.objects.new('pgx',None))); o=grid('pr',PW,PH_,m,pz,24,jag=[.010+2*j for j in JAG],thick=.0003); o.parent=p; o.location=(PW/2,0,.0004); p.location=(.001,0,.0012); o.shape_key_add(name='b'); k=o.shape_key_add(name='curl')
    for i,v in enumerate(o.data.vertices): x=v.co.x+PW/2; r=.10; an=x/r; k.data[i].co=(r*math.sin(an)-PW/2+.02*v.co.y,v.co.y,r*(1-math.cos(an))+.35*abs(v.co.y)*.1)
    kb=o.data.shape_keys; bk(('shape',kb,'curl')); who=grid('whole',PW,PH_,m,pz,24); who.location=(PW/2+.001,0,.0016); st=grid('stub',.016,PH_,m,lambda x,y:pz(x-PW/2+.008,y),24,uv=(0,0,.016/PW,1),thick=.0003); 
    for i,v in enumerate(st.data.vertices):
        q=(i%25)/24; v.co.z+=.0065*q**2
        if i%25==24: v.co.x+=2*JAG[(i//25)%len(JAG)]-.002
    st.location=(.009,0,.0010); sh=bk(mesh('shadow',[(-.16,-.5,0),(.16,-.5,0),(.10,.5,0),(-.10,.5,0)],[(0,1,2,3)],mat('blk',(0,0,0),1),False)); sh.visible_camera=False; c=dcam(42,4.5); nm=pg(.30,.47)
    K=[(0,vw((.05,.0,0),.66,38,5),4),(E['shadow'],vw((.07,.0,0),.52,40,4),3),(E['rip']-.25,vw(nm+V((.02,0,0)),.27,42,2),1),(E['rip']+.5,vw((.05,-.01,.01),.36,40,-4),-2),(E['end'],vw((.012,-.01,.01),.17,42,-8),-4)]
    def up(u,t,f):
        a=max(0,(t-E['rip'])/.62); e=min(1,a); who.hide_render=a>0; o.hide_render=a<=0; st.hide_render=a<=0; kb.key_blocks['curl'].value=sm(min(1,a*2.2)); pull=e**2.2; p.location=V((.001+.10*pull+.35*max(0,a-.55)**1.4,-.02*pull,.0012+.06*sm(a*1.6)+.75*max(0,a-.45)**1.5)); p.rotation_euler=(math.radians(22*pull),math.radians(-46*sm(a*1.5)),math.radians(-16*pull))
        pre=sm((t-E['rip']+.5)/.5)*(1 if a<=0 else 0); 
        if a<=0: kb.key_blocks['curl'].value=.10*pre; p.location.z=.0012+.006*pre
        sh.location=(-1.0+1.55*sm((t-E['shadow'])/1.5),.25,.40); camset(c,t,K,shake=.0022*math.exp(-abs(t-E['rip']-.2)*9))
    return up
# ---------------------------------------------------------------- the visitors
@shot('kb',9)
def kb():
    E=TJ['kb']; BK.clear(); props(.0,18,66); clutter([('lamp',.05,.42),('can',-.44,.22),('paper',.44,.26,-12),('paper',-.36,.34,18),('pencil',.24,-.20,24)])
    K_=photo('khrushchev.jpg',.125,.160,(-.105,.015,.001),5,uv=(0,.03,1,.99)); B=photo('bulganin.jpg',.125,.146,(.055,.022,.003),-4); C=photo('cruiser.png',.235,.1535,(.235,-.055,.005),6); F=photo('kb',.215,.161,(.02,-.115,.0075),-3,seq=104)
    k1=strip('KHRUSHCHEV',.0115,(-.108,-.060,.0035),6); b1=strip('BULGANIN',.0115,(.052,-.050,.0055),-5); c1=strip('TO BRITAIN, BY SEA',.0105,(.245,-.118,.0075),7)
    c=dcam(35,4.5); a,b=fill(F,over=.94,dy=.06)
    K=[(0,vw((-.18,.10,0),.80,46,-16),-6),(E['k']+.25,vw((-.10,.0,0),.375,33,-4),-2),(E['b']-.05,vw((-.075,.0,0),.350,32,-2),-1),(E['b']+.4,vw((.02,.0,0),.385,33,3),1),(E['sail']-.1,vw((.035,-.003,0),.375,33,4),1),(E['sail']+.45,vw((.185,-.05,0),.405,33,7),2),(E['film']-.25,vw((.19,-.055,0),.39,32,8),2),(E['film']+.62,(a,b),0),(E['end'],(a.lerp(b,.045),b),0)]
    F.im.image_user.frame_start=1+int(max(0,E['film']-.42)*24)
    def up(u,t,f):
        K_.slide(t,E['k']-.12,(-.7,.1)); k1.slide(t,E['k']+.32,(-.5,-.2),spin=-20); mark(k1,t,E['k']+.85); B.slide(t,E['b']-.12,(.2,.6),spin=-26); b1.slide(t,E['b']+.30,(.5,-.2),spin=18); mark(b1,t,E['b']+.75); C.slide(t,E['sail']-.10,(.7,-.1),spin=22); c1.slide(t,E['sail']+.40,(.5,-.3),spin=-14); mark(c1,t,E['sail']+.85,.7); F.slide(t,E['film']-.42,(-.2,-.7),spin=-24)
        F.k.outputs[0].default_value=.10+.90*sm((t-E['film']-.05)/.6); camset(c,t,K)
    return up
# ---------------------------------------------------------------- the order
@shot('eden',10)
def eden():
    E=TJ['eden']; BK.clear(); props(.0,18,66); clutter([('lamp',-.30,.40),('can',.42,.20),('paper',-.40,.10,12),('paper',.30,.36,-20),('pencil',-.26,-.20,-20)])
    F=photo('eden',.232,.174,(0,.03,.001),-3,seq=213); n=strip('ANTHONY EDEN',.0120,(-.02,-.052,.0035),-4); o=strip('NO SPYING.',.0260,(.020,-.110,.004),2,hl=True); pc,rp=redpencil(); P,sg=redline((-.085,-.1165,.0068),(.128,-.1020,.0068),rp,.0008,.0011); fo=Thing((.050,.055,.009),-6); fm=mat('fold2',(.020,.018,.018),.62,bump=[(700,.05)],spec=.25); fo.add(box((0,0,.002),(.21,.235,.006),fm,bev=.0015)); fo.add(box((.055,.121,.002),(.08,.020,.004),fm,bev=.001)); m6=strip('M.I.6',.0300,(0,0,0),0,hl=False); BK.remove(m6.e); m6.e.parent=fo.e; m6.e.location=(0,.0,.0052)
    c=dcam(35,4.5); a,b=fill(F,over=.92,dy=.08)
    K=[(0,(a.lerp(b,.05),b),0),(E['out'],(a,b),0),(E['out']+.75,vw((0,.005,0),.415,34,-5),-2),(E['no']-.05,vw((.0,.0,0),.395,33,-3),-1),(E['no']+.45,vw((.016,-.085,0),.300,36,2),1),(E['mi']-.35,vw((.02,-.092,0),.275,35,3),1),(E['mi']+.30,vw((.035,-.018,0),.43,33,-4),-2),(E['strike']+.1,vw((.034,-.022,0),.42,33,-4),-2),(E['end'],vw((.030,-.045,0),.345,33,-2),-1)]
    F.im.image_user.frame_offset=0
    def up(u,t,f):
        F.k.outputs[0].default_value=1-.88*sm((t-E['out'])/.7); n.slide(t,E['name'],(-.5,-.3),spin=20); mark(n,t,E['name']+.5); o.slide(t,E['no'],(.6,-.4),spin=-22); mark(o,t,E['no']+.55,.5); drawline(pc,P,sg,t,E['strike'],.42); fo.slide(t,E['mi'],(.15,.75),dur=.30,spin=24,lift=.16); camset(c,t,K,shake=.0035*math.exp(-abs(t-E['mi']-.30)*11))
    return up
# ---------------------------------------------------------------- the man
@shot('crabb',12)
def crabb():
    E=TJ['crabb']; BK.clear(); props(.0,18,66); clutter([('lamp',.10,.42),('can',.50,.24),('paper',-.40,.20,14),('paper',.52,-.10,-14)])
    A=photo('crabb.png',.150,.1996,(-.085,.0,.001),4); n=strip('BUSTER CRABB',.0135,(-.090,-.078,.0035),5); H=photo('hull.jpg',.235,.1732,(.155,.0,.003),-4); g=strip('GIBRALTAR',.0125,(.140,-.076,.0055),-3)
    sq,kk,im=imgmat('frog','frog',144); fr=grid('fr',H.w,H.h,sq,lambda x,y:.0016*((x/H.w*2)**2*(y/H.h*2)**2)+.0006*(x/H.w*2)**2,14); H.add(fr,(0,0,.0010)); kk.outputs[0].default_value=1; nt=sq.node_tree; out=[q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'][0]; sh=out.inputs[0].links[0].from_socket; tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); al=nt.nodes.new('ShaderNodeValue'); bk(al); nt.links.new(al.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(sh,mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0]); fr.visible_shadow=False
    c=dcam(35,4.5); a,b=fill(H,over=.90,dy=.05)
    K=[(0,vw((-.25,.15,0),.75,46,14),7),(E['name']+.15,vw((-.085,.0,0),.40,33,3),2),(E['gib']-.25,vw((-.080,-.004,0),.345,31,1),1),(E['gib']+.40,vw((.13,-.005,0),.42,33,-5),-2),(E['dive']-.15,vw((.14,-.003,0),.40,32,-6),-2),(E['dive']+.62,(a,b),0),(E['end'],(a.lerp(b,.05),b),0)]
    im.image_user.frame_start=1+int((E['dive']-.1)*24)
    def up(u,t,f):
        A.slide(t,E['photo'],(-.7,-.1)); n.slide(t,E['name'],(-.5,-.3),spin=-20); mark(n,t,E['name']+.45); H.slide(t,E['gib']-.12,(.7,.1),spin=-24); g.slide(t,E['gib']+.35,(.4,-.4),spin=18); mark(g,t,E['gib']+.75)
        H.k.outputs[0].default_value=.9*sm((t-E['dive'])/.55); al.outputs[0].default_value=sm((t-E['dive']-.28)/.42); camset(c,t,K)
    return up
@shot('age',9)
def age():
    E=TJ['age']; BK.clear(); props(.03,17,62,1.7); clutter([('lamp',-.34,.40),('paper',-.42,.12,14),('can',.55,.34)])
    A=photo('crabb.png',.150,.1996,(-.085,.0,.001),4); n=strip('BUSTER CRABB',.0135,(-.090,-.078,.0035),5); n.hl.scale=(n.hw,1,1); y=strip('14 YEARS LATER',.0125,(.035,.060,.004),-3); g=strip('AGE 47',.0230,(.048,.008,.0045),2)
    # ashtray, cigarette, smoke
    ax,ay=.245,.045
    def clear_(name,col,fres=1.45,glow=0,rough=.02):
        m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); t=nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*col,1); g=nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=rough; f=nt.nodes.new('ShaderNodeFresnel'); f.inputs[0].default_value=fres; x=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(f.outputs[0],x.inputs[0]); nt.links.new(t.outputs[0],x.inputs[1]); nt.links.new(g.outputs[0],x.inputs[2]); out=x.outputs[0]
        if glow: e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=glow; a=nt.nodes.new('ShaderNodeAddShader'); nt.links.new(out,a.inputs[0]); nt.links.new(e.outputs[0],a.inputs[1]); out=a.outputs[0]
        nt.links.new(out,o.inputs[0]); return m
    gl=clear_('glass',(.93,.94,.92),1.5); nn=72; C=lambda r,z,cx=ax,cy=ay,q=0:[(cx+r*(1+q*math.cos(24*2*math.pi*j/nn))*math.cos(2*math.pi*j/nn),cy+r*(1+q*math.cos(24*2*math.pi*j/nn))*math.sin(2*math.pi*j/nn),z) for j in range(nn)]
    br=mat('ash',(.26,.15,.055),.28,1,bump=[(60,.1)]); loft('tray',[C(.050,.0),C(.056,.004),C(.060,.018),C(.0585,.021),C(.055,.020),C(.050,.008),C(.002,.006)],br); asm=mat('ashes',(.20,.19,.18),1,bump=[(300,1)]); loft('ashh',[C(.030,.0064,ax-.01,ay-.01),C(.022,.0095,ax-.012,ay-.008),C(.008,.0120,ax-.012,ay-.006),C(.001,.0125,ax-.012,ay-.006)],asm)
    p0=V((ax-.012,ay-.006,.013)); d=V((.86,-.42,.16)).normalized(); wp=mat('cig',(.80,.78,.72),.8); tube('cig',[p0+d*.010,p0+d*.052],.0040,wp); tube('filt',[p0+d*.052,p0+d*.070],.00405,mat('flt',(.55,.33,.14),.8)); tube('casho',[p0,p0+d*.008],.0037,asm); em=mat('ember',(1,.2,.03),.9); q=em.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(1,.17,.02,1); q.inputs['Emission Strength'].default_value=14; tube('emb',[p0+d*.0075,p0+d*.0105],.0039,em); pl=light('POINT',p0+d*.009+V((0,0,.006)),.012,(1,.3,.08),.004); bk(pl.data)
    for ang in(200,250): e=V((math.cos(math.radians(ang)),math.sin(math.radians(ang)),0)); s=V((ax,ay,.011))+e*.030; tube('butt',[s,s+V((.7*math.sin(ang),.7*math.cos(ang),0))*.018],.0040,mat('flt2',(.45,.27,.12),.8))
    # whisky
    gx,gy=.375,.075; loft('tumbler',[C(.0335,0,gx,gy),C(.036,.003,gx,gy),C(.039,.085,gx,gy),C(.0380,.0868,gx,gy),C(.0368,.085,gx,gy),C(.0340,.012,gx,gy),C(.002,.010,gx,gy)],gl,False); wk=clear_('whisky',(.80,.34,.05),1.33,.035); loft('drink',[C(.0338,.0125,gx,gy),C(.0357,.040,gx,gy)],wk,False)
    light('AREA',(gx+.05,gy+.28,.14),2.2,(1,.75,.45),.12,(gx,gy,.03)); 
    # smoke: thin ribbons with soft edges, rising and curling
    smk=bpy.data.materials.new('smoke'); smk.use_nodes=True; nt=smk.node_tree; nt.nodes.clear(); o_=nt.nodes.new('ShaderNodeOutputMaterial'); tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['UV'],sx.inputs[0]); w1=math_(nt,'SINE',math_(nt,'MULTIPLY',sx.outputs[0],math.pi)); fa=math_(nt,'MULTIPLY',math_(nt,'POWER',w1,2.0),math_(nt,'POWER',math_(nt,'SUBTRACT',1.0,sx.outputs[1],True),1.2)); eM=nt.nodes.new('ShaderNodeEmission'); eM.inputs[0].default_value=(.75,.82,.95,1); nt.links.new(math_(nt,'MULTIPLY',fa,.13),eM.inputs[1]); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); ad=nt.nodes.new('ShaderNodeAddShader'); nt.links.new(eM.outputs[0],ad.inputs[0]); nt.links.new(tr.outputs[0],ad.inputs[1]); nt.links.new(ad.outputs[0],o_.inputs[0]); RB=[]
    for r in range(4):
        n_=70; o=mesh('smk',[(0,0,0)]*(2*(n_+1)),[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n_)],smk); uv=o.data.uv_layers.new()
        for l in o.data.loops: uv.data[l.index].uv=(l.vertex_index%2,(l.vertex_index//2)/n_)
        o.visible_shadow=False; o.visible_diffuse=False; RB.append((o,r,n_))
    c=dcam(42,3.2)
    K=[(0,vw((-.085,.0,0),.34,31,1),1),(E['later']-.1,vw((-.075,.0,0),.35,31,1),1),(E['later']+.35,vw((-.005,.015,0),.385,33,-2),-1),(E['smoke']-.25,vw((.012,.018,0),.37,33,-3),-1),(E['smoke']+.45,vw((.252,.040,.012),.26,56,-6),-1),(E['drink']-.10,vw((.262,.044,.014),.25,57,-7),-1),(E['drink']+.50,vw((.372,.074,.035),.27,66,-4),1),(E['end'],vw((.374,.074,.036),.225,69,2),1)]
    src=p0+d*.008+V((0,0,.004))
    def up(u,t,f):
        y.slide(t,E['later'],(.5,.4),spin=-18); mark(y,t,E['later']+.5); g.slide(t,E['age'],(.7,-.1),spin=22); mark(g,t,E['age']+.4,.4); pl.data.energy=.012*(1+.4*math.sin(t*2.1)); camset(c,t,K); cm=c.matrix_world.to_quaternion()@V((1,0,0)) if False else c.rotation_quaternion@V((1,0,0))
        for o,r,n_ in RB:
            co=[]
            for i in range(n_+1):
                v=i/n_; h=.30*v; a=(v*7+r*1.9-t*1.5); amp=.040*v**1.3; p=src+V((amp*math.sin(a)+.010*v*math.sin(a*2.3+r),amp*.7*math.cos(a*.8+r),h)); w=.0012+.013*v*(1+.4*math.sin(a*1.4+r)); co+=[p-cm*w,p+cm*w]
            for q_,v_ in zip(o.data.vertices,co): q_.co=v_
            o.data.update()
    return up
# ---------------------------------------------------------------- the lie on the chart
@shot('chart',7)
def chart():
    E=TJ['chart']; J=json.load(open(R+'/tex/chart.json')); BK.clear(); props(.0,19,70); W_=.84; H_=W_*J['H']; m,_,_=imgmat('ch','chart.jpg',rough=.8,coat=0,tint=(1,.97,.90)); wob=lambda x,y:.0020*(1+math.sin(x*13+1)*math.sin(y*11))+.0008*abs(math.sin(x*3.74*2)); grid('chart',W_,H_,m,wob,60,thick=.0004); P2=lambda q:V(((q[0]-.5)*W_,(.5*J['H']-q[1])*W_,0))
    clutter([('pencil',-.10,-.21,12),('can',.36,.22,1)]); rm=mat('pinh',(.60,.012,.010),.12,coat=1); sm_=mat('pins',(.7,.7,.7),.2,1)
    def pin(p,lean):
        e=bk(link(bpy.data.objects.new('pin',None))); d=V(lean).normalized(); tube('ps',[(0,0,0),d*.020],.0006,sm_).parent=e; bpy.ops.mesh.primitive_uv_sphere_add(radius=.0062,location=d*.024,segments=40,ring_count=24); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(rm); o.parent=e; p=p+V((0,0,wob(p.x,p.y))); return e,p,d
    A=pin(P2(J['srj']),(.25,-.1,1)); B=pin(P2(J['stokes']),(-.2,-.15,1)); s1=strip('HE DIVED HERE',.0090,A[1]+V((.066,-.020,.002)),3); s2=strip('THE NAVY SAID: HERE',.0092,B[1]+V((-.050,-.024,.002)),-3); th=mat('thread',(.42,.012,.012),.9,bump=[(3000,.5)]); a0=A[1]+A[2]*.012; b0=B[1]+B[2]*.012; n=40; PT=[a0.lerp(b0,i/n)+V((0,0,-.006*math.sin(math.pi*i/n))) for i in range(n+1)]; TH=[tube('th',[PT[i],PT[i+1]],.0007,th,2) for i in range(n)]
    c=dcam(40,4.0); mid=(A[1]+B[1])/2
    K=[(0,vw((.10,.10,0),.70,30,14),7),(E['ports']+.5,vw(A[1]+V((.03,0,0)),.32,44,6),2),(E['stokes']-.45,vw(A[1]+V((.012,-.003,0)),.29,44,5),2),(E['stokes']+.25,vw(B[1]+V((-.018,-.005,0)),.27,46,-7),-2),(E['miles']-.1,vw(B[1]+V((-.012,-.004,0)),.26,46,-8),-2),(E['miles']+.8,vw(mid,.50,36,0),0),(E['end'],vw(mid,.47,34,2),1)]
    def up(u,t,f):
        for (e,p,d),t0 in((A,E['ports']-.1),(B,E['stokes'])):
            v=max(0,min(1,(t-t0)/.22)); e.location=p+V((0,0,.22*(1-v**2)))+V((0,0,.0)) if v<1 else p; w=t-t0-.22; e.rotation_euler=(0,.22*math.exp(-w*10)*math.sin(w*42) if w>0 else 0,0)
        s1.slide(t,E['ports']+.25,(.4,.3),spin=16); mark(s1,t,E['ports']+.7); s2.slide(t,E['stokes']+.30,(-.5,-.2),spin=-18); mark(s2,t,E['stokes']+.75); s=sm((t-E['miles'])/.8)*n
        for i,o in enumerate(TH): o.hide_render=not(i<s)
        camset(c,t,K,shake=.0012*math.exp(-abs(t-E['stokes']-.22)*14))
    return up
# ---------------------------------------------------------------- everything on one desk, lights out
@shot('final',10)
def final():
    E=TJ['final']; BK.clear(); L=props(.0,21,78,1.5); clutter([('lamp',-.12,.47),('can',.56,.30),('paper',-.60,.22,16),('paper',.58,-.20,-16),('pencil',.10,-.30,8)])
    photo('khrushchev.jpg',.125,.160,(-.34,.13,.001),9,uv=(0,.03,1,.99)); strip('THE RUSSIANS',.0115,(-.34,.048,.0035),7); T=[]
    r=strip('KNEW',.0165,(-.335,.012,.0045),5); photo('eden.jpg',.125,.160,(.335,.12,.001),-8); photo('cruiser.png',.20,.1306,(-.20,-.13,.002),-7); q=photo('chart.jpg',.193,.140,(.21,-.12,.002),6); nv=strip('THE NAVY',.0115,(.215,-.195,.0045),5); n2=strip('KNEW',.0165,(.222,-.232,.0055),4); A=photo('crabb.png',.165,.2196,(0,.0,.004),-2); nm=strip('BUSTER CRABB',.0140,(0,-.088,.0065),-3); nm.hl.scale=(nm.hw,1,1); w=strip('NOBODY TOLD THE PUBLIC',.0150,(.0,-.142,.0075),1)
    c=dcam(35,5.6); e0=L.data.energy; bk(L.data)
    K=[(0,vw((-.335,.075,0),.34,34,9),4),(E['navy']-.15,vw((-.33,.070,0),.325,33,8),4),(E['navy']+.45,vw((.215,-.165,0),.35,33,-6),-3),(E['only']-.1,vw((.212,-.168,0),.335,32,-6),-3),(E['only']+.9,vw((.0,-.055,0),.44,31,0),0),(E['end'],vw((.0,-.01,0),.93,27,3),1)]
    def up(u,t,f):
        r.slide(t,E['russ'],(-.6,-.1),spin=18); mark(r,t,E['russ']+.4,.35); n2.slide(t,E['navyk'],(.6,-.2),spin=-18); mark(n2,t,E['navyk']+.4,.35); w.slide(t,E['told'],(.1,-.6),spin=14); mark(w,t,E['told']+.5,.9); off=t>E['off']; L.data.energy=0 if off else e0; camset(c,t,K)
    return up
def bake(frames,up,tot):
    s=bpy.context.scene
    for fr in range(min(frames)-1,max(frames)+3):
        up(min(1,max(0,fr/max(1,tot-1))),max(0,fr/24),fr)
        for o in BK:
            if isinstance(o,tuple): o[1].key_blocks[o[2]].keyframe_insert('value',frame=fr)
            elif isinstance(o,bpy.types.Node): o.outputs[0].keyframe_insert('default_value',frame=fr)
            elif isinstance(o,bpy.types.Light): o.keyframe_insert('energy',frame=fr)
            else:
                o.keyframe_insert('location',frame=fr); o.keyframe_insert('rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler',frame=fr); 
                if o.name.startswith('hl'): o.keyframe_insert('scale',frame=fr)
                if o.type=='CAMERA': o.data.keyframe_insert('dof.focus_distance',frame=fr)
def drun(name,frames,out,w,h,spp,sec):
    import time
    clear(); up=S[name][1](); tot=int(round(sec*24)); setup(w,h,spp,bounces=5); s=bpy.context.scene; s.cycles.transmission_bounces=8; s.render.use_motion_blur=True; s.render.motion_blur_shutter=.55; fr=frames(tot); still=len(fr)<12 and max(fr)-min(fr)>len(fr); 
    for f in fr:
        if still or f==fr[0]: bake([f] if still else fr,up,tot)
        s.frame_set(f); up(f/max(1,tot-1),f/24,f); s.cycles.seed=f; s.render.filepath=f'{out}/{name}_{f:04d}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('RT',name,f,round(time.time()-t,1),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=[float(x) for x in sys.argv[3].split(',')]; n=sys.argv[2]; os.makedirs(R+'/st',exist_ok=True); drun(n,lambda T:[int(x*24) for x in ts],R+'/st',960,540,14,TJ.get(n,{}).get('end',S[n][0])+.2)
    else: n,sec,a,b,o,q,w=sys.argv[1:8]; os.makedirs(o,exist_ok=True); drun(n,lambda T:list(range(int(a),min(int(b),T))),o,int(w),int(w)*9//16,int(q),float(sec))
