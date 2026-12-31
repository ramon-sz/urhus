import sys
from vlib import *
vue,w,h,spp,name=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
s=reset(w,h,spp); s.view_settings.look='AgX - Punchy'; s.view_settings.exposure=.35
ciel()
V={'large':((0,-6,5.6),(8,60,6.4),34,(.95,.17),dict()),
   'domaine':((10,14,8.2),(47,104,6.6),62,(1.25,.2),dict(cypres=((36,97),(39,100),(66,103),(69,106)),biais=.45)),
   'rangs':((-4,0,3.4),(2,50,2.6),40,(-.7,.16),dict(maison=False,biais=.0,cypres=()))}[vue]
soleil(V[3][0],V[3][1],13); vignoble(**V[4])
cam(V[0],V[1],V[2]); s.camera.data.clip_end=4000
out(name)
