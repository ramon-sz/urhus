import sys
from vlib import *
# soies de coin, fond transparent : coin.py haut|bas l h spp sortie
k,w,h,spp,name=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
s=reset(w,h,spp); s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.25
if k=='haut':   # vague qui monte vers la droite, avec un pan pâle derrière
    soie(satin((.62,.42,.38),.35),(.15,.5,0),4.7,lambda u:1.6*math.sin(min(1,u*1.05)*math.pi*.62)**.9-1.4,2.2,2.6,.10,seed=4)
    soie(satin(),(.85,0,0),4.6,lambda u:2.0*math.sin(u*math.pi*.56)**.95-1.45,3.0,3.6,.24,seed=.4)
else:           # colline de soie posée en bas
    soie(satin(),(0,0,0),4.9,lambda u:1.55*math.sin(u*math.pi)**1.1-1.05+.12*math.sin(u*7),3.0,3.8,.24,seed=2.1)
area((3.6,-1.2,3.4),(.4,0,-.2),1.4,260,(1,.80,.66),.5); area((-3.6,-2.2,1.6),(0,0,-.3),1.2,85,(1,.86,.78),2.4); area((0,-5,-1.5),(0,0,-.3),2,16,(1,.6,.55))
cam((0,-9,0),(0,0,0),72); out(name)
