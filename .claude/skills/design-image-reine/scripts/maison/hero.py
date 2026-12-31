import sys
FL,FX,FZ,FF=12.5,-.15,1.38,1.45; V=sys.argv[5] if len(sys.argv)>5 else 'a'
from vlib import *
w,h,spp,name=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
s=reset(w,h,spp); s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.2; s.world.node_tree.nodes['Background'].inputs[0].default_value=(1,.72,.52,1); s.world.node_tree.nodes['Background'].inputs[1].default_value=.15
s.cycles.max_bounces=10; s.cycles.transparent_max_bounces=16
D=decor('vin/fond.png',9,FL,x=FX,z=FZ,force=FF); D.visible_glossy=False
CAPS['grenat']=((.022,.002,.005),.30,.15)
VINS['cypres']=('bordeaux','noir','grenat',.60,1.61)
bouteille('cypres',*((-1.16,-1.68,-.90),(math.radians(-41),math.radians(20),math.radians(5)),1.81))
def verre_teinte(col,alpha,rough=.05):
    m=bpy.data.materials.new('vt'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); t=N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*col,1); g=N.new('ShaderNodeBsdfPrincipled'); g.inputs['Base Color'].default_value=(*[c*.6 for c in col],1); g.inputs['Roughness'].default_value=rough; g.inputs['Coat Weight'].default_value=1
    lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; ad=N.new('ShaderNodeMath'); ad.operation='ADD'; ad.use_clamp=True; L.new(lw.outputs[1],ad.inputs[0]); ad.inputs[1].default_value=alpha; mx=N.new('ShaderNodeMixShader'); L.new(ad.outputs[0],mx.inputs[0]); L.new(t.outputs[0],mx.inputs[1]); L.new(g.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0]); return m
def arche(x,y,z,larg,haut,prof,mat,vitre,rot=(0,0,0),pli=0):
    """ruban en arche : montée, demi-cercle, descente ; vitre pâle à l'intérieur"""
    r=larg/2; pts=[(-r,k/14*(haut-r)) for k in range(14)]+[(-math.cos(math.pi*k/40)*r,haut-r+math.sin(math.pi*k/40)*r*1.12) for k in range(41)]+[(r,(1-k/14)*(haut-r)) for k in range(1,15)]
    v=[];f=[];n=14
    for i,(a,b) in enumerate(pts):
        t=i/(len(pts)-1); d=prof*(.30+.95*math.sin(math.pi*t)**.8)
        for k in range(n+1): u=k/n; v.append((a+pli*math.sin(u*2.6)*(1-t)*1.0,-d/2+d*u,b))
    for i in range(len(pts)-1): f+=[(i*(n+1)+k,i*(n+1)+k+1,(i+1)*(n+1)+k+1,(i+1)*(n+1)+k) for k in range(n)]
    me=bpy.data.meshes.new('a'); me.from_pydata(v,[],f); me.polygons.foreach_set('use_smooth',[True]*len(f)); o=obj(me,mat,(x,y,z),rot); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.022; m=o.modifiers.new('b','BEVEL'); m.width=.007; m.segments=2; m=o.modifiers.new('u','SUBSURF'); m.levels=m.render_levels=1
    if vitre:
        me=bpy.data.meshes.new('v'); me.from_pydata([(a*.99,0,b) for a,b in pts],[],[tuple(range(len(pts)))]); obj(me,vitre,(x,y,z),rot)
sang=verre_teinte((.62,.045,.07),.50); noir=verre_teinte((.15,.008,.022),.94,.10); pale=verre_teinte((1,.90,.84),.10); rose=verre_teinte((.98,.86,.81),.02)
arche(-1.55,3.2,-1.9,2.35,4.95,1.3,sang,pale,(0,math.radians(17),math.radians(-20)),.10)
arche(1.10,-1.5,-1.6,2.2,3.95,1.15,noir,rose,(0,math.radians(8),math.radians(14)),-.12)
soie(satin(),(.95,-3.0,.02),2.6,lambda u:.38+.95*u**1.5+.10*math.sin(u*5),1.7,3.4,.17,seed=1.3)
area((4.6,3.6,4.2),(0,0,1.4),2.6,300,(1,.74,.54),1.0); area((-4.2,-2.4,3.6),(0,0,1.4),2.6,170,(1,.90,.80),4); area((-1.2,2.8,4.8),(-.2,0,2.2),1.6,170,(1,.82,.64)); area((2.2,-5.5,1.6),(0,0,1.2),1.2,26,NEUT,3)
area((.9,-6.2,2.6),(1.2,-3,.4),1.5,60,(1,.66,.62),.8)
for i,l in enumerate([o for o in bpy.data.objects if o.type=='LIGHT']):
    if i in ((1,) if V=='a' else (1,2)): l.visible_glossy=False
cam((-.05,-9.2,1.75),(.42,0,1.52),86); out(name)
