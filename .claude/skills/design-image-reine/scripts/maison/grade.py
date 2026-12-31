"""étalonnage commun des paysages : ciel pêche, vignes dorées"""
import sys,numpy as np
from PIL import Image,ImageEnhance,ImageFilter
def g(src,dst,hz):
    im=ImageEnhance.Color(Image.open(src).convert('RGB')).enhance(1.04); a=np.asarray(im).astype(float)/255; H,W,_=a.shape
    lum=a.mean(2); m=np.clip((lum-.56)/.16,0,1)*(np.arange(H)[:,None]<hz*H+.02*H); y=np.clip(np.arange(H)/(hz*H),0,1)[:,None,None]
    x=np.linspace(0,1,W)[None,:,None]; ciel=np.array([.925,.865,.82])*(1-y**1.5)+np.array([.90,.70,.58])*y**1.5; ciel=ciel*(1-.10*(1-x)*y)
    m=np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2)))/255.; a=a*(1-.62*m[...,None])+ciel*.62*m[...,None]
    s=np.clip((np.arange(H)/H-hz)/(1-hz),0,1)[:,None,None]; a=np.where(s>0,np.clip(a*1.16+.012,0,1)**.94*np.array([1.0,1.0,.88]),a*np.array([1.02,1,.96]))
    g=a.mean(2,keepdims=True); jaune=np.clip((a[...,1:2]-a[...,2:3])/.35,0,1)*(s>0)
    a=a*(1-.34*jaune)+g*np.array([1.10,.98,.80])*.34*jaune; a=np.where(s>0,a*(.94-.16*s),a)
    Image.fromarray((a.clip(0,1)*255).astype('uint8')).save(dst)
if __name__=='__main__': g(sys.argv[1],sys.argv[2],float(sys.argv[3]))
