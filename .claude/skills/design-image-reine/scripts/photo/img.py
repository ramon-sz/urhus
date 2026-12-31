import numpy as np
from PIL import Image,ImageFilter
from scipy.ndimage import gaussian_filter as gf
import csv,json,io
import os
OUT='ph/out/'
def ton(m,sat=.9,gam=1.0,vert=1.0,chaud=(1.0,1.0,1.0)):
    a=np.asarray(m.convert('RGB'),float)/255; g=a.mean(2,keepdims=True); v=np.clip((a[...,1:2]-(a[...,0:1]+a[...,2:3])/2)*4,0,1); s=sat*(1-v*(1-vert)); a=np.clip(g+(a-g)*s,0,1)**gam*np.array(chaud); return Image.fromarray((np.clip(a,0,1)*255).astype('uint8'))
def I(n,box=None):
    m=Image.open(f'oi/im/{n}.jpg').convert('RGB'); return m.crop(box) if box else m
def s(m,n,q=80): m.save(OUT+n+'.webp',quality=q,method=6)
# ouverture : la photo est prolongee a gauche (table et fond flous) pour tenir la moitie de l'ecran
a=np.asarray(Image.open('ph/scene.png').convert('RGB'),float); H,W=a.shape[:2]; b0=70*3; ajout=250*3
xs=np.concatenate([np.linspace(0,1,b0+ajout)**1.0*b0, np.arange(b0,W)]); # etirement doux
t=np.linspace(0,1,b0+ajout); xs[:b0+ajout]=b0*(t*(b0/(b0+ajout))**-1*0 + (t**1))  # lineaire
k=0.5; xs[:b0+ajout]=b0*t   # pas de rupture visible : zone floue
i=np.clip(xs,0,W-1.001); lo=i.astype(int); f=(i-lo)[None,:,None]; e=a[:,lo]*(1-f)+a[:,np.minimum(lo+1,W-1)]*f
z=e.copy(); fl=gf(e[:,:b0+ajout+60],(2,5,0)); m=np.clip((b0+ajout-np.arange(b0+ajout+60))/120,0,1)[None,:,None]; z[:,:b0+ajout+60]=fl*m+e[:,:b0+ajout+60]*(1-m); z[:,:b0+ajout]+=np.random.default_rng(1).normal(0,1.6,(H,b0+ajout,1))
o=Image.fromarray(np.clip(z,0,255).astype('uint8')).crop((0,30*3,z.shape[1],1012*3)); o=ton(o,.92); s(o.resize((1560,int(o.height*1560/o.width)),3),'ouverture',84); o.resize((900,int(o.height*900/o.width)),3).save('oi/b.png')
s(ton(Image.open('ph/scene.png').crop((60,60,2304,3040))).resize((1100,int(2980*1100/2244)),3),'scene',82)
for i in ('cypres','pierre','rousses','aube','soir','avril'):
    m=Image.open(f'ph/b-{i}.png'); bb=m.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox(); m=m.crop(bb); m=m.resize((round(m.width*1500/m.height),1500),3); m.save(OUT+f'b-{i}.webp',quality=84,method=6,alpha_quality=92); print(i,m.size)
P=dict(emilion=('2d4adbc91c18577f',None,.86,1.0,.8),chai=('292d412ec8a06207',None,.8,.92,1),bourgogne=('d204c81c3d1040ba',None,.84,1.02,.8),beaune=('cdc3db209283f15f',None,.72,.88,1),orange=('30b474062afad31f',None,.92,.98,.9),chateauneuf=('fe05d86d9df2d583',None,.85,.92,1),reims=('0bc168b6f88c823a',None,.74,.95,1),provence=('ca2b228cbf72e3fc',None,.86,1.0,.85),collines=('b122693458c27fd6',None,.82,1.0,.78),
 diner=('0501f5516d681d3a',(120,0,696,576),.85,.95,1),offrir=('05ae459acf66d15c',None,.8,1.0,1),feter=('068f2c7f45dae83f',(200,0,883,683),.9,.92,1),garder=('cdc3db209283f15f',(440,150,973,683),.75,.85,1),dehors=('e2985a82cbc8bffd',(270,0,953,683),.92,1.0,1),ample=('11e4b33e7445aa65',(180,0,863,683),.85,1.0,1),fruit=('12edd6296e7bf11e',(150,0,833,683),.9,1.0,.88),frais=('02c4a2deb0386d1a',(60,120,683,743),.9,.9,1))
C={}
rows={}
for f in ('mtr','mte','mva'):
    for r in csv.reader(open('oi/'+f,encoding='utf8')): rows[r[0]]=r
for k,(n,bx,sa,ga,ve) in P.items():
    m=ton(I(n,bx),sa,ga,ve); 
    if bx and max(m.size)<700: m=m.resize((680,680),3)
    s(m,k,78)
use=dict({k:v[0] for k,v in P.items()},**{'b-cypres':'02eae24b8e4b123e','b-pierre':'04ccc295dcd850e9','ouverture':'05042c1c59b415c5','b-aube':'758de2f0c9fda72a','b-soir':'046cc588de5ce29f','b-avril':'02f58b81b8eff066'})
vu=[]
for k,n in use.items():
    r=rows.get(n); 
    if n in vu: continue
    vu.append(n); print(k,'|',n,'|',r and (r[3],r[4],r[6],r[7],r[11] if len(r)>11 else ''))
