"bow with the ship's name"
from shots4 import *
@sc('bowname')
def bowname(v):
    lib.MURK.update(DAWN,k=.0085); T=append('ship.blend'); s,us=sea(); refog(); murk_world(1.0); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); S=bpy.context.scene
    m=mat('nm',(.62,.64,.62),.45,.1,bump=[(60,.2)],var=((.25,.20,.15),6,.55,.8)); W='ОРДЖОНИКИДЗЕ'; x=99.0; h=1.25
    f=bpy.data.fonts.load(f'{R}/tex/LiberationSans-Bold.ttf')
    X=x-14.6; P=[]
    for i,ch in enumerate(W):
        xx=X+i*1.22; ok,p,n,_,o,_m=S.ray_cast(dg,V((xx,-40,7.4)),V((0,1,0)))
        P.append((round(xx,1),ok,tuple(round(q,2) for q in p),o.name if o else '',tuple(round(q,2) for q in n)))
        if not ok: continue
        cu=bpy.data.curves.new('l','FONT'); cu.body=ch; cu.font=f; cu.size=h*1.35; cu.extrude=.05; cu.bevel_depth=.012; cu.align_x='CENTER'; cu.align_y='CENTER'; ob=bpy.data.objects.new('l',cu); S.collection.objects.link(ob); cu.materials.append(m); n=n if n.y<0 else -n; z=n.normalized(); xa=V((0,0,1)).cross(z).normalized(); ya=z.cross(xa); from mathutils import Matrix; M=Matrix((xa,ya,z)).transposed().to_4x4(); M.translation=p+z*.03; ob.matrix_world=M
    print(P); light('AREA',(140,-70,60),90000,(.85,.93,1),30,(92,0,7)); refog(); c=cam((0,0,1),(0,1,0),30)
    def up(u,t): us(t); aim(c,lv((98,-22,2.4),(93.5,-17.5,4.6),sm(u)),lv((88,0,7.4),(90.9,0,7.5),sm(u))) if v=='a' else aim(c,lv((81,-11,5.4),(98.5,-7.8,6.0),sm(u)),lv((85,0,7.7),(96.8,0,7.6),sm(u)))
    return up
if __name__=='__main__': run()
