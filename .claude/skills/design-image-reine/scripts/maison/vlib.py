"""Vignoble, bouteilles, satin et soie. Images de travail dans ./vin/"""
import sys, os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
from scene import *
import bmesh, os
def warp(m,f): pass
def terre(x,y): return 1.6*math.sin(x*.021+1)+1.2*math.sin(y*.03+x*.012)+.8*noise.noise(Vector((x*.02,y*.02,0)))-.0*y
HAZE=(1.0,.56,.30)
def brume(m,portee=420,maxi=.93,col=HAZE,force=1.5):
    """mélange la matière avec la couleur du ciel selon la distance"""
    t=m.node_tree; N=t.nodes; L=t.links; out=[n for n in N if n.type=='OUTPUT_MATERIAL'][0]; s=out.inputs[0].links[0].from_socket
    cd=N.new('ShaderNodeCameraData'); a=N.new('ShaderNodeMath'); a.operation='DIVIDE'; L.new(cd.outputs['View Distance'],a.inputs[0]); a.inputs[1].default_value=-portee
    e=N.new('ShaderNodeMath'); e.operation='EXPONENT'; L.new(a.outputs[0],e.inputs[0]); i=N.new('ShaderNodeMath'); i.operation='SUBTRACT'; i.inputs[0].default_value=1; L.new(e.outputs[0],i.inputs[1])
    q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; L.new(i.outputs[0],q.inputs[0]); q.inputs[1].default_value=maxi
    em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=(*col,1); em.inputs[1].default_value=force
    mx=N.new('ShaderNodeMixShader'); L.new(q.outputs[0],mx.inputs[0]); L.new(s,mx.inputs[1]); L.new(em.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0]); return m
def feuille(col,trans=.5,var=.35):
    m=bpy.data.materials.new('f'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial')
    r=N.new('ShaderNodeObjectInfo'); g=N.new('ShaderNodeNewGeometry'); ad=N.new('ShaderNodeMath'); ad.operation='ADD'; L.new(r.outputs['Random'],ad.inputs[0]); L.new(g.outputs['Random Per Island'],ad.inputs[1]); fr=N.new('ShaderNodeMath'); fr.operation='FRACT'; L.new(ad.outputs[0],fr.inputs[0])
    c=N.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].color=(*[v*(1-var) for v in col],1); c.color_ramp.elements[1].color=(col[0]*(1+var*1.6),col[1]*(1+var*.7),col[2],1); L.new(fr.outputs[0],c.inputs[0])
    d=N.new('ShaderNodeBsdfDiffuse'); tr=N.new('ShaderNodeBsdfTranslucent'); gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.45; mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=trans; m2=N.new('ShaderNodeMixShader'); m2.inputs[0].default_value=.06
    for x in(d,tr): L.new(c.outputs[0],x.inputs[0])
    L.new(d.outputs[0],mx.inputs[1]); L.new(tr.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],m2.inputs[1]); L.new(gl.outputs[0],m2.inputs[2]); L.new(m2.outputs[0],o.inputs[0]); return m
def feuillage(n,forme,taille,mat,seed=0,extra=None):
    """nuage de feuilles ; forme(rng) -> point, normale"""
    rng=random.Random(seed); v=[];f=[]
    for k in range(n):
        p,nn=forme(rng); nn=(Vector(nn)+Vector([rng.gauss(0,.55) for _ in range(3)])).normalized(); t=nn.orthogonal().normalized(); b=nn.cross(t); a=rng.uniform(0,6.28); t,b=t*math.cos(a)+b*math.sin(a),b*math.cos(a)-t*math.sin(a); s=taille*rng.uniform(.6,1.25); p=Vector(p); i=len(v)
        v+=[p-t*s*.5,p+b*s*.42+nn*s*.12,p+t*s*.6,p-b*s*.42+nn*s*.12]; f+=[(i,i+1,i+2),(i,i+2,i+3)]
    me=bpy.data.meshes.new('fe'); me.from_pydata(v,[],f); me.materials.append(mat); return me
