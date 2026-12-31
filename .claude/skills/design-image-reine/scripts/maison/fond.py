# Fond de l'ouverture : vrai coteau (photo), ciel refait en degrade rose, lumiere de fin de jour
import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","photo"))
import etiq
etiq.faire('cypres',1800,1840,vh=.34).save('vin/e_cypres.png')
m=Image.open('oi/im/b122693458c27fd6.jpg').convert('RGB'); K=2; m=m.resize((m.width*K,m.height*K),3); a=np.asarray(m,float)/255; H,W=a.shape[:2]; y,x=np.mgrid[:H,:W]
b=a[...,2]; ciel=np.clip((b-.50)/.24,0,1)*np.clip((b-a[...,0]+.10)/.08,0,1); dur=ciel>.4; lab,n=nd.label(dur); garde=nd.binary_dilation(lab==lab[4,W//2],iterations=5)|((y<240*K)&(x<720*K)&(ciel>.6)); garde=garde&(y<232*K); al=ciel*garde
al=nd.gaussian_filter(al,.8)
L=a@[.3,.59,.11]
g=L[...,None]*.62+a*.38; g=g**1.32*np.array([1.14,.90,.66])*.92                     # verts calmes, chaleur
rel=np.clip((y-200*K)/(300*K),0,1)[...,None]; br=np.array([.86,.66,.58]); q=.26*(1-rel)**2.2; g=g*(1-q)+br*q   # brume sur la crete
g*=1-.35*np.clip((y-420*K)/(260*K),0,1)[...,None]
HX=900; F=np.zeros((H+HX,W,3)); Y,X=np.mgrid[:H+HX,:W]; t=np.clip(Y/(HX+210*K),0,1)[...,None]; s=np.clip(X/W,0,1)[...,None]
haut=np.array([.90,.865,.835]); bas=np.array([.90,.70,.62]); F[:]=haut*(1-t**1.6)+bas*t**1.6; F*=1-.05*s
al=al[...,None]; F[HX:]=F[HX:]*al+g*(1-al)
Image.fromarray((np.clip(F[:,::-1],0,1)*255).astype('uint8')).save('vin/fond.png'); print(F.shape)
