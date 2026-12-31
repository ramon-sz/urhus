import sys
from vlib import *
k,w,h,spp,name=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
s=reset(w,h,spp); s.view_settings.look='AgX - Medium High Contrast'; s.cycles.max_bounces=14; s.cycles.transmission_bounces=12
bg=s.world.node_tree.nodes['Background']
def monde(c,f): bg.inputs[0].default_value=(*c,1); bg.inputs[1].default_value=f
def lathe(p,mat,loc=(0,0,0),n=12,rot=(0,0,0),lis=True):
    e=bpy.data.objects.new('E',None); bpy.context.collection.objects.link(e); e.location=loc; e.rotation_euler=rot; return tour(lisse(p,n) if lis else p,mat,e),e
def cristal():
    m=plain((1,1,1),.0); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value=1; b.inputs['IOR'].default_value=1.47; return m
def liquide(col,rough=0):
    m=plain(col,rough); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value=1; b.inputs['IOR'].default_value=1.34; return m
def bois(col=(.30,.145,.06)):
    m=plain(col,.55); N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(9,9,.7); L.new(tc.outputs['Object'],mp.inputs[0]); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; nz.inputs['Detail'].default_value=8; L.new(mp.outputs[0],nz.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.72; r.color_ramp.elements[0].color=(*[c*.42 for c in col],1); r.color_ramp.elements[1].color=(*[c*1.45 for c in col],1); L.new(nz.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.02; L.new(nz.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def barrique(loc,rot,mats):
    """axe Z ; douelles séparées, cercles de fer, fond en planches"""
    e=bpy.data.objects.new('E',None); bpy.context.collection.objects.link(e); e.location=loc; e.rotation_euler=rot; R=lambda z:.29+.075*(1-(z/.475)**2); bo,fe,fo=mats; v=[];f=[];nd=30
    for d in range(nd):
        a0,a1=2*math.pi*d/nd+.006,2*math.pi*(d+1)/nd-.006
        for i in range(17):
            z=-.475+.95*i/16
            for q in range(5): a=a0+(a1-a0)*q/4; r=R(z)-(.004 if q in(0,4) else 0); v.append((math.cos(a)*r,math.sin(a)*r,z))
        o=d*85
        for i in range(16): f+=[(o+i*5+q,o+i*5+q+1,o+i*5+q+6,o+i*5+q+5) for q in range(4)]
    me=bpy.data.meshes.new('b'); me.from_pydata(v,[],f); me.polygons.foreach_set('use_smooth',[True]*len(f)); obj(me,bo).parent=e
    tour([(R(z)-.012,z) for z in [-.47+.94*i/20 for i in range(21)]],plain((.03,.015,.008),1),e)
    for z in(-.455,-.36,-.18,.18,.36,.455): tour([(R(z-.02)+.001,z-.02),(R(z-.02)+.006,z-.019),(R(z+.02)+.006,z+.019),(R(z+.02)+.001,z+.02)],fe,e)
    for sg in(-1,1):
        tour([(R(.475),sg*.475),(R(.475)-.022,sg*.475),(R(.475)-.024,sg*.44)],fo,e)
        for q in range(7):
            x=-.27+q*.0785; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); m=bpy.data.meshes.new('p'); bm.to_mesh(m); ym=(max(.01,.268**2-(x+.036)**2))**.5; o=obj(m,fo,(x+.036,0,sg*.436)); o.scale=(.0765,2*ym,.012); o.parent=e
if k.startswith('b_'):   # bouteille détourée
    s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; monde((1,.82,.66),.45); s.view_settings.exposure=.2
    bouteille(k[2:],(0,0,0),(0,0,math.radians(6)))
    area((3.2,2.6,2.6),(0,0,1.5),1.3,230,(1,.72,.46),3.4); area((-3.4,-1.8,2.0),(0,0,1.5),1.1,150,(1,.93,.86),3.8); area((1.3,-5,2.4),(0,0,1.2),1.6,36,NEUT,1.6); area((-1.2,3,3.4),(0,0,1.6),1.2,70,(1,.8,.62),2)
    cam((0,-13,1.35),(0,0,1.60),136 if h/w>1.9 else 110)
elif k.startswith('f_'):  # contre-plongée pour la fiche
    s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; monde((1,.82,.66),.45); s.view_settings.exposure=.2
    bouteille(k[2:],(-.03,-1.4,-.63),(math.radians(-43),math.radians(2.5),math.radians(7)),1.42)
    area((3.4,2.6,2.8),(0,0,1.2),1.3,250,(1,.72,.46),3.4); area((-3.6,-2.6,2.6),(0,-.5,1),1.1,170,(1,.93,.86),3.8); area((1.3,-5.5,2.2),(0,0,.8),1.6,40,NEUT,1.6); area((-1.2,3.4,4.2),(0,.6,1.8),1.2,90,(1,.8,.62),2)
    cam((0,-10,1.25),(0,0,1.0),118)
elif k=='mur':   # enduit clair, ombre de branches
    monde((1,.86,.76),.42); m=plain((.62,.50,.42),.9); N=m.node_tree.nodes; nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=7; nz.inputs['Detail'].default_value=9; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.06; m.node_tree.links.new(nz.outputs[0],bp.inputs['Height']); m.node_tree.links.new(bp.outputs[0],N['Principled BSDF'].inputs['Normal'])
    me=bpy.data.meshes.new('m'); me.from_pydata([(-9,0,-6),(9,0,-6),(9,0,8),(-9,0,8)],[],[(0,1,2,3)]); obj(me,m)
    fe=feuille((.05,.07,.02),.1); rr=random.Random(5)
    for b in range(6):
        x0,z0,a=rr.uniform(.2,4.2),rr.uniform(2.2,4.6),rr.uniform(-2.75,-2.0)
        v=[];f=[]
        for q in range(13):
            t=(q+rr.uniform(-.3,.3))/12; px=x0+math.cos(a)*t*2.6; pz=z0+math.sin(a)*t*2.6-.5*t*t; sd=1 if q%2 else -1; an=a+sd*rr.uniform(.45,1.05); L_=rr.uniform(.75,1.15)*(1-.35*t); n=len(v); c,sn=math.cos(an),math.sin(an)
            v+=[(px,0,pz),(px+c*L_*.5-sn*.15*L_,.05,pz+sn*L_*.5+c*.15*L_),(px+c*L_,0,pz+sn*L_),(px+c*L_*.5+sn*.15*L_,.05,pz+sn*L_*.5-c*.15*L_)]; f.append((n,n+1,n+2,n+3))
        me=bpy.data.meshes.new('fe'); me.from_pydata(v,[],f); o=obj(me,fe,(1.4,-1.7-rr.random()*.9,.8)); o.visible_camera=False
    soleil(.75+math.pi/2+.35,.42,9,(1,.78,.56)); cam((0,-9,1.4),(0,0,1.4),62)
elif k=='chai':
    monde((.5,.25,.1),.05); mats=(bois(),plain((.12,.11,.10),.45,1),bois((.36,.19,.085))); st=fabric('microfibre',(.20,.13,.085),2.2,'Object',1); s.view_settings.exposure=.5
    for i in range(9):
        for sg in(-1,1):
            for q in range(2): barrique((sg*(1.42+.08*q),1.0+i*.86,.40+q*.70),(math.radians(90),0,math.radians(90)),mats)
    v=[];f=[];n=40;m=60
    for j in range(m+1):
        for i in range(n+1): a=math.pi*i/n; rib=.16 if j%6==0 else 0; v.append((math.cos(a)*(2.55-rib),-3+j*.27,1.0+math.sin(a)*(1.75-rib)))
    f=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m) for i in range(n)]
    me=bpy.data.meshes.new('v'); me.from_pydata(v,[],f); obj(me,st)
    for sx in(-2.55,2.55): me=bpy.data.meshes.new('w'); me.from_pydata([(sx,-3,0),(sx,14,0),(sx,14,1.05),(sx,-3,1.05)],[],[(0,1,2,3)]); obj(me,st)
    me=bpy.data.meshes.new('s'); me.from_pydata([(-3,-3,0),(3,-3,0),(3,14,0),(-3,14,0)],[],[(0,1,2,3)]); obj(me,plain((.09,.055,.035),.35))
    me=bpy.data.meshes.new('s'); me.from_pydata([(-3,12.8,0),(3,12.8,0),(3,12.8,3),(-3,12.8,3)],[],[(0,1,2,3)]); obj(me,st)
    for i in range(5): area((0,.9+i*2.5,2.45),(0,.9+i*2.5,0),.34,62,(1,.60,.27))
    area((-1.0,-1.6,1.9),(1.4,1.2,.7),.8,34,(1,.72,.45)); cam((-.42,-1.55,1.12),(.30,4,.92),30)