def sph(c,r,rng): d=Vector([rng.gauss(0,1) for _ in range(3)]).normalized(); q=rng.uniform(.7,1); return [c[i]+d[i]*r[i]*q for i in range(3)],d
def instancier(protos,poses):
    """poses : (x,y,z,angle,échelle)"""
    G=[([],[]) for _ in protos]; rng=random.Random(2)
    for x,y,z,a,s in poses:
        v,f=rng.choice(G); i=len(v)
        for k in range(4): g=a+k*math.pi/2+math.pi/4; v.append((x+math.cos(g)*s*.7071,y+math.sin(g)*s*.7071,z))
        f.append((i,i+1,i+2,i+3))
    for (v,f),pm in zip(G,protos):
        if not v: continue
        me=bpy.data.meshes.new('i'); me.from_pydata(v,[],f); p=obj(me); p.instance_type='FACES'; p.use_instance_faces_scale=True; p.show_instancer_for_render=False; p.show_instancer_for_viewport=False; c=obj(pm); c.parent=p
def ciel(bas=(1,.60,.33),haut=(.90,.62,.46),force=2.3):
    w=bpy.context.scene.world; N=w.node_tree.nodes; L=w.node_tree.links; bg=N['Background']; tc=N.new('ShaderNodeTexCoord'); s=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],s.inputs[0]); r=N.new('ShaderNodeValToRGB'); L.new(s.outputs[2],r.inputs[0])
    r.color_ramp.elements[0].position=.0; r.color_ramp.elements[0].color=(*bas,1); r.color_ramp.elements[1].position=.55; r.color_ramp.elements[1].color=(*haut,1); L.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=force
def soleil(az,el,force=5,col=(1,.66,.36)):
    l=bpy.data.lights.new('s','SUN'); l.energy=force; l.angle=math.radians(2); l.color=col; o=bpy.data.objects.new('s',l); bpy.context.collection.objects.link(o)
    d=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
