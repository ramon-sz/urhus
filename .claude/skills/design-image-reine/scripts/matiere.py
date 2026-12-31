"""Gros plan de matière : matiere.py <tissu|microfibre|boucle> <l> <h> <échantillons> <sortie.png> [c|s|a|b]. Lancer drape.py avant."""
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from scene import *
kind,w,h,spp,name=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
s=reset(w,h,spp)
import numpy as np
import pickle
V,F,UV=pickle.load(open('drap.pkl','rb')); em=bpy.data.meshes.new('d'); em.from_pydata(V,[],F); u=em.uv_layers.new()
for i,c in enumerate(UV): u.data[i].uv=c
em.polygons.foreach_set('use_smooth',[True]*len(F))
o=obj(em); sm=o.modifiers.new('sm','SMOOTH'); sm.iterations=8; ss=o.modifiers.new('s','SUBSURF'); ss.levels=ss.render_levels=1 if kind=='boucle' else 2
if kind=='boucle':
    em.materials.append(plain((.45,.40,.33),.9,0,.3)); dg=bpy.context.evaluated_depsgraph_get(); ev=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    # vraie laine bouclée : des dizaines de milliers de boucles de fil
    rng=random.Random(4); protos=[]
    ym=plain(COL['boucle'],.9,0,.7)
    for k in range(7):
        cu=bpy.data.curves.new('b','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0021; cu.bevel_resolution=2; cu.resolution_u=5
        sp=cu.splines.new('BEZIER'); P=8; sp.bezier_points.add(P-1); R=.0075*rng.uniform(.8,1.25)
        for i,p in enumerate(sp.bezier_points):
            a=i/P*math.tau*1.6; p.co=(math.cos(a)*R*rng.uniform(.8,1.2),math.sin(a)*R*rng.uniform(.8,1.2),.004+.006*math.sin(i*1.9+k)*rng.uniform(.5,1)); p.handle_left_type=p.handle_right_type='AUTO'
        cu.materials.append(ym); po=bpy.data.objects.new('b',cu); m2=bpy.data.meshes.new_from_object(po); m2.polygons.foreach_set('use_smooth',[True]*len(m2.polygons)); protos.append(m2)
    # instanciation par faces : une petite face orientée = une boucle
    G=[([],[]) for _ in protos]
    for p in ev.polygons:
        q=p.center
        if q.x<-.75 or q.x>.62 or q.y<-.3 or q.y>1.0 or q.z<.02: continue
        for _ in range(1+(p.area>5.5e-5)+(rng.random()<.35)):
            nn=(p.normal+Vector([rng.uniform(-.45,.45) for _ in range(3)])).normalized(); t=nn.orthogonal().normalized(); bt=nn.cross(t); a=rng.uniform(0,6.28)
            c=q+Vector([rng.uniform(-.004,.004) for _ in range(3)]); vs,fs=rng.choice(G); i=len(vs)
            for k in range(4): g=a+k*math.pi/2; vs.append(c+(t*math.cos(g)+bt*math.sin(g))*.001)
            fs.append((i,i+1,i+2,i+3))
    for (vs,fs),pm in zip(G,protos):
        me=bpy.data.meshes.new('i'); me.from_pydata(vs,[],fs); par=obj(me); par.instance_type='FACES'; par.show_instancer_for_render=False
        ch=obj(pm); ch.parent=par
else: em.materials.append(fabric(kind,COL[kind],{'tissu':260,'microfibre':90}[kind],strength={'tissu':.9,'microfibre':.3}[kind]))
area((-1.25,1.05,.95),(.1,0,.2),.5,34,WARM,.18); area((1.6,1.5,1.0),(0,.1,.2),.6,7,NEUT,.2); area((.4,-1.8,.9),(0,0,.1),1.4,1.6,COOL)
VUE=sys.argv[6] if len(sys.argv)>6 else 'a'
C={'a':((.55,-.55,1.25),(.10,.22,.16),50),'b':((-.25,-.75,1.15),(-.05,.10,.16),52),'c':((.75,-.35,1.12),(.08,.19,.17),72),'s':((.36,-.30,1.05),(.37,-.02,.42),100)}[VUE]
cam(C[0],C[1],C[2],5.6)
out(name)