elif k=='raisin':
    monde((.45,.50,.22),.5); m=plain((.055,.022,.075),.38); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value=.4; b.inputs['Subsurface Radius'].default_value=(.3,.08,.12); b.inputs['Subsurface Scale'].default_value=.12
    N=m.node_tree.nodes; L=m.node_tree.links; nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.6; nz.inputs['Detail'].default_value=6; tc=N.new('ShaderNodeTexCoord'); oi=N.new('ShaderNodeObjectInfo'); va=N.new('ShaderNodeVectorMath'); L.new(tc.outputs['Object'],va.inputs[0]); L.new(oi.outputs['Random'],va.inputs[1]); L.new(va.outputs[0],nz.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.42; r.color_ramp.elements[1].position=.72; r.color_ramp.elements[0].color=(.040,.010,.045,1); r.color_ramp.elements[1].color=(.20,.17,.33,1); L.new(nz.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=40,ring_count=24); g=bpy.context.object.data; bpy.data.objects.remove(bpy.context.object); g.polygons.foreach_set('use_smooth',[True]*len(g.polygons)); g.materials.append(m); rr=random.Random(8); P=[]
    for t in range(6000):
        z=rr.uniform(-1.75,.75); R=.80*(max(0,(z+1.9)/2.7))**.55*(1 if z<.35 else 1-(z-.35)*.9); a=rr.uniform(0,6.283); q=rr.uniform(.55,1); p=Vector((math.cos(a)*R*q,math.sin(a)*R*q,z)); rad=rr.uniform(.165,.20)
        if all((p-o).length>(rad+ra)*.86 for o,ra in P): P.append((p,rad)); o=obj(g,None,p,(rr.uniform(0,6),rr.uniform(0,6),0)); o.scale=(rad,rad,rad*1.06)
    fe=feuille((.13,.17,.025),.5,.3)
    for lx,ly,lz,rx,rz,sc in((-.75,.5,.95,1.15,.5,1.5),(.8,.65,.75,1.2,-.6,1.7),(.05,-.25,1.12,.75,.1,1.25),(-1.5,1.6,-.3,1.3,1,2),(1.6,1.8,-.9,1.4,-.4,2.2)):
        v=[(0,0,0)];n=60
        for i in range(n): a=2*math.pi*i/n; ro=.62+.22*math.cos(5*a)+.05*math.cos(25*a); v.append((math.sin(a)*ro,math.cos(a)*ro,.10*math.cos(5*a)-.18*ro*ro))
        me=bpy.data.meshes.new('l'); me.from_pydata(v,[],[(0,i+1,(i+1)%n+1) for i in range(n)]); o=obj(me,fe,(lx,ly,lz),(rx,0,rz)); o.scale=(sc*.8,)*3; mm=o.modifiers.new('s','SUBSURF'); mm.levels=mm.render_levels=2
    decor('vin/g_rangs.png',9,15,force=.75); area((3,3,3),(0,0,-.2),1.2,430,(1,.76,.42)); area((-3.4,-3,1.6),(0,0,-.3),1.8,110,(1,.93,.85)); cam((.2,-7,.0),(0,0,-.35),72,.45)
elif k in('verre','flutes','carafe'):
    monde((.35,.16,.08),.18); cr=cristal(); s.view_settings.exposure=.35
    me=bpy.data.meshes.new('t'); me.from_pydata([(-9,-6,0),(9,-6,0),(9,7,0),(-9,7,0)],[],[(0,1,2,3)]); obj(me,bois((.12,.05,.024)))
    me=bpy.data.meshes.new('t'); me.from_pydata([(-14,7,-4),(14,7,-4),(14,7,12),(-14,7,12)],[],[(0,1,2,3)]); obj(me,plain((.085,.032,.020),.9))
    if k=='verre':
        ext=[(.36,0),(.37,.012),(.20,.035),(.05,.07),(.038,.2),(.036,.75),(.06,.92),(.22,1.02),(.40,1.22),(.47,1.50),(.44,1.80),(.37,2.12),(.335,2.30)]; inn=[(.325,2.30),(.36,2.10),(.43,1.80),(.458,1.50),(.39,1.23),(.21,1.04),(0,.985)]
        lathe(ext+inn[:1],cr); lathe(inn,cr); lathe([(0,.988),(.205,1.045),(.385,1.235),(.452,1.45),(.450,1.52),(0,1.522)],liquide((.36,.006,.014)))
        bouteille('rousses',(1.15,1.9,0)); c=((.1,-7.6,1.75),(.12,0,1.42),92)
    elif k=='flutes':
        for x,y in((-.34,0),(.42,.45)):
            ext=[(.29,0),(.30,.01),(.15,.03),(.035,.06),(.03,.85),(.07,1.0),(.155,1.25),(.185,1.65),(.17,2.15),(.155,2.45)]; inn=[(.148,2.45),(.163,2.14),(.177,1.65),(.147,1.27),(.05,1.04),(0,1.0)]
            lathe(ext+inn[:1],cr,(x,y,0)); lathe(inn,cr,(x,y,0)); lathe([(0,1.004),(.048,1.046),(.143,1.28),(.173,1.65),(.166,2.02),(0,2.022)],liquide((1,.70,.28)),(x,y,0))
            rr=random.Random(3+int(x*9)); 
            for q in range(120): a=rr.uniform(0,6.28); R=.145*rr.random()**.5; bpy.ops.mesh.primitive_uv_sphere_add(radius=rr.uniform(.003,.008),segments=10,ring_count=6,location=(x+math.cos(a)*R*.8,y+math.sin(a)*R*.8,rr.uniform(1.25,2.0))); bpy.context.object.data.materials.append(plain((1,.95,.8),.05))
        bouteille('soir',(-1.35,2.1,0)); c=((0,-7.8,1.9),(.05,0,1.62),92)
    else:
        ext=[(.70,.0),(.78,.05),(.80,.16),(.66,.42),(.36,.78),(.20,1.15),(.15,1.55),(.17,1.95),(.27,2.18)]; inn=[(.255,2.18),(.155,1.95),(.135,1.55),(.185,1.14),(.345,.77),(.645,.41),(.775,.16),(.70,.04),(0,.05)]
        lathe(ext+inn[:1],cr); lathe(inn,cr); lathe([(0,.055),(.70,.045),(.768,.16),(.70,.34),(.60,.47),(0,.472)],liquide((.34,.006,.014))); c=((.1,-7.6,1.7),(0,0,1.02),84)
    area((2.6,4.6,3.4),(0,0,1.3),2.2,300,(1,.66,.36)); area((-3.4,1.4,2.6),(0,0,1.4),.7,120,(1,.82,.62),3); area((2.2,-3.5,3),(0,0,1.2),.8,20,NEUT,2)
    for x,z,q in((-2.6,3.0,.34),(-1.5,3.7,.22),(2.4,2.6,.4),(3.3,3.6,.26),(1.3,4.2,.2),(-3.5,2.0,.3)):
        m=bpy.data.materials.new('e'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.52,.20,1); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=5; bpy.ops.mesh.primitive_uv_sphere_add(radius=q*.25,location=(x,6,z)); bpy.context.object.data.materials.append(m)
    cam(*c,.22)
elif k=='couchee':
    monde((1,.76,.58),.35); soie(satin(),(0,.9,-.55),7,lambda u:2.6,5.5,7,.30,seed=5,rot=(math.radians(-62),0,0)); bouteille('pierre',(-1.35,-.75,.12),(math.radians(8),math.radians(72),math.radians(12)),1.0)
    area((3.4,2.5,3.6),(0,0,.4),1.6,330,(1,.74,.5),.7); area((-3.4,-2,3),(0,0,.4),1.6,110,NEUT,2.6); cam((.25,-6.0,4.6),(.15,-.35,.35),72)
out(name)