def vignoble(maison=True,cypres=((34,92),(38.5,95)),rangs=(-60,75),prof=(5,120),biais=.35):
    # sol
    n=160; bm=bmesh.new(); g=[[bm.verts.new((-160+320*i/n,-10+260*j/n,terre(-160+320*i/n,-10+260*j/n))) for i in range(n+1)] for j in range(n+1)]
    for j in range(n):
        for i in range(n): bm.faces.new((g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i])).smooth=True
    me=bpy.data.meshes.new('sol'); bm.to_mesh(me); obj(me,brume(plain((.13,.075,.035),.95)))
    # vignes
    vig=feuille((.17,.185,.028),.55,.55); pr=[]
    for k in range(5):
        def fo(r,k=k):
            c=(r.uniform(-.5,.5),0,.95+r.uniform(-.25,.35)); return sph(c,(.34,.36,.42),r)
        pr.append(feuillage(1100,fo,.095,vig,k))
    rng=random.Random(1); po=[]
    for a in range(int(rangs[0]/1.9),int(rangs[1]/1.9)):
        y=prof[0]
        while y<prof[1]:
            x=a*1.9+biais*(y-20)+rng.uniform(-.06,.06); y+=.82
            if abs(x)<8+y*.62: po.append((x,y,terre(x,y)-.05,math.atan2(1,biais)+rng.uniform(-.15,.15)+(math.pi if rng.random()<.5 else 0),rng.uniform(.9,1.3)))
    instancier(pr,po)
    # cyprès
    cy=brume(feuille((.022,.035,.012),.15,.4),520)
    def fc(r):
        h=r.random()**.8; R=1.05*(math.sin(math.pi*min(1,.12+h*.88)))**.7*(1-h*.55); a=r.uniform(0,6.28); return (math.cos(a)*R,math.sin(a)*R,.4+h*10.5),(math.cos(a),math.sin(a),.5)
    cm=feuillage(9000,fc,.34,cy,3); core=plain((.008,.012,.005),1)
    for i,(x,y) in enumerate(cypres): o=obj(cm,None,(x,y,terre(x,y)),(0,0,i*1.7)); o.scale=(1,1,.86+.17*((i*7)%3))
    # bosquets
    bo=brume(feuille((.05,.06,.016),.3,.5),480); rb=random.Random(6)
    for k in range(3):
        cs=[((rb.uniform(-1.6,1.6),rb.uniform(-1.4,1.4),rb.uniform(1.6,3.8)),rb.uniform(1,1.8)) for _ in range(7)]
        pr=[feuillage(5000,lambda r:(lambda c:sph(c[0],(c[1],)*3,r))(r.choice(cs)),.32,bo,k+20)]
        instancier(pr,[(x,y,terre(x,y)-.6,rb.uniform(0,6),rb.uniform(.6,1.15)) for x,y in [(rb.uniform(-75,95),rb.uniform(112,150)) for _ in range(26)]])
    if maison:
        mur=brume(fabric('microfibre',(.62,.40,.25),1.2,'Object',.4),520); toit=brume(plain((.30,.105,.05),.85),520); nz=brume(plain((.03,.02,.015),.6),520)
        def bloc(x,y,w,d,h,r=2.0):
            z=terre(x,y)-.5; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); m=bpy.data.meshes.new('m'); bm.to_mesh(m); o=obj(m,mur,(x,y,z+h/2)); o.scale=(w,d,h)
            v=[(-w/2-.4,-d/2-.4,0),(w/2+.4,-d/2-.4,0),(w/2+.4,d/2+.4,0),(-w/2-.4,d/2+.4,0),(-w/2+d*.45,0,r),(w/2-d*.45,0,r)]; m=bpy.data.meshes.new('t'); m.from_pydata(v,[],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)]); obj(m,toit,(x,y,z+h))
            for i in range(int(w/2.6)):
                for q in range(int(h/2.9)):
                    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); m=bpy.data.meshes.new('f'); bm.to_mesh(m); o=obj(m,nz,(x-w/2+1.6+i*2.6,y-d/2,z+1.9+q*2.9)); o.scale=(.85,.12,1.35)
        hx,hy=(maison if isinstance(maison,tuple) else (52,104)); bloc(hx,hy,12,8,7); bloc(hx+9.5,hy+1,8,7,4.6,1.7); bloc(hx-8,hy+2,5,6,4.2,1.4)
    # collines lointaines
    for k,(d,h) in enumerate(((190,9),(330,21),(620,46),(1100,88))):
        v=[];f=[];M=140
        for i in range(M+1):
            x=(i/M-.5)*d*3.4; z=h*(.55+.5*noise.noise(Vector((i*.035*(1+k*.2),k*9,0)))+.10*noise.noise(Vector((i*.3,k,5)))); v+=[(x,d,-20),(x,d+30,z)]
            if i: f.append((2*i-2,2*i,2*i+1,2*i-1))
        me=bpy.data.meshes.new('co'); me.from_pydata(v,[],f); me.polygons.foreach_set('use_smooth',[True]*len(f)); obj(me,brume(plain((.10,.085,.04),1),330+k*60))

