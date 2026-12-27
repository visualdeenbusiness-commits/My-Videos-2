# sets for the ice city and the Alaska earthquake (runs inside b3.py)
from mathutils import noise as NZ
HOOK=[]
def hook(o,fn):
    """fn(t, i, base) -> new vertex position; the mesh is rebuilt on every frame"""
    base=[v.co.copy() for v in o.data.vertices];HOOK.append((o,base,fn))
def run_hooks(f):
    t=(f-1)/FPS
    for o,b,fn in HOOK:
        for i,v in enumerate(o.data.vertices):v.co=fn(t,i,b[i])
        o.data.update()
def mesh(n,V_,F,m,smooth=True,uv=None):
    e=bpy.data.meshes.new(n);e.from_pydata(V_,[],F);e.materials.append(m)
    if smooth:
        for p in e.polygons:p.use_smooth=True
    if uv:
        u=e.uv_layers.new()
        for l in e.loops:u.data[l.index].uv=uv[l.vertex_index]
    e.update();return link(bpy.data.objects.new(n,e))
def nodes(m):return m.node_tree,m.node_tree.nodes['Principled BSDF']
def snowmat(n='snow',col=(.78,.85,.95),sc=1.2,bump=.55,rough=.75,sss=.0,dark=.72):
    m=mat(n,col,rough,spec=.35);t,b=nodes(m);c=t.nodes.new('ShaderNodeTexCoord');a=t.nodes.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=sc;a.inputs['Detail'].default_value=8;a.inputs['Roughness'].default_value=.62;t.links.new(c.outputs['Object'],a.inputs[0])
    f=t.nodes.new('ShaderNodeTexNoise');f.inputs['Scale'].default_value=sc*14;f.inputs['Detail'].default_value=4;t.links.new(c.outputs['Object'],f.inputs[0]);s=t.nodes.new('ShaderNodeMath');s.operation='MULTIPLY_ADD';s.inputs[1].default_value=.22;t.links.new(f.outputs[0],s.inputs[0]);t.links.new(a.outputs[0],s.inputs[2])
    u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.12/sc;t.links.new(s.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal'])
    k=t.nodes.new('ShaderNodeMix');k.data_type='RGBA';t.links.new(a.outputs[0],k.inputs[0]);k.inputs[6].default_value=(col[0]*dark,col[1]*dark,col[2]*dark*1.05,1);k.inputs[7].default_value=(*col,1);t.links.new(k.outputs[2],b.inputs['Base Color']);return m
def layered(n,stops,axis=2,wob=.25,wsc=.35,rough=.6,fine=0,emit=0):
    """cut face with layers by height: stops=[(z,(r,g,b))..] in object units"""
    m=mat(n,rough=rough);t,b=nodes(m);c=t.nodes.new('ShaderNodeTexCoord');g=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(c.outputs['Object'],g.inputs[0]);w=t.nodes.new('ShaderNodeTexNoise');w.inputs['Scale'].default_value=wsc;w.inputs['Detail'].default_value=6;t.links.new(c.outputs['Object'],w.inputs[0]);a=t.nodes.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=wob*2;t.links.new(w.outputs[0],a.inputs[0]);t.links.new(g.outputs[axis],a.inputs[2])
    lo,hi=stops[0][0],stops[-1][0];r=t.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=lo+wob;r.inputs[2].default_value=hi+wob;t.links.new(a.outputs[0],r.inputs[0]);p=t.nodes.new('ShaderNodeValToRGB');t.links.new(r.outputs[0],p.inputs[0]);E=p.color_ramp.elements
    while len(E)<len(stops):E.new(.5)
    for e,(z,q) in zip(E,stops):e.position=(z-lo)/(hi-lo);e.color=(*q,1)
    o=p.outputs[0]
    if fine:
        y=t.nodes.new('ShaderNodeTexNoise');y.inputs['Scale'].default_value=1;y.inputs['Detail'].default_value=7;mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.15*fine,.15*fine,2.6*fine);t.links.new(c.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],y.inputs[0]);k=t.nodes.new('ShaderNodeMix');k.data_type='RGBA';k.blend_type='OVERLAY';k.inputs[0].default_value=.85;t.links.new(o,k.inputs[6]);t.links.new(y.outputs[0],k.inputs[7]);o=k.outputs[2];u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=.5;u.inputs['Distance'].default_value=.05;t.links.new(y.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal'])
    t.links.new(o,b.inputs['Base Color'])
    if emit:t.links.new(o,b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=emit
    return m
def seawater(n,deep=(.006,.030,.045),sc=.5,bump=.35,rough=.07,alpha=1.):
    m=mat(n,deep,rough,spec=.6);t,b=nodes(m);c=t.nodes.new('ShaderNodeTexCoord');a=t.nodes.new('ShaderNodeTexNoise');a.noise_dimensions='4D';a.inputs['Scale'].default_value=sc;a.inputs['Detail'].default_value=7;a.inputs['Roughness'].default_value=.6;t.links.new(c.outputs['Object'],a.inputs[0]);u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.25/sc;t.links.new(a.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal']);a.inputs['W'].default_value=0;a.inputs['W'].keyframe_insert('default_value',frame=1);a.inputs['W'].default_value=6;a.inputs['W'].keyframe_insert('default_value',frame=600)
    if alpha<1:b.inputs['Alpha'].default_value=alpha
    return m
def moon(e=1.2,col=(.55,.70,1),d=(-.5,.4,-.75),ang=.03):
    l=light('SUN',(0,0,50),e,col,ang);l.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler();return l
def sky(c,s=1.):S.world.node_tree.nodes['Background'].inputs[0].default_value=(*c,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=s
def dome(hor=(.42,.34,.30),mid=(.13,.16,.23),top=(.025,.035,.065),cloud=(.30,.27,.28),amt=.55,s=1.):
    """evening sky with soft clouds"""
    t=S.world.node_tree;b=t.nodes['Background'];c=t.nodes.new('ShaderNodeTexCoord');g=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(c.outputs['Generated'],g.inputs[0]);p=t.nodes.new('ShaderNodeValToRGB');t.links.new(g.outputs[2],p.inputs[0]);E=p.color_ramp.elements;E.new(.12);E.new(.02)
    for e,(q,z) in zip(E,((0,hor),(.03,hor),(.16,mid),(.55,top))):e.position=q;e.color=(*z,1)
    mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.1,1.1,6.5);t.links.new(c.outputs['Generated'],mp.inputs[0]);n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.1;n.inputs['Detail'].default_value=8;n.inputs['Roughness'].default_value=.58;t.links.new(mp.outputs[0],n.inputs[0]);r=t.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.46;r.inputs[2].default_value=.72;r.inputs[4].default_value=amt;t.links.new(n.outputs[0],r.inputs[0]);k=t.nodes.new('ShaderNodeMix');k.data_type='RGBA';t.links.new(r.outputs[0],k.inputs[0]);t.links.new(p.outputs[0],k.inputs[6]);k.inputs[7].default_value=(*cloud,1);t.links.new(k.outputs[2],b.inputs[0]);b.inputs[1].default_value=s
def foamy(m,z0,z1,sc=1.4):
    """white foam where the water stands high"""
    t,b=nodes(m);c=t.nodes.new('ShaderNodeTexCoord');g=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(c.outputs['Object'],g.inputs[0]);a=t.nodes.new('ShaderNodeMapRange');a.inputs[1].default_value=z0;a.inputs[2].default_value=z1;t.links.new(g.outputs[2],a.inputs[0]);n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=9;n.inputs['Roughness'].default_value=.72;n.inputs['Distortion'].default_value=.8;t.links.new(c.outputs['Object'],n.inputs[0]);r=t.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.44;r.inputs[2].default_value=.60;t.links.new(n.outputs[0],r.inputs[0]);q=t.nodes.new('ShaderNodeMath');q.operation='MULTIPLY';t.links.new(a.outputs[0],q.inputs[0]);t.links.new(r.outputs[0],q.inputs[1]);k=t.nodes.new('ShaderNodeMix');k.data_type='RGBA';t.links.new(q.outputs[0],k.inputs[0]);k.inputs[6].default_value=b.inputs['Base Color'].default_value;k.inputs[7].default_value=(.70,.78,.82,1);t.links.new(k.outputs[2],b.inputs['Base Color']);h=t.nodes.new('ShaderNodeMapRange');t.links.new(q.outputs[0],h.inputs[0]);h.inputs[3].default_value=b.inputs['Roughness'].default_value;h.inputs[4].default_value=.8;t.links.new(h.outputs[0],b.inputs['Roughness']);return m
def haze(p,box,dens=.02,col=(.7,.8,1)):
    m=bpy.data.materials.new('hz');m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');v=t.nodes.new('ShaderNodeVolumePrincipled');v.inputs['Density'].default_value=dens;v.inputs['Color'].default_value=(*col,1);v.inputs['Anisotropy'].default_value=.35;t.links.new(v.outputs[0],o.inputs['Volume']);S.cycles.volume_bounces=0;S.cycles.volume_step_rate=4;return boxes('hz',[(*p,*box)],m)
def cyl(n,r,h,m,seg=24,p=(0,0,0),rot=(0,0,0),r2=None):
    b=bmesh.new();bmesh.ops.create_cone(b,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h)
    for f in b.faces:f.smooth=len(f.verts)==4
    e=bpy.data.meshes.new(n);b.to_mesh(e);b.free();e.materials.append(m);o=link(bpy.data.objects.new(n,e));o.location=p;o.rotation_euler=rot;return o
def par(o,E):o.parent=E;return o
def empty(n='e',p=(0,0,0)):e=link(bpy.data.objects.new(n,None));e.location=p;return e
# ------------------------------------------------------------------ the tunnel with the missile train (along +y)
def tunnel(L0=-14,L1=62,w=3.7,wall=4.2,ny=96,na=30,amp=.10):
    sn=snowmat('tw',(.70,.80,.93),.9,.9,dark=.62);P=[];n=na+1
    def prof(u):                                  # floor left -> wall -> arch -> wall -> floor right
        s=u*3
        if s<.8:return (-w,s/.8*wall*.72)
        if s>2.2:return (w,(3-s)/.8*wall*.72)
        a=PI-(s-.8)/1.4*PI;return (w*math.cos(a),wall*.72+2.5*math.sin(a))
    V_=[];F=[];UV=[]
    for j in range(ny+1):
        y=L0+(L1-L0)*j/ny
        for i in range(n):
            x,z=prof(i/na);q=NZ.noise(V((x*.45,y*.35,z*.45)))*amp*2+NZ.noise(V((x*1.6,y*1.3,z*1.6)))*amp;d=V((x,0,z-1.8)).normalized();V_.append((x+d.x*q,y,z+d.z*q));UV.append((i/na,y))
    for j in range(ny):
        for i in range(na):a=j*n+i;F.append((a,a+1,a+n+1,a+n))
    T=mesh('tun',V_,F,sn,uv=UV);fl=grid('floor',2*w+1,L1-L0,20,90,lambda u,v:.05*NZ.noise(V((u*9,v*60,0))),snowmat('fl',(.62,.70,.82),2.2,.8));fl.location=(0,(L0+L1)/2,0)
    wd=mat('slp',(.09,.055,.03),.8,bumpn=.3,scale=8);st=mat('rail',(.34,.34,.36),.28,1.);boxes('sl',[(0,L0+k*.75,.05,2.5,.24,.13) for k in range(int((L1-L0)/.75))],wd);boxes('rl',[(x,(L0+L1)/2,.17,.075,L1-L0,.13) for x in(-.75,.75)],st);rb=mat('rib',(.32,.33,.35),.4,.9)
    lm=mat('lamp',emit=(1,.80,.50),strength=16);N=[]
    for k,y in enumerate(range(int(L0)+3,int(L1),7)):
        ball('b',.10,lm,12,p=(0,y,wall*.72+2.1));l=light('POINT',(0,y,wall*.72+1.85),62,(1,.77,.48),.10);N.append(l)
    c=mat('cab',(.02,.02,.02),.6);boxes('cb',[(0,(L0+L1)/2,wall*.72+2.28,.03,L1-L0,.03),(-w+.35,(L0+L1)/2,2.6,.10,L1-L0,.10),(-w+.35,(L0+L1)/2,2.35,.06,L1-L0,.06)],c);return T,N
def missile(m,m2,m3):
    E=empty('ms');par(cyl('b',.62,7.2,m,32,(0,0,0),(PI/2,0,0)),E);par(cyl('n',.62,1.9,m2,32,(0,-4.55,0),(PI/2,0,0),.10),E);par(ball('t',.10,m2,16,p=(0,-5.5,0)),E);par(cyl('r1',.635,.16,m3,32,(0,-2.0,0),(PI/2,0,0)),E);par(cyl('r2',.635,.16,m3,32,(0,1.3,0),(PI/2,0,0)),E);par(cyl('z',.42,.6,m3,24,(0,3.8,0),(PI/2,0,0),.56),E);return E
def train(ncar=3):
    """nose of the locomotive at y=0, train goes towards -y"""
    E=empty('train');ol=mat('ol',(.075,.095,.055),.5,.2,bumpn=.05,scale=30);bk=mat('bk',(.015,.015,.016),.5,.4);wh=mat('wh',(.62,.64,.66),.35,.1);gr=mat('gr',(.10,.11,.12),.4,.4);hl=mat('hl',emit=(1,.93,.78),strength=60);yl=mat('yl',(.55,.33,.03),.5)
    par(boxes('loc',[(0,2.6,1.35,2.2,5.0,1.5),(0,3.9,2.45,2.1,1.9,1.1),(0,2.6,.62,2.4,5.6,.25),(0,-.05,.62,2.3,.25,.45)],ol,.06),E);par(boxes('win',[(0,2.93,2.62,1.7,.04,.55)],mat('gl',(.02,.03,.04),.1),.01),E);par(boxes('st',[(0,-.19,.62,2.3,.03,.16)],yl),E);par(boxes('g',[(0,.085,1.45,1.3,.03,.8)],bk),E)
    for x in(-.75,.75):par(cyl('h',.15,.08,hl,20,(x,.06,1.85),(PI/2,0,0)),E)
    l=light('SPOT',(0,-.35,1.85),1500,(1,.90,.72),.12,(0,-12,.6),62,.7);l.parent=E;W_=[]
    def wh_(y):
        for x in(-.75,.75):
            o=par(cyl('w',.38,.12,bk,24,(x,y,.42),(0,PI/2,0)),E);W_.append(o)
    for y in(1.0,2.2,3.4,4.6):wh_(y)
    for k in range(ncar):
        o=6.0+k*9.6;par(boxes('car',[(0,o+4.3,.78,2.3,9.0,.24),(0,o+1.2,1.05,1.7,.35,.45),(0,o+4.2,1.05,1.7,.35,.45),(0,o+7.2,1.05,1.7,.35,.45)],ol if k%2 else bk,.02),E);m=missile(wh,gr,bk);m.parent=E;m.location=(0,o+4.9,1.80)
        for y in(.9,2.0,6.7,7.8):wh_(o+y)
    return E
def soldier(p,h=1.8,yaw=0,col=(.025,.028,.022)):
    k=h/1.8;m=mat('sol',col,.9);L=[(0,0,1.66,.115,1,1,1.15),(0,0,1.72,.125,1.05,1.05,.7),(0,0,1.40,.16,1.35,.85,1),(0,0,1.18,.17,1.25,.85,1.2),(0,0,.95,.16,1.2,.85,1)]+[(s*.25,.0,1.36,.075,1,1,1.3) for s in(-1,1)]+[(s*.29,.02,1.10,.062,1,1,2.0) for s in(-1,1)]+[(s*.10,0,.62,.092,1,1,2.3) for s in(-1,1)]+[(s*.10,0,.26,.075,1,1,2.2) for s in(-1,1)]+[(s*.10,-.05,.06,.075,1,1.6,.7) for s in(-1,1)]
    o=link(bpy.data.objects.new('sol',blob('soldier',L,m,.03)));o.location=p;o.scale=(k,)*3;o.rotation_euler=(0,0,yaw);return o
def S_train(D,K):
    """a missile train comes through the ice and passes the camera"""
    sky((.004,.006,.012));tunnel();E=train(4);ps=K['pass_'];v=9.5;anim(E,D,lambda t:dict(l=(0,-2.4+v*(ps-t),0)));dust(D,(-3,-5,.4,3,22,5),150,.010,2.2,(.8,.9,1),v=.10)
    camera(D,[(0,look((2.45,-7.4,1.25),(-.2,14,2.3))),(ps,look((2.65,-6.2,1.35),(-.5,9,2.2)),'sm'),(D,look((2.75,-5.4,1.5),(-1.0,6.5,2.1)),'sm')],24,f=4,focus=lambda t,p:9.)
def S_squeeze(D,K):
    """the same tunnel, the walls come in around the standing train"""
    sky((.004,.006,.012));T,N=tunnel(amp=.13);E=train(3);E.location=(0,2.2,0);go=K['go'];nn=len(T.data.vertices)
    def f(t,i,b):
        u=sm((t-go)/(D-go-.2));q=NZ.noise(V((b.x*.35,b.y*.28,b.z*.5+5)));k=u*(.95+.55*q);x=b.x*(1-.33*k) if abs(b.x)>1 else b.x;z=b.z-(u*(1.75+1.5*q)*max(0,min(1,(b.z-1.4)/3.2)));x+=(-1 if b.x>0 else 1)*u*.16*NZ.noise(V((b.y*1.1,b.z*1.1,2)));return V((x,b.y,max(z,b.z*.35)))
    hook(T,f)
    for k,l in enumerate(N):
        val(l.data,D,lambda t,k=k:62*(1 if t<go+.5+k*.25 else (.15+.85*(math.sin(t*(23+k*7))>.2)) if t<D*.72+k*.1 else .35),'energy');z0=l.location.z;val(l,D,lambda t,z0=z0:z0-1.5*sm((t-go)/(D-go)),'location') if 0 else None
    R=random.Random(4);im=snowmat('chunk',(.75,.84,.95),3,.6)
    for k in range(70):
        b=ball('c',1,im,8,p=(0,0,-9));s=R.uniform(.03,.17);t0=go+.5+R.random()*(D-go-.8);x,y=R.uniform(-2.9,2.9),R.uniform(-3,13);z0=4.2
        anim(b,D,lambda t,t0=t0,x=x,y=y,s=s,z0=z0:dict(l=(x,y,max(s*.5,z0-4.9*max(0,t-t0)**2) if t>t0 else 40),r=(3*max(0,t-t0),2*max(0,t-t0),0),s=(s,s*.8,s*.7)))
    dust(D,(-3,-5,.4,3,14,5),200,.012,1.8,(.8,.9,1),v=.12);camera(D,[(0,look((2.3,-7.6,1.75),(-.3,8,2.0))),(D,look((.75,-5.6,1.65),(-.05,8,1.75)),'sm')],24,f=4,sway=.004,focus=lambda t,p:8.)
# ------------------------------------------------------------------ the network under the ice, seen from the air
def icecap(size=400,n=150,amp=2.4):
    return grid('cap',size,size,n,n,lambda u,v:amp*NZ.noise(V((u*7,v*7,3)))+amp*.25*NZ.noise(V((u*31,v*31,1))),snowmat('cap',(.42,.55,.78),.05,.7,dark=.7))
def netlines():
    L=[((0,-70),(0,70),0.)]                       # main line, then branches, then branches of branches
    for k in range(-6,7):
        y=k*10.5
        for s in(-1,1):
            ln=64-abs(k)*4.2+(k%3)*3;L.append(((0,y),(s*ln,y),.9+abs(k)*.16))
            for j in range(1,int(ln//12)+1):
                x=s*j*12
                for q in(-1,1):L.append(((x,y),(x,y+q*(3.4+(j+k)%3*.7)),1.9+abs(k)*.16+j*.10))
    return L
def glowline(a,b,t0,D,m,w=.55,z=3.2,T=1.3):
    dx,dy=b[0]-a[0],b[1]-a[1];ln=math.hypot(dx,dy);bm=bmesh.new();q=bmesh.ops.create_cube(bm,size=1)['verts']
    for v in q:v.co=V((v.co.x+.5,v.co.y,v.co.z))
    e=bpy.data.meshes.new('gl');bm.to_mesh(e);bm.free();e.materials.append(m);o=link(bpy.data.objects.new('gl',e));o.location=(a[0],a[1],z);o.rotation_euler=(0,0,math.atan2(dy,dx));T=T*max(.25,ln/70)
    for f in range(0,int(D*FPS)+3,2):on=1 if f/FPS>t0 else 0;o.scale=(max(.001,ln*out((f/FPS-t0)/T)),w*on+.0001,w*.5*on+.0001);o.keyframe_insert('scale',frame=f+1)
    o.visible_shadow=False;return o
def S_net(D,K):
    """tunnels spread under the ice cap at night, trains moving in them"""
    sky((.010,.016,.034));icecap();moon(.55);g=K['grow'];m=mat('gl',(0,0,0),emit=(1,.42,.085),strength=1.25);L=netlines();SPD=K.get('spread',2.6)/3.4
    for a,b,t0 in L:glowline(a,b,g+t0*SPD,D,m,.50 if a[0]==0 else .22)
    wh=mat('tr',emit=(.85,.95,1),strength=9);R=random.Random(3);tr=K['trains']
    for k in range(46):
        a,b,_=L[R.randrange(0,27)];o=ball('t',.50,wh,12);ph=R.random();sp=R.uniform(.05,.12)*R.choice((-1,1));o.visible_shadow=False
        anim(o,D,lambda t,a=a,b=b,ph=ph,sp=sp:(lambda u:dict(l=(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,3.6),s=max(.001,sm((t-tr)/.5))))(abs(((ph+sp*t)%2)-1)))
    c=light('POINT',(0,0,9),900,(1,.6,.25),2.);val(c.data,D,lambda t:100+900*sm((t-g)/2.5),'energy')
    camera(D,[(0,look((8,-34,13),(0,8,2))),(g+.3,look((9,-40,18),(0,8,2)),'sm'),(D,look((-14,-112,74),(0,2,0)),'sm')],28,f=None)
def jet():
    E=empty('jet');w=mat('jw',(.62,.65,.70),.3,.2);b=mat('jb',(.03,.08,.22),.35,.2);par(ball('f',1,w,40,(1.15,9.5,1.2)),E);par(ball('c',1,mat('jc',(.02,.02,.03),.1),20,(.75,1.3,.5),(0,7.6,.75)),E)
    def wing(P,z,m,th=.16):
        V_=[(x,y,z+d*th) for d in(-1,1) for x,y in P];n=len(P);F=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];return par(mesh('wg',V_,F,m,False),E)
    for s in(-1,1):wing([(0,1.8),(s*10,-3.6),(s*10,-4.9),(0,-2.3)],-.35,w);wing([(0,-8.0),(s*3.6,-9.9),(s*3.6,-10.8),(0,-9.6)],3.3,w,.09);par(cyl('en',.62,3.4,b,24,(s*1.75,-4.9,.75),(PI/2,0,0)),E)
    V_=[(x,y,z) for x in(-.10,.10) for y,z in((-5.6,.8),(-8.0,3.4),(-9.6,3.4),(-8.9,.6))];par(mesh('tl',V_,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],b,False),E);return E
def S_radar(D,K):
    """a plane looks through the ice with radar; straight lines light up below"""
    sky((.020,.034,.070));icecap(300,130,1.6);moon(1.5,(.70,.80,1),(-.6,.2,-.6));J=jet();v=11.;H=24.;y0=-34;pos=lambda t:y0+v*t;anim(J,D,lambda t:dict(l=(0,pos(t),H+.3*math.sin(t*1.3)),r=(.015*math.sin(t),.03*math.sin(t*.9),0)));light('AREA',(-18,-20,50),9000,(.7,.8,1),20,(0,10,20))
    m=bpy.data.materials.new('scan');m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');tr=t.nodes.new('ShaderNodeBsdfTransparent');em=t.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.25,.85,1,1);em.inputs[1].default_value=.10;ad=t.nodes.new('ShaderNodeAddShader');t.links.new(tr.outputs[0],ad.inputs[0]);t.links.new(em.outputs[0],ad.inputs[1]);t.links.new(ad.outputs[0],o.inputs[0])
    for k in range(7):
        q=(k-3)*.35;B=mesh('scan',[(0,-3,-1.2),(-22,-3+q,-H+1.2),(22,-3+q,-H+1.2)],[(0,1,2)],m,False);B.parent=J;B.visible_shadow=False
    bl=mat('sl',emit=(.35,.9,1),strength=10);sl=boxes('sweep',[(0,-3,-H+1.7,44,.22,.12)],bl);sl.parent=J;sl.visible_shadow=False
    X=[((0,-6),(0,40))]+[((0,y),(s*w,y)) for y,w in((-2,13),(4,15),(10,12),(16,16),(22,14),(28,15),(34,11)) for s in(-1,1)]+[((s*13,4),(s*13,16)) for s in(-1,1)];gm=mat('ln',(0,0,0),emit=(1,.48,.10),strength=1.6)
    for a,b in X:
        hy=(a[1]+b[1])/2 if a[0]!=b[0] else a[1];th=(hy+3-y0)/v
        if a[0]==b[0]:                             # line along the flight: grows with the sweep
            o=boxes('l',[(0,.5,0,.55,1,.2)],gm);o.location=(a[0],a[1],1.9);ln=b[1]-a[1]
            for f in range(0,int(D*FPS)+3,2):q_=min(ln,max(0,pos(f/FPS)-3-a[1]));o.scale=(.6 if q_>0 else .0001,max(.001,q_),1 if q_>0 else .0001);o.keyframe_insert('scale',frame=f+1)
        else:o=glowline(a,b,th,D,gm,.32,1.9,.9)
        o.visible_shadow=False
    camera(D,[(0,look((20,-52,33),(0,-20,18))),(D*.45,look((17,-24,38),(0,4,8)),'sm'),(D,look((3,-19,60),(0,17,0)),'sm')],28,f=None)
# ------------------------------------------------------------------ the drill
def S_drill(D,K):
    """down the hole through almost a mile of ice, to the ground"""
    hit=K['hit'];Z=-150.;sky((.02,.035,.06));ic=layered('ice',[(Z-4,(.015,.05,.12)),(Z*.7,(.03,.12,.26)),(Z*.35,(.10,.28,.48)),(Z*.1,(.35,.58,.78)),(0,(.75,.87,.97)),(2,(.9,.95,1))],wob=1.2,wsc=.12,rough=.55,fine=.8,emit=.14);gd=layered('gnd',[(Z-12,(.03,.02,.013)),(Z-5,(.085,.052,.028)),(Z-1.5,(.12,.08,.045)),(Z+1,(.10,.08,.06))],wob=.3,wsc=.4,rough=.95,fine=1.4)
    for x in(-1,1):boxes('w',[(x*11.6,2.5,Z/2,22,5,-Z)],ic)
    boxes('bk',[(0,7.2,Z/2,46,4.4,-Z)],ic);G=grid('gr',46,14,140,46,lambda u,v:.45*NZ.noise(V((u*18,v*5,2)))+.12*NZ.noise(V((u*70,v*20,4))),gd);G.location=(0,0,Z);tm=mat('tw',(.05,.032,.018),.9);R=random.Random(5)
    for k in range(46):
        o=cyl('tw',R.uniform(.010,.026),R.uniform(.25,.8),tm,6,(R.uniform(-9,9),R.uniform(-3.5,1.5),Z+R.uniform(.1,.35)),(PI/2+R.uniform(-.5,.5),R.uniform(-.4,.4),R.uniform(0,6)))
    st=mat('st',(.42,.43,.45),.25,1.);bs=mat('br',(.45,.28,.10),.3,1.);E=empty('dr');par(cyl('p',.34,170,st,28,(0,0,86.6)),E);par(cyl('h',.52,2.0,bs,28,(0,0,.9)),E)
    for k in range(16):par(cyl('j',.40,.45,bs,28,(0,0,4+k*7)),E)
    for k in range(8):a=k/8*2*PI;q=par(boxes('t',[(0,0,0,.16,.10,.5)],st,.02),E);q.location=(.46*math.cos(a),.46*math.sin(a),-.15);q.rotation_euler=(0,0,a)
    zd=lambda t:Z+.35+(148*(1-io(t/hit)*1.0) if t<hit else 0);zz=lambda t:Z+.4+149*(1-sm(t/hit)**.9) if t<hit else Z+.35-.25*sm((t-hit)/.8);anim(E,D,lambda t:dict(l=(0,0,zz(t)),r=(0,0,t*9 if t<hit+.8 else (hit+.8)*9)))
    L=light('AREA',(-3,-8,0),900,(.80,.90,1),4.,(0,0,-2));L2=light('POINT',(1.8,-2.6,0),260,(1,.75,.45),.3);anim(L,D,lambda t:dict(l=(-4,-8,zz(t)+5)));anim(L2,D,lambda t:dict(l=(2.0,-3.0,zz(t)+1.2)))
    dm=mat('chip',(.10,.07,.045),.9);im=mat('ich',(.7,.85,1),.2)
    for k in range(80):
        o=ball('c',1,dm if k%3 else im,6,p=(0,0,-999));a=R.uniform(0,2*PI);vx,vy,vz=R.uniform(.8,3.2)*math.cos(a),R.uniform(.8,3.2)*math.sin(a)-.8,R.uniform(1.5,5.5);t0=hit+R.random()*.35;s=R.uniform(.03,.11)
        anim(o,D,lambda t,vx=vx,vy=vy,vz=vz,t0=t0,s=s:(lambda q:dict(l=(vx*q,vy*q,max(Z+.2,Z+.4+vz*q-4.9*q*q)) if q>0 else (0,0,-999),r=(q*5,q*4,0),s=s))(min(t-t0,1.6)))
    cam=lambda t:look((3.6,-8.4,zz(t)+2.6-.6*sm((t-hit+1)/1.5)),(0,0,zz(t)+1.6-.6*sm((t-hit+1)/1.5)));n=int(D*10);camera(D,[(k/10,cam(k/10)) for k in range(n+3)],30,f=5.6,focus=lambda t,p:8.7)
# ------------------------------------------------------------------ the jars in the freezer
def S_jars(D,K):
    """glass jars with frozen soil at the back of a dark freezer, a torch finds them"""
    sky((.003,.005,.010));mt=mat('shelf',(.30,.33,.36),.35,.9,bumpn=.05,scale=60);fr=snowmat('frost',(.66,.76,.88),9,.6);boxes('sh',[(0,.10,-.01,1.8,.62,.02),(0,.10,.50,1.8,.62,.02),(0,.43,.25,1.8,.02,.56)],mt);f=grid('fr',1.8,.60,120,40,lambda u,v:.006*max(0,NZ.noise(V((u*18,v*8,1)))+.15),fr);f.location=(0,.10,.001);g=mat('glass',(.06,.075,.08),.04,spec=.6);t,b=nodes(g);b.inputs['Alpha'].default_value=.16;lid=mat('lid',(.40,.41,.42),.3,1.)
    so=layered('soil',[(0,(.020,.010,.005)),(.06,(.062,.032,.014)),(.10,(.034,.018,.009)),(.17,(.10,.060,.034))],wob=.012,wsc=22,rough=.95,fine=9);tw=mat('tw',(.10,.06,.03),.9);R=random.Random(7)
    for k,(x,y) in enumerate(((-.42,.12),(-.18,.07),(.06,.11),(.31,.06),(.55,.14))):
        cyl('j',.072,.21,g,48,(x,y,.107));cyl('s',.066,.135-.018*(k%3),so,40,(x,y,.07-.009*(k%3)));cyl('l',.075,.022,lid,48,(x,y,.222));cyl('fz',.0735,.05,fr,48,(x,y,.026)) if k%2 else None
        for q in range(7):a=R.uniform(0,6.28);cyl('t',.0014,R.uniform(.02,.05),tw,6,(x+.068*math.cos(a),y-abs(.068*math.sin(a)),R.uniform(.05,.12)),(R.uniform(.4,2.6),R.uniform(-.8,.8),a))
    bx=mat('box',(.22,.15,.085),.85,bumpn=.1,scale=30);boxes('bx',[(-.80,.16,.10,.24,.28,.2),(-.80,.18,.255,.22,.24,.10),(.83,.20,.13,.20,.22,.26)],bx,.004);l=light('SPOT',(-.5,-1.1,.55),13,(1,.93,.80),.02,(0,0,0),26,.5);l.rotation_mode='QUATERNION'
    for f_ in range(0,int(D*FPS)+3):
        t=f_/FPS;u=sm((t-.2)/(K['find']-.2));p=V((-.75+.9*u+.02*math.sin(t*2.3),.1,.13+.05*(1-u)+.012*math.sin(t*3.1)));l.location=(-.45+.45*u,-1.05,.50);l.rotation_quaternion=(p-l.location).to_track_quat('-Z','Y');l.keyframe_insert('location',frame=f_+1);l.keyframe_insert('rotation_quaternion',frame=f_+1)
    light('AREA',(.4,-.9,.9),1.2,(.45,.65,1),.6,(0,.1,.1));dust(D,(-.6,-.6,.02,.7,.0,.45),90,.0014,1.6,(.8,.9,1),v=.02);camera(D,[(0,look((-.55,-.80,.24),(-.45,.1,.12))),(K['find'],look((.02,-.62,.20),(.08,.1,.11)),'sm'),(D,look((.09,-.46,.155),(.10,.1,.10)),'sm')],38,f=3.5,focus=lambda t,p:.11-p.y-.06)
def S_secret(D,K):
    """the secret plan slides into the light of a desk lamp"""
    table(tint=(.30,.24,.22));desklight(10);dust(D,(-.3,-.3,.05,.4,.3,.4),60,.0007,2.5,v=.01);prop('book_encyclopedia_set_01',(-.55,.30,0),(0,0,.25),1.);prop('round_spectacles',(.24,.10,.003),(0,0,-.5),1.) if K.get('sp') else None
    F=paper('folder',.235,.31,curl=.002,seed=8,rough=.6);drop(F,D,K['at'],(-.02,.0,.001),.07,h=.16,dx=(.02,-.45),spin=-.25,T=.5);P=paper('plan',.212,.274,curl=.004,seed=9,rough=.6);drop(P,D,K['open'],(.015,.0,.006),-.03,h=.14,dx=(.35,-.15),spin=.4,T=.45)
    camera(D,[(0,look((-.10,-.42,.42),(-.02,.0,0))),(K['open']-.1,look((-.02,-.30,.36),(-.01,.02,0)),'sm'),(D,look((.02,-.13,.20),(.015,.062,.004)),'sm')],35,f=5.6)
# ------------------------------------------------------------------ Alaska: plates, sea floor, harbour, clay
def slabs(D,K,water=True):
    """cut through the coast (x to the right = inland). returns nothing; everything moves by hook"""
    snap=K['snap'];st0=K.get('stick',0);d0,d1=-9,9;up=lambda t:out((t-snap)/.55) if t>snap else 0;pre=lambda t:sm((t-st0)/(snap-st0-.1)) if t<snap else 1
    Lx,Rx=-60.,62.;nx=122;xs=[Lx+(Rx-Lx)*i/nx for i in range(nx+1)];trench=-16.
    top0=lambda x:-7.5 if x<trench else -7.5+4.6*sm((x-trench)/16)+3.6*sm((x-4)/10)+ (6.2*max(0,NZ.noise(V((x*.11,3.3,0)))+.32)*sm((x-15)/12))
    def lift(x,t):
        b=math.exp(-((x-(trench+7))/8.5)**2);s=math.exp(-((x-(trench+27))/10.)**2);p=pre(t);u=up(t);wob=(.10*math.sin(t*46+x*.7)*math.exp(-(t-snap)*1.1) if t>snap else 0)*(1 if x>trench else .4);return (-1.7*b+.9*s)*p*(1-u)+(2.3*b-.8*s)*u+wob
    slip=lambda x,t:(0 if x<trench else (1.25*pre(t)*(1-up(t))-1.1*up(t))*math.exp(-((x-trench)/40)**2))
    plate=lambda x:-7.6-(0 if x<trench-6 else 1.0*(x-trench+6)**2/62 if x<trench+10 else (256/62.)+(x-trench-10)*.516)   # top of the ocean plate
    crust=layered('crust',[(-46,(.05,.022,.016)),(-24,(.12,.055,.035)),(-12,(.20,.12,.075)),(-5,(.26,.19,.13)),(0,(.17,.15,.10)),(2.2,(.12,.11,.09)),(4.2,(.52,.57,.65)),(7,(.80,.86,.93))],wob=1.3,wsc=.22,rough=.9,fine=.55);oc=layered('ocp',[(-60,(.03,.02,.018)),(-20,(.06,.05,.05)),(-8,(.10,.095,.10))],wob=1.,wsc=.2,rough=.85,fine=.7)
    V_=[];F=[];n=nx+1;K_=[]
    ix=[i for i,x in enumerate(xs) if x>=trench-1];m=len(ix)
    for r,(yy,kind) in enumerate(((d0,'b'),(d0,'t'),(d1,'t'),(d1,'b'))):
        for i in ix:x=xs[i];z=top0(x) if kind=='t' else min(plate(x)+.12,top0(x)-.05);V_.append((x,yy,z));K_.append((kind,x))
    for r in range(3):
        for i in range(m-1):a=r*m+i;F.append((a,a+1,a+m+1,a+m))
    # fine top surface for the land
    C=mesh('cont',V_,F[:m-1],crust,False);ny=26;V2=[];F2=[]
    for j in range(ny+1):
        for i in ix:x=xs[i];y=d0+(d1-d0)*j/ny;V2.append((x,y,top0(x)+(1.6*NZ.noise(V((x*.24,y*.30,1)))*sm((x-13)/9) if 0<j else 0)*min(1,j/3)+.10*NZ.noise(V((x*.9,y*.9,2)))))
    for j in range(ny):
        for i in range(m-1):a=j*m+i;F2.append((a,a+1,a+m+1,a+m))
    T=mesh('ctop',V2,F2,crust)
    hook(C,lambda t,i,b:V((b.x+slip(b.x,t)*(1 if K_[i][0]=='t' else .8),b.y,b.z+lift(b.x,t)*(1 if K_[i][0]=='t' else .75))));hook(T,lambda t,i,b:V((b.x+slip(b.x,t),b.y,b.z+lift(b.x,t))))
    V3=[];F3=[];nn=len(xs)
    for y,o in((d0,-7.),(d0,0),(d1,0)):
        for x in xs:V3.append((x,y,plate(x)+o))
    for r in range(2):
        for i in range(nn-1):a=r*nn+i;F3.append((a,a+1,a+nn+1,a+nn))
    O=mesh('ocean plate',V3,F3,oc,True);oc_=[v.co.copy() for v in O.data.vertices];mv=lambda t:.55*pre(t)+1.7*up(t);t_,b_=nodes(oc);
    for nd in t_.nodes:
        if nd.type=='MAPPING':nd.inputs['Location'].default_value=(0,0,0);val(nd.inputs['Location'],D,lambda t:(-.5*mv(t),0,0))
    # heat and mantle
    hm=layered('mant',[(-60,(.9,.16,.02)),(-34,(.30,.035,.012)),(-20,(.05,.014,.01))],wob=3,wsc=.10,rough=.9,emit=.35);boxes('mant',[(0,d0+2.2+7,-44,130,14,60)],hm)
    gl=mat('fault',(0,0,0),emit=(1,.22,.03),strength=0);fx=[x for x in xs if trench-1<x<30];Vf=[];Ff=[]
    for x in fx:Vf+=[(x,d0-.03,plate(x)-.10),(x,d0-.03,plate(x)+.16)]
    for i in range(len(fx)-1):a=i*2;Ff.append((a,a+2,a+3,a+1))
    fo=mesh('fault',Vf,Ff,gl,False);val(nodes(gl)[1].inputs['Emission Strength'],D,lambda t:1.0*pre(t)**2 if t<snap else 5*math.exp(-(t-snap)*1.3)+.9)
    if water:
        wx=170;W0,W1=-60.,16.;H=lambda x,t:(0 if t<snap else (lambda q:2.5*math.exp(-((x-(trench+7+0*q))/8.)**2)*math.exp(-q*1.9)+1.55*sm(q/.8)*math.exp(-((x-(trench+4-8.5*q))/5.)**2)+(1.55+.55*sm(q/2.6))*sm(q/.8)*math.exp(-((x-(trench+10+6.4*q))/(4.6-.7*min(2,q)))**2)-.55*sm(q/.8)*math.exp(-((x-(trench+7))/9)**2))(t-snap));wm=foamy(seawater('sea',(.010,.055,.075),.45,.30),.8,2.4,1.6);ws=mat('side',(.012,.075,.10),.12,spec=.5);nodes(ws)[1].inputs['Alpha'].default_value=.80;ny=20;Vw=[];Fw=[];n1=wx+1
        for j in range(ny+1):
            for i in range(n1):x=W0+(W1-W0)*i/wx;Vw.append((x,d0+(d1-d0)*j/ny,0))
        for j in range(ny):
            for i in range(wx):a=j*n1+i;Fw.append((a,a+1,a+n1+1,a+n1))
        Ws=mesh('wtop',Vw,Fw,wm);hook(Ws,lambda t,i,b:V((b.x,b.y,H(b.x,t)+.06*math.sin(b.x*1.3+t*2+b.y*.5)+.05*math.sin(b.y*1.7-t*1.6+b.x*.6))))
        Vs=[(W0+(W1-W0)*i/wx,d0-.01,0) for i in range(n1)]+[(W0+(W1-W0)*i/wx,d0-.01,-9) for i in range(n1)];Fs=[(i+n1,i+n1+1,i+1,i) for i in range(wx)]
        def side(t,i,b):
            if i<n1:return V((b.x,b.y,H(b.x,t)+.06*math.sin(b.x*1.3+t*2+b.y*.5)+.05*math.sin(b.y*1.7-t*1.6+b.x*.6)))
            x=b.x;z=(top0(x)+lift(x,t)) if x>=trench-1 else plate(x);return V((x,b.y,min(z,H(x,t)-.01)))
        hook(mesh('wside',Vs,Fs,ws,False),side)
    return top0,lift
def shaker(cm,D,t0,amp,dec=1.6):
    for f in range(int(t0*FPS)+1,int(D*FPS)+3):
        a=amp*math.exp(-(f/FPS-t0)*dec);S.frame_set(f+1);cm.location=cm.location.copy()+V((a*math.sin(f*2.9),0,a*math.cos(f*3.7)));cm.keyframe_insert('location',frame=f+1)
def slablight():
    dome((.34,.36,.40),(.12,.17,.25),(.02,.03,.06),(.26,.28,.32),.5);moon(2.6,(1,.80,.62),(.55,.55,-.55),.05);light('AREA',(-10,-60,20),26000,(.75,.85,1),30,(0,0,-6));light('AREA',(-50,30,30),15000,(.5,.65,1),25,(0,0,0))
def S_floor(D,K):
    slablight();slabs(D,K);cm=camera(D,[(0,look((-30,-44,9),(-10,0,-3.5))),(K['snap'],look((-24,-38,7.5),(-8,0,-3.0)),'sm'),(D,look((-8,-41,9),(2,0,-1.5)),'sm')],32,f=None);shaker(cm,D,K['snap'],.45)
def S_plates(D,K):
    slablight();slabs(D,K,True);cm=camera(D,[(0,look((-40,-66,24),(0,0,-6))),(K['snap']-.1,look((-14,-54,10),(-1,0,-6.0)),'sm'),(D,look((-4,-60,14),(2,0,-5)),'sm')],32,f=None);shaker(cm,D,K['snap'],.7,1.2)
def hull(L=30.,B=4.2,H=3.0,m=None,m2=None):
    """liberty ship, about 135 m -> 30 units, waterline at z=0"""
    E=empty('ship');n=40;V_=[];F=[]
    def half(u):return B/2*(min(1,(1-(1-min(1,u/.16))**2.2) if u<.16 else 1)*min(1,(1-(1-min(1,(1-u)/.14))**2.0) if u>.86 else 1))
    P=[(-1.0,.0),(-1.0,.72),(-.6,.98),(.6,1.),(1,1.)]
    for i in range(n+1):
        u=i/n;hb=max(.03,half(u));sh=.55*abs(u-.5)**2*4;y=(u-.5)*L
        ring=[(k*hb*s,z*(H*.42) if z<0 else z*H*.62+sh*(z>0)) for s,z in ((0,-1),(.8,-1),(.97,-.6),(1,.5),(1.03,1)) for k in(1,)]
        V_+=[(x,y+(.9*max(0,z/H) if u>.9 else 0),z) for x,z in ring]+[(-x,y+(.9*max(0,z/H) if u>.9 else 0),z) for x,z in ring[1:]]
    q=9
    for i in range(n):
        a,b=i*q,(i+1)*q
        for k in range(4):F.append((a+k,a+k+1,b+k+1,b+k))
        idx=[0,5,6,7,8]
        for k in range(4):F.append((b+idx[k],b+idx[k+1],a+idx[k+1],a+idx[k]))
        F.append((a+4,a+8,b+8,b+4))
    F+= [(0,5,6,7,8,4,3,2,1)];o=par(mesh('hull',V_,F,m,False),E);w=mat('sw',(.58,.60,.60),.5);bf=mat('bf',(.36,.24,.10),.6);dk=mat('dk',(.10,.06,.04),.8);z0=H*.62
    par(boxes('sup',[(0,-1,z0+.7,3.4,4.2,1.4),(0,-1,z0+1.9,3.0,3.2,1.0),(0,-.6,z0+2.8,3.4,1.6,.8)],w,.05),E);par(boxes('win',[(x,.24,z0+2.85,.28,.05,.3) for x in(-1.3,-.8,-.3,.3,.8,1.3)]+[(s*1.71,y,z0+.8,.03,.24,.24) for s in(-1,1) for y in(-2.6,-1.9,-1.2,-.5,.2)],mat('wl',emit=(1,.72,.35),strength=5)),E);par(cyl('fun',.55,2.0,bf,24,(0,-1.7,z0+4.0)),E);par(cyl('ft',.57,.35,mat('ft',(.02,.02,.02),.6),24,(0,-1.7,z0+4.9)),E)
    for y in(9.6,4.4,-7.2):par(cyl('m',.13,6.6,bf,12,(0,y,z0+3.4)),E);par(boxes('bm',[(0,y,z0+4.6,2.6,.12,.12)],bf),E);[par(cyl('d',.06,5.2,bf,8,(s*.9,y+d*1.7,z0+2.8),(d*-.72,0,0)),E) for s in(-1,1) for d in(-1,1)]
    par(boxes('ht',[(0,y,z0+.18,2.2,2.6,.35) for y in(11.4,7.2,2.4,-4.9,-9.6)],dk,.03),E);return E
def S_harbor(D,K):
    """the shore slides away under the dock, the water leaves, the ship drops, then the water throws it up"""
    go,back=K['slide'],K['back'];dome();moon(1.9,(1,.62,.42),(.75,.45,-.30),.04);light('AREA',(-30,-40,40),16000,(.55,.68,1),25,(0,0,0));light('AREA',(20,-30,16),3500,(1,.75,.5),14,(4,0,0))
    # x: sea on the left, land on the right. ship lies along y beside the dock at x=0
    bed=lambda x,y:-9.5+8.9*sm((x+16)/24)+1.6*sm((x-6)/8)+.5*NZ.noise(V((x*.16,y*.16,0)))+.14*NZ.noise(V((x*.7,y*.7,3)))
    sl=lambda t:max(0,t-go);gone=lambda x,y,t:sm(sl(t)/1.9-(.35+.02*abs(y)-.04*x))*math.exp(-((x-3.0)/6.0)**2)*math.exp(-(y/24)**4)
    gd=layered('bed',[(-14,(.05,.045,.045)),(-4,(.10,.085,.07)),(-.6,(.13,.11,.085)),(.4,(.34,.36,.38)),(1.6,(.72,.77,.84))],wob=.4,wsc=.25,rough=.75,fine=.5);nx,ny=120,80;G=grid('bed',72,90,nx,ny,lambda u,v:bed(72*(u-.5),90*(v-.5)),gd);hook(G,lambda t,i,b:V((b.x-2.8*gone(b.x,b.y,t),b.y,b.z-6.2*gone(b.x,b.y,t))))
    W0=1.
    def lev(x,y,t):
        dr=sm((t-go-.25)/1.7);bk=sm((t-back)/1.1);z=-6.6*dr*(1-bk)*sm((x+30)/14)
        if t>back:q=t-back;c=-34+33*q;z+=(6.4*math.exp(-((x-c)/(6.5+q))**2)+3.0*bk*math.exp(-q*.25))*(.8+.35*NZ.noise(V((y*.10,q*.7,4))))
        z+=.8*dr*NZ.noise(V((x*.18+t*1.6,y*.18,t*.8)))*(1 if t>go else 0)+.09*math.sin(x*1.1+t*2.1)+.08*math.sin(y*.9-t*1.7);return z
    wt=foamy(seawater('hs',(.020,.055,.070),.35,.55,.10),.75,3.6,.9);Wm=grid('sea',72,90,150,110,None,wt);hook(Wm,lambda t,i,b:V((b.x,b.y,lev(b.x,b.y,t))))
    wd=mat('wd',(.12,.085,.055),.8,bumpn=.3,scale=5);wd2=mat('wd2',(.26,.10,.07),.75,bumpn=.2,scale=6);rf=mat('rf',(.40,.44,.50),.7);R=random.Random(2);Dk=[]
    for k in range(11):                           # dock in pieces, each breaks by itself
        y=(k-5)*3.6;E=empty('d');par(boxes('p',[(3.0,0,1.05,3.6,3.5,.28)]+[(x,q,-1.6,.26,.26,5.2) for x in(1.6,3.,4.4) for q in(-1.2,1.2)],wd,.02),E);tt=go+.35+.10*abs(k-5)+R.random()*.35;rx,ry=R.uniform(-.5,.5),R.uniform(.35,1.0)
        if k in(2,3,4,7,8):par(boxes('h',[(3.5,0,2.25,2.3,3.4,2.1)],wd2 if k<6 else wd,.03),E);par(boxes('r',[(3.5,0,3.4,2.7,3.6,.18)],rf),E)
        anim(E,D,lambda t,y=y,tt=tt,rx=rx,ry=ry:(lambda q:dict(l=(-1.6*q*q*.6,y,-3.4*min(2.2,q)**2*.9),r=(rx*min(1.4,q)*.6,-ry*min(1.4,q)*.7,0)))(max(0,t-tt)))
    boxes('pier',[(9,0,1.15,9,3.2,.26)]+[(x,q,-.4,.24,.24,3) for x in(6,8,10,12) for q in(-1.2,1.2)],wd,.02)
    for k in range(26):                           # the little town
        x,y=R.uniform(15,33),R.uniform(-36,36);h=R.uniform(1.0,1.7);z=bed(x,y);c=mat(f'h{k%5}',[(.30,.09,.06),(.40,.38,.32),(.12,.17,.20),(.33,.25,.12),(.22,.23,.24)][k%5],.8);boxes('b',[(x,y,z+h/2,R.uniform(1.8,2.8),R.uniform(1.8,3.),h)],c,.02);boxes('r',[(x,y,z+h+.1,3.,3.1,.22)],rf,.05);boxes('w',[(x-1.45,y+q,z+h*.55,.03,.35,.35) for q in(-.6,.5)],mat('wl2',emit=(1,.68,.30),strength=4))
    mt=grid('mt',240,70,150,40,lambda u,v:46*v**.8*max(0,.55+.75*NZ.noise(V((u*7,v*2.2,5)))+.35*NZ.noise(V((u*17,v*6,2)))),layered('mtn',[(-2,(.045,.05,.055)),(9,(.075,.08,.09)),(17,(.45,.50,.58)),(40,(.80,.85,.92))],wob=5,wsc=.09,rough=.9,fine=.2));mt.rotation_euler=(0,0,-PI/2);mt.location=(68,0,-2)
    Sh=hull(m=layered('hull',[(-1.4,(.20,.045,.030)),(-.1,(.20,.045,.030)),(.02,(.05,.055,.06)),(2.4,(.075,.08,.085))],wob=.02,wsc=.5,rough=.45))
    def ship(t):
        sx=-1.6
        if t<back+.55:dr=sm((t-go-.3)/1.5);z=-4.5*dr;q=t-go;j=math.exp(-abs(t-go-1.75)*4);return dict(l=(sx-1.0*dr,1.5*dr,z+.25*j*math.sin(t*40)*(t>go)),r=(.10*dr*math.sin(q*3.0) if t>go else 0,(-.42*dr*math.sin(min(PI*.9,max(0,q-.6)*1.5)))+.012*math.sin(t*1.2),.0+.08*dr))
        q=t-back-.55;u=out(q/.9);z=-4.5+(4.5+6.8)*u-(3.6*sm((q-.8)/1.2));return dict(l=(sx-1+6.*u,1.5+3*u,z),r=(.20*math.sin(q*2.6+.3)*math.exp(-q*.15),.62*math.sin(q*2.3)*math.exp(-q*.12)-.1*math.exp(-q),.08+.35*u))
    anim(Sh,D,ship);sm_=mat('foam',(.75,.82,.88),.9)
    for k in range(420):                          # spray when the wave arrives
        o=ball('f',1,sm_,6,p=(0,0,-99));x,y=R.uniform(-6,7),R.uniform(-20,20);t0=back+.55+(x+6)/30+R.random()*.35;vx,vz=R.uniform(3,11),R.uniform(5,15);s=R.uniform(.025,.085)
        anim(o,D,lambda t,x=x,y=y,t0=t0,vx=vx,vz=vz,s=s:(lambda q:dict(l=(x+vx*q,y,1.5+vz*q-4.9*q*q) if 0<q<2.6 else (0,0,-99),s=s))(t-t0))
    cm=camera(D,[(0,look((-26,-34,9.5),(1,2,2.2))),(go,look((-23,-29,8.2),(1,2,1.6)),'sm'),(back,look((-21,-25,7.6),(0,2,-.6)),'sm'),(back+1.2,look((-23,-29,9.4),(1,2,3.4)),'sm'),(D,look((-24,-31,10),(3,3,3.2)),'sm')],30,f=None);shaker(cm,D,go,.16,.35)
def S_clay(D,K):
    """a street of houses on a cliff; the wet clay layer under it turns to liquid and everything slides to the sea"""
    go=K['go'];dome((.55,.50,.46),(.24,.29,.37),(.07,.10,.17),(.50,.48,.48),.6);moon(2.2,(1,.82,.66),(-.55,.45,-.42),.04);light('AREA',(-26,-40,30),12000,(.60,.72,1),22,(0,0,0));R=random.Random(11)
    soil=layered('sl',[(-6,(.060,.075,.085)),(-2.2,(.075,.095,.105)),(-2.0,(.105,.135,.15)),(-1.0,(.115,.145,.16)),(-.85,(.13,.085,.05)),(-.18,(.10,.062,.035)),(-.08,(.70,.76,.84)),(.2,(.82,.87,.94))],wob=.07,wsc=.9,rough=.85,fine=1.6);nx,ny=9,5;w=4.2;cm_=[mat(f'hc{k}',c,.7,bumpn=.1,scale=12) for k,c in enumerate(((.36,.33,.28),(.20,.27,.32),(.40,.16,.10),(.38,.30,.14),(.28,.29,.30)))];rf=mat('rf',(.66,.71,.78),.8);wl=mat('wl',emit=(1,.70,.33),strength=3.2);tk=mat('tk',(.045,.032,.024),.9);lf=mat('lf',(.018,.032,.022),.95)
    M=dict(w=None,r=rf)
    for i in range(nx):                           # blocks: i=0 at the sea side (x small)
        for j in range(ny):
            cx,cy=(i)*w,(j-ny/2+.5)*w;x0=cx-w/2;a=[(x0+R.uniform(-.0,.0),cy-w/2),(x0+w,cy-w/2),(x0+w,cy+w/2),(x0,cy+w/2)];E=empty('blk',(cx,cy,0));fix=i>=nx-2
            n=8;V_=[];F=[];b=boxes('s',[(0,0,-3.0,w-.02,w-.02,6.0)],soil,.03);b.parent=E
            if (i+j)%2==0 and i<nx-1 or fix and j%2:
                h=house(dict(w=cm_[(i*3+j)%5],r=rf),wl,17);h.parent=E;h.location=(R.uniform(-.3,.3),R.uniform(-.3,.3),0);h.rotation_euler=(0,0,R.choice((0,PI/2,PI))+R.uniform(-.1,.1))
                for c in list(h.children):
                    if c.name.startswith(('t','r.')) and 0:pass
            for q in range(R.randrange(0,3)):
                x,y=R.uniform(-1.9,1.9),R.uniform(-1.9,1.9);s=R.uniform(.6,1.05);par(cyl('tr',.07*s,.8*s,tk,8,(x,y,.4*s)),E);[par(cyl('lf',(.62-.15*q2)*s,1.0*s,lf,9,(x,y,(1.0+.55*q2)*s),(0,0,0),.02),E) for q2 in range(3)]
            dl=i*.16+abs(j-2)*.10+R.random()*.22;D_=(1.35*(nx-2-i)+1.5)*R.uniform(.85,1.2);dz=-R.uniform(.9,3.2)*(1 if i<nx-3 else .8);ax,ay,az=R.uniform(-.34,.34),R.uniform(-.40,.18),R.uniform(-.25,.25)
            if fix:continue
            anim(E,D,lambda t,cx=cx,cy=cy,dl=dl,D_=D_,dz=dz,ax=ax,ay=ay,az=az:(lambda u,s:dict(l=(cx-D_*u+.05*s*math.sin(t*37+cx),cy+.05*s*math.cos(t*33+cy)+1.2*az*u,dz*u+.05*s*math.sin(t*41+cy)),r=(ax*u,ay*u,az*u)))(sm((t-go-dl)/3.6),sm((t-go+1.2)/.4)*(1-sm((t-go-5)/2))))
    mud=layered('mud',[(-9,(.05,.065,.075)),(-3,(.075,.095,.10))],wob=.5,wsc=.3,rough=.35,fine=.8);g=grid('mud',70,60,90,70,lambda u,v:-5.2+.7*NZ.noise(V((u*14,v*12,0)))+(1.2*sm((u-.55)/.25)),mud);g.location=(4,0,0);sea=grid('sea',120,120,60,60,None,seawater('sw',(.02,.06,.08),.25,.4,.10));sea.location=(-66,0,-4.4);boxes('land',[(nx*w+18,0,-3.02,42,80,6)],soil)
    for k in range(26):x,y=nx*w+R.uniform(1,24),R.uniform(-34,34);s=R.uniform(1,1.8);cyl('tr',.07*s,.8*s,tk,8,(x,y,.4*s));[cyl('lf',(.62-.15*q2)*s,1.0*s,lf,9,(x,y,(1.0+.55*q2)*s),(0,0,0),.02) for q2 in range(3)]
    dust(D,(-12,-14,-3,26,10,4),80,.05,.5,(.8,.8,.85),v=.3);cm=camera(D,[(0,look((-15,-24,6.5),(9,-1,-1.2))),(go,look((-13,-23,6.2),(9,-1,-1.4)),'sm'),(D,look((-19,-29,15.5),(7.5,0,-2)),'sm')],30,f=None);shaker(cm,D,max(0,go-1.2),.10,.28)
