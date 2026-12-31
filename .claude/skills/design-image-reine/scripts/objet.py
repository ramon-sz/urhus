"""Objet en studio : objet.py <siege|canape2..4|matelas140|matelas180|tapis> <l> <h> <échantillons> <sortie.png> [distance]"""
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from scene import *
import bmesh
what,w,h,spp,name=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
s=reset(w,h,spp)
def cushion(dx,dy,dz,loc,mat,puff=.05,r=.06,rot=(0,0,0),seed=0,piping=None,tuft=0):
    """coussin : boite subdivisée, arrondie, gonflée, légèrement froissée"""
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=40,use_grid_fill=True)
    H=Vector((dx/2,dy/2,dz/2)); r=min(r,min(H)*.98); uvl=bm.loops.layers.uv.new()
    base={}
    for v in bm.verts:
        p=Vector((v.co.x*dx,v.co.y*dy,v.co.z*dz)); base[v]=p.copy()
        q=Vector([max(-(H[i]-r),min(H[i]-r,p[i])) for i in range(3)]); d=p-q
        if d.length>0: p=q+d.normalized()*r
        u=[p[i]/H[i] for i in range(3)]
        for i in range(3):
            a,b=[j for j in range(3) if j!=i]; k=max(0,1-u[a]**2)**.5*max(0,1-u[b]**2)**.5
            p[i]+=u[i]*puff*k*(1 if dz<max(dx,dy) and i==2 else .45)
        nz=noise.noise(p*3.2+Vector((seed*7,0,0)))*.010+noise.noise(p*9+Vector((0,seed*5,0)))*.0035
        if tuft and abs(u[2])>.6:
            gx=math.cos(p.x/tuft*math.tau)*.5+.5; gy=math.cos(p.y/tuft*math.tau)*.5+.5; nz-= .05*(gx*gy)**5+.012*max(gx,gy)**14
        v.co=p+ (p.normalized() if dz>.3*max(dx,dy) else Vector((0,0,u[2])))*nz
    for f in bm.faces:
        f.smooth=True; n=f.normal; ax=max(range(3),key=lambda i:abs((base[f.verts[0]]+base[f.verts[2]])[i]/H[i]))
        a,b=[j for j in range(3) if j!=ax]
        for l in f.loops: l[uvl].uv=(base[l.vert][a],base[l.vert][b])
    me=bpy.data.meshes.new('k'); bm.to_mesh(me); bm.free(); o=obj(me,mat,loc,rot); m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=1
    if piping:
        for sg in (1,-1):
            cu=bpy.data.curves.new('pp','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.007; sp=cu.splines.new('POLY'); pts=[]
            rr=r
            for cx,cy,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
                for k in range(9):
                    a=math.radians(a0+k*90/8); pts.append((cx*(H.x-rr)+math.cos(a)*rr*.99,cy*(H.y-rr)+math.sin(a)*rr*.99,sg*(H.z-r*.42)))
            sp.points.add(len(pts)-1)
            for p,q in zip(sp.points,pts): p.co=(*q,1)
            sp.use_cyclic_u=True; cu.materials.append(piping); c=bpy.data.objects.new('pp',cu); bpy.context.collection.objects.link(c); c.location=loc; c.rotation_euler=rot
    return o
lin=fabric('tissu',COL['tissu'],170,strength=.8); mic=fabric('microfibre',COL['microfibre'],45,strength=.4); blanc=fabric('tissu',(.62,.58,.52),240,strength=.5)
bois=plain((.02,.016,.014),.35); acier=plain((.35,.34,.33),.25,1); noir=plain((.012,.012,.014),.5)
# cyclo : sol et mur en une courbe
bm=bmesh.new(); rows=[]
prof=[(y,0) for y in (-9,-4,0,1.6)]+[(1.6+1.6*math.sin(math.radians(a)),1.6-1.6*math.cos(math.radians(a))) for a in range(6,91,6)]+[(3.2,7)]
for y,z in prof: rows.append([bm.verts.new((x,y,z)) for x in (-12,12)])
for a,b in zip(rows,rows[1:]): f=bm.faces.new((a[0],a[1],b[1],b[0])); f.smooth=True
me=bpy.data.meshes.new('cy'); bm.to_mesh(me); obj(me,plain((.045,.044,.047),.55))
if what.startswith('canape'):
    n=int(what[-1]); W=.72*n; mat=mic
    cushion(W+.04,.92,.24,(0,0,.27),mat,.0,.05); 
    for i in range(n):
        x=(i-(n-1)/2)*.72
        cushion(.71,.80,.19,(x,-.08,.475),mat,.045,.07,seed=i+1,piping=mat)
        cushion(.70,.22,.50,(x,.30,.76),mat,.05,.09,rot=(math.radians(-11),0,0),seed=i+5)
    cushion(W+.36,.20,.62,(0,.47,.47),mat,.01,.08)
    for sx in (-1,1): cushion(.20,.98,.50,(sx*(W/2+.11),-.01,.41),mat,.02,.085,seed=sx+9)
    for sx in (-1,1):
        for sy in (-1,1):
            bpy.ops.mesh.primitive_cylinder_add(radius=.018,depth=.16,location=(sx*(W/2+.08),sy*.38,.08)); bpy.context.object.data.materials.append(acier)
    H=.5; R=(3.24 if w>h else W+.36)
elif what.startswith('matelas'):
    MX,MY=(1.4,1.6) if what.endswith('140') else (1.8,2.0)
    cushion(MX,MY,.26,(0,0,.40),blanc,.02,.07,tuft=.33); cushion(MX+.02,MY+.02,.24,(0,0,.14),plain((.05,.048,.05),.8,0,.3),0,.03)
    H=.34; R=2.45
elif what=='tapis':
    # tapis à demi déroulé : spirale puis nappe
    prof=[]; t=.018
    for k in range(260):
        a=k/259*math.tau*4.2; rr=.045+t*1.25*a/math.tau; prof.append((a,rr))
    A=prof[-1][0]; R0=prof[-1][1]
    pts=[(math.cos(a-A-math.pi/2)*rr, math.sin(a-A-math.pi/2)*rr) for a,rr in prof]; pts=[(-y0,z+R0) for y0,z in pts]
    pts+=[(-(i*.02),.0+.004*math.sin(i*.17)) for i in range(1,76)]
    bm=bmesh.new(); uvl=bm.loops.layers.uv.new(); X=[-.8+1.6*i/90 for i in range(91)]; L=[0]
    for p,q in zip(pts,pts[1:]): L.append(L[-1]+math.dist(p,q))
    g=[[bm.verts.new((x,p[0],p[1]+.012)) for x in X] for p in pts]
    for j in range(len(pts)-1):
        for i in range(90):
            f=bm.faces.new((g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i])); f.smooth=True
            for l,(a,b) in zip(f.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))): l[uvl].uv=(X[a],L[b])
    me=bpy.data.meshes.new('t'); bm.to_mesh(me); rouge=fabric('tissu',(.25,.035,.03),95,strength=1); ecru=fabric('tissu',(.50,.45,.37),95,strength=1)
    me.materials.append(ecru); me.materials.append(rouge); T=L[-1]
    for k,p in enumerate(me.polygons):
        e=T-L[k//90]; i=k%90; bx=min(i,89-i)*1.6/90
        p.material_index=1 if (.10<e<.30 or .36<e<.40 or .62<e<.66 or .72<e<.92 or .98<e<1.02) else 0
    o=obj(me,None,(0,.55,0),(0,0,0))
    m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.012; m.offset=0
    H=.12; R=2.0
elif what=='siege':
    g=plain((.03,.03,.033),.5,0,.3)
    cushion(.40,.50,.13,(0,-.10,.36),lin,.03,.055,seed=2,piping=noir)
    for sx in (-1,1): cushion(.10,.54,.17,(sx*.235,-.10,.375),g,.015,.048,rot=(0,math.radians(sx*22),0),seed=sx+3)
    cushion(.52,.54,.14,(0,-.09,.25),g,.0,.05)
    tilt=math.radians(-19)
    def back(x,y,z):
        c,s_=math.cos(tilt),math.sin(tilt); return (x,.17+y*c-z*s_,.36+y*s_+z*c)
    cushion(.34,.11,.60,back(0,0,.36),lin,.025,.05,rot=(tilt,0,0),seed=4)
    for sx in (-1,1): cushion(.105,.15,.50,back(sx*.205,-.03,.30),g,.012,.05,rot=(tilt,0,math.radians(sx*-20)),seed=sx+7)
    for sx in (-1,1): cushion(.12,.11,.22,back(sx*.17,.01,.60),g,.01,.045,rot=(tilt,math.radians(sx*-16),0),seed=sx+17)
    cushion(.44,.09,.66,back(0,.07,.35),g,.0,.044,rot=(tilt,0,0))
    cushion(.26,.10,.17,back(0,-.01,.79),lin,.02,.045,rot=(tilt,0,0),seed=8)
    for sx in (-1,1):
        bpy.ops.mesh.primitive_cylinder_add(radius=.006,depth=.12,location=back(sx*.055,.02,.70),rotation=(tilt,0,0)); bpy.context.object.data.materials.append(acier)
        cushion(.035,.60,.035,(sx*.19,-.06,.10),acier,0,.008); cushion(.03,.05,.12,(sx*.19,-.28,.06),noir,0,.008); cushion(.03,.05,.12,(sx*.19,.16,.06),noir,0,.008)
    H=.56; R=1.12
area((-2.6,2.0,2.1),(0,.1,H),1.6,150,WARM,.5); area((2.4,1.3,2.6),(0,0,H),1.4,70,NEUT,.6); area((-.6,-3.2,2.4),(0,0,H),2.4,26,NEUT)
asp=w/h; d=R*(2.5 if asp>1 else 3.3)
az=math.radians({'matelas':-28,'tapis':-26,'siege':-30}.get(what.rstrip('0123456789'),-20)); el=math.radians({'matelas':22,'tapis':24}.get(what.rstrip('0123456789'),11))
if len(sys.argv)>6: d*=float(sys.argv[6])
cam((math.sin(az)*d*math.cos(el),-math.cos(az)*d*math.cos(el),H+d*math.sin(el)),(0,0,H*.95),62)
out(name)
