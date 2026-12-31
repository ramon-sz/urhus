import numpy as np
from PIL import Image
m=Image.open('vin/hero_final.png').convert('RGB'); a=np.asarray(m,float); r=np.random.default_rng(1); H,W=a.shape[:2]
g=r.normal(0,1,(H,W)); g=np.asarray(Image.fromarray(((g+4)*32).clip(0,255).astype('uint8')).resize((W//2*1,H//2*1),3).resize((W,H),3),float)/32-4
L=a.mean(2)/255; a+=(g*5.5*(.35+1.3*L*(1-L)*2))[...,None]      # grain de photo, moins fort dans les noirs et les blancs
Image.fromarray(a.clip(0,255).astype('uint8')).save('hero.webp',quality=86,method=6); 