# ---------- bouteilles (1 unité = 10 cm) ----------
PROF={'bordeaux':[(0,.06),(.20,.05),(.33,.0),(.365,.02),(.375,.07),(.378,.16),(.378,.6),(.378,1.1),(.378,1.5),(.377,1.74),(.366,1.92),(.33,2.09),(.27,2.18),(.205,2.26),(.165,2.36),(.150,2.48),(.146,2.70),(.146,2.90)],
'bourgogne':[(0,.06),(.24,.05),(.37,.0),(.405,.02),(.415,.07),(.417,.16),(.417,.5),(.417,.9),(.416,1.2),(.413,1.40),(.395,1.58),(.350,1.78),(.285,1.98),(.225,2.16),(.180,2.34),(.155,2.52),(.147,2.70),(.146,2.90)],
'champagne':[(0,.08),(.26,.06),(.40,.0),(.435,.02),(.445,.08),(.447,.17),(.447,.5),(.447,.85),(.446,1.15),(.442,1.36),(.42,1.56),(.37,1.78),(.30,2.0),(.235,2.20),(.19,2.38),(.165,2.56),(.155,2.74),(.153,2.92)]}
def lisse(p,n=10):
    q=[]
    for i in range(len(p)-1):
        a,b,c,d=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
        for k in range(n):
            t=k/n; q.append(tuple(.5*((2*b[j])+(-a[j]+c[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(-a[j]+3*b[j]-3*c[j]+d[j])*t**3) for j in(0,1)))
    return q+[p[-1]]
def tour(p,mat,parent,seg=128):
    v=[];f=[]
    for r,z in p: v+=[(max(r,.0005)*math.cos(2*math.pi*i/seg),max(r,.0005)*math.sin(2*math.pi*i/seg),z) for i in range(seg)]
    for j in range(len(p)-1): f+=[(j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i) for i in range(seg)]
    me=bpy.data.meshes.new('t'); me.from_pydata(v,[],f); me.polygons.foreach_set('use_smooth',[True]*len(f)); o=obj(me,mat); o.parent=parent; return o
def verre(kind):
    m=bpy.data.materials.new('v'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.035; b.inputs['IOR'].default_value=1.52; b.inputs['Coat Weight'].default_value=.6; b.inputs['Coat Roughness'].default_value=.02
    col,tr,em={'noir':((.003,.003,.003),0,0),'feuille':((.16,.15,.035),.0,0),'rose':((.80,.30,.20),.0,0)}[kind]
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Transmission Weight'].default_value=tr
    if kind!='noir': # verre clair plein : la lumière traverse et ressort diffuse
        b.inputs['Subsurface Weight'].default_value=1; b.inputs['Subsurface Radius'].default_value=(.9,.6,.3); b.inputs['Subsurface Scale'].default_value=.5
    return m
def etiquette(img,R,z0,z1,parent,arc=150):
    n=72;v=[];f=[];uv=[]
    for i in range(n+1):
        a=math.radians(-90-arc/2+arc*i/n)
        for z in(z0,z1): v.append((math.cos(a)*(R+.0035),math.sin(a)*(R+.0035),z))
    f=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)]; me=bpy.data.meshes.new('e'); me.from_pydata(v,[],f); u=me.uv_layers.new()
    for l in me.loops: k=l.vertex_index; u.data[l.index].uv=((k//2)/n,k%2)
    me.polygons.foreach_set('use_smooth',[True]*n); m=bpy.data.materials.new('e'); m.use_nodes=True; N=m.node_tree.nodes; b=N['Principled BSDF']; t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(img)); m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.62
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=260; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.004; m.node_tree.links.new(nz.outputs[0],bp.inputs['Height']); m.node_tree.links.new(bp.outputs[0],b.inputs['Normal'])
    o=obj(me,m); o.parent=parent
CAPS={'grenat':((.060,.008,.014),.27,.6),'or':((.80,.50,.20),.26,1),'cire':((.10,.008,.010),.35,0),'creme':((.62,.50,.36),.4,.3)}
VINS={'cypres':('bordeaux','noir','grenat',.16,1.60),'pierre':('bourgogne','noir','cire',.20,1.16),'rousses':('bordeaux','noir','grenat',.22,1.52),'aube':('bourgogne','feuille','creme',.20,1.16),'soir':('champagne','noir','or',.24,1.12),'avril':('bordeaux','rose','creme',.24,1.40)}
def bouteille(nom,loc=(0,0,0),rot=(0,0,0),ech=1):
    fo,ve,ca,z0,z1=VINS[nom]; p=bpy.data.objects.new('B',None); bpy.context.collection.objects.link(p); p.location=loc; p.rotation_euler=rot; p.scale=(ech,)*3
    q=lisse(PROF[fo]); tour(q,verre(ve),p); R=max(r for r,z in q); etiquette(f'vin/e_{nom}.png',R,z0,z1,p,150 if fo=='bordeaux' else 128)
    c,ro,me=CAPS[ca]; m=plain(c,ro,me); bas=2.36 if fo!='champagne' else 2.14
    cp=[(r+.006,z) for r,z in q if z>=bas]; top=cp[-1][0]
    if fo=='champagne':
        N=m.node_tree.nodes; nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=9; nz.inputs['Detail'].default_value=5; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.05; m.node_tree.links.new(nz.outputs[0],bp.inputs['Height']); m.node_tree.links.new(bp.outputs[0],N['Principled BSDF'].inputs['Normal'])
        cp+=[(top+.012,2.95),(top+.03,2.99),(top+.03,3.06),(top+.045,3.12),(top+.03,3.19),(top-.02,3.23),(0,3.245)]
    else: cp=[(cp[0][0]-.004,cp[0][1])]+cp+[(top+.012,2.905),(top+.014,2.99),(top+.010,3.0),(top-.004,3.012),(0,3.014)]
    tour(cp,m,p); return p
def satin(col=(.082,.010,.026),rough=.30):
    m=plain(col,rough,0,.5); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Sheen Tint'].default_value=(1,.45,.42,1); b.inputs['Sheen Roughness'].default_value=.4; b.inputs['Anisotropic'].default_value=.6; b.inputs['Specular IOR Level'].default_value=.6; return m
def decor(img,y,larg,x=0,z=0,force=1.0):
    im=bpy.data.images.load(os.path.abspath(img)); h=larg*im.size[1]/im.size[0]; me=bpy.data.meshes.new('b'); me.from_pydata([(-larg/2,0,-h/2),(larg/2,0,-h/2),(larg/2,0,h/2),(-larg/2,0,h/2)],[],[(0,1,2,3)]); u=me.uv_layers.new()
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=c
    m=bpy.data.materials.new('b'); m.use_nodes=True; N=m.node_tree.nodes; N.clear(); t=N.new('ShaderNodeTexImage'); t.image=im; e=N.new('ShaderNodeEmission'); e.inputs[1].default_value=force; o=N.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(t.outputs[0],e.inputs[0]); m.node_tree.links.new(e.outputs[0],o.inputs[0]); return obj(me,m,(x,y,z))
def soie(mat,loc,larg,bord,haut=2.0,plis=5.5,amp=.16,seed=0,rot=(0,0,0),nu=260,nv=200):
    """pan de satin face caméra : bord(u)->z, plis longs qui suivent le bord"""
    v=[];f=[]
    for i in range(nu+1):
        u=i/nu; x=(u-.5)*larg; zb=bord(u)
        for j in range(nv+1):
            t=j/nv; w=t**1.15; n1=noise.noise(Vector((u*1.9+seed,t*1.1,seed*3))); n2=noise.noise(Vector((u*4.2,t*2.5+seed,7)))
            ph=w*plis*(1+.45*math.sin(u*2.6+seed))+u*2.4+n1*1.5; am=amp*(.35+.65*math.sin(math.pi*min(1,t*1.25+.06))**.7)
            y=-am*(math.sin(ph*math.pi)+.35*math.sin(ph*2*math.pi+1.1+n2*2))-.35*math.sin(min(1,t*1.6)*math.pi/2)+.10*n2
            v.append((x+.12*n1*t,y,zb-t*haut+.05*n2*t))
    for i in range(nu):
        for j in range(nv): a=i*(nv+1)+j; f.append((a,a+nv+1,a+nv+2,a+1))
    me=bpy.data.meshes.new('so'); me.from_pydata(v,[],f); me.polygons.foreach_set('use_smooth',[True]*len(f)); o=obj(me,mat,loc,rot); m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=1; return o
