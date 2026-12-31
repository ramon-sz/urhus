"""Simule une étoffe qui tombe sur des formes rondes et enregistre drap.pkl dans le dossier courant."""
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from scene import *
s=reset(100,100,1)
# drap simulé : une étoffe tombe sur des formes rondes, puis gros plan sur le pli
n=130; S=2.2
v=[((i/n-.5)*S,(j/n-.5)*S,.62+.02*noise.noise(Vector((i/25,j/25,3)))) for j in range(n+1) for i in range(n+1)]
f=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]
me=bpy.data.meshes.new('c'); me.from_pydata(v,[],f); uv=me.uv_layers.new(); 
for l in me.loops: c=v[l.vertex_index]; uv.data[l.index].uv=(c[0],c[1])
me.polygons.foreach_set('use_smooth',[True]*len(f)); cl=obj(me)
def coll(o,fr=12): m=o.modifiers.new('col','COLLISION'); o.collision.cloth_friction=fr; o.collision.thickness_outer=.008; o.hide_render=True
for x,y,r in ((-.42,.18,.30),(.38,-.12,.36),(.05,.75,.28),(-.1,-.72,.26)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=(x,y,.08),segments=48,ring_count=24); coll(bpy.context.object)
bpy.ops.mesh.primitive_plane_add(size=8,location=(0,0,0)); coll(bpy.context.object,20)
c=cl.modifiers.new('cloth','CLOTH'); st=c.settings; st.quality=5; st.mass=.35; st.tension_stiffness=25; st.compression_stiffness=25; st.shear_stiffness=10; st.bending_stiffness=9; st.air_damping=1
c.collision_settings.use_self_collision=True; c.collision_settings.self_distance_min=.008; c.collision_settings.distance_min=.008
s.frame_end=60; c.point_cache.frame_end=60
for fr in range(1,56): s.frame_set(fr)
dg=bpy.context.evaluated_depsgraph_get(); em=bpy.data.meshes.new_from_object(cl.evaluated_get(dg)); bpy.data.objects.remove(cl)

import pickle
uvd=[tuple(d.uv) for d in em.uv_layers[0].data]
pickle.dump(([tuple(v.co) for v in em.vertices],[tuple(p.vertices) for p in em.polygons],uvd),open('drap.pkl','wb'))
