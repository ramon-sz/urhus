# Etiquettes de la maison : papier, vignette gravee a partir d'une vraie photo, texte de contre-etiquette
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from fontTools.ttLib import TTFont
import os,sys
N='polices/'
def F(p,s):
    o='ph/'+os.path.basename(p)[:-6]+'.ttf'
    if not os.path.exists(o): f=TTFont(N+p); f.flavor=None; f.save(o)
    return ImageFont.truetype(o,s)
OS=lambda s:F('old-standard-tt/package/files/old-standard-tt-latin-400-normal.woff2',s)
OI=lambda s:F('old-standard-tt/package/files/old-standard-tt-latin-400-italic.woff2',s)
DI=lambda s:F('gfs-didot/package/files/gfs-didot-latin-400-normal.woff2',s)
SC=lambda s:F('pinyon-script/package/files/pinyon-script-latin-400-normal.woff2',s)
def grave(photo,box,w,h,encre,pas=7,ang=0):
    m=Image.open(f'oi/im/{photo}.jpg').convert('L').crop(box).resize((w,h),3); a=np.asarray(m,float)
    lo,hi=np.percentile(a,(2,96)); a=np.clip((a-lo)/(hi-lo),0,1)
    b=np.asarray(m.filter(ImageFilter.GaussianBlur(10)),float); b=np.clip((b-lo)/(hi-lo),0,1); a=np.clip(a+(a-b)*.9,0,1)
    y,x=np.mgrid[0:h,0:w]; g=np.asarray(m.filter(ImageFilter.GaussianBlur(5)),float)/255
    ph=(y+g*16+3*np.sin(x/90))/pas; t=np.abs((ph%1)-.5)*2            # lignes de burin ondulees
    enc=np.clip(((1-a)**1.15*1.05-t)*pas*.55,0,1)
    ph2=((x*.7-y)*.8+g*10)/pas; t2=np.abs((ph2%1)-.5)*2; enc=np.maximum(enc,np.clip(((1-a)*1.5-.75-t2)*pas*.5,0,1)) # tailles croisees
    # bords fondus
    u=np.minimum(np.minimum(x,w-1-x)/60,np.minimum(y,h-1-y)/38); rr=np.random.default_rng(5).random(4000); li=np.floor(ph).astype(int)%2000; ux=np.minimum(x-rr[li]*w*.05,w-1-x-rr[li+2000]*w*.05); uy=np.minimum(y-h*.03,h*.97-y); enc*=np.clip(np.minimum(ux/10,uy/6),0,1)
    return Image.fromarray((enc*255).astype('uint8'))
def ligne(d,cx,y,t,f,c,esp=0):
    W=sum(f.getlength(k)+esp for k in t)-esp; x=cx-W/2
    for k in t: d.text((x,y),k,font=f,fill=c,anchor='ls'); x+=f.getlength(k)+esp
    return W
def ajuste(t,f,taille,maxi,esp):
    while sum(f(taille).getlength(k)+esp for k in t)>maxi: taille-=2
    return f(taille)
def papier_(w,h,p):
    r=np.random.default_rng(3); n=np.asarray(Image.fromarray((r.random((h//2,w//2))*255).astype('uint8')).resize((w,h),3),float)/255-.5
    return Image.fromarray(np.clip(np.asarray(Image.new('RGB',(w,h),p),float)+n[...,None]*7,0,255).astype('uint8'))
def etiquette(w,h,papier,encre,accent,nom,region,an,vol,mention,photo,box,script=False,vh=.36):
    k=w/900; im=Image.new('RGB',(w,h),papier); a=np.asarray(im,float); r=np.random.default_rng(3)
    n=np.asarray(Image.fromarray((r.random((h//2,w//2))*255).astype('uint8')).resize((w,h),3),float)/255-.5
    im=Image.fromarray(np.clip(a+n[...,None]*7,0,255).astype('uint8')); d=ImageDraw.Draw(im); c=w/2
    e=int(26*k); d.rectangle([e,e,w-e,h-e],outline=encre,width=max(1,int(2*k)))
    y=h*.05; V=int(h*vh); vw=int(w*.62); g=grave(photo,box,vw,V,encre,max(5,7*k)); im.paste(Image.new('RGB',g.size,encre),(int(c-vw/2),int(h*.055)),g)
    y=h*(.055+vh)
    y+=.085*h; ligne(d,c,y,'Maison Vérane',SC(int(64*k)),encre)
    y+=.135*h
    f=ajuste(nom,DI,int(96*k),w*.66,2*k); ligne(d,c,y,nom,f,accent,2*k)
    y+=.07*h; ligne(d,c,y,region.upper(),OS(int(36*k)),encre,9*k)
    y+=.095*h; ligne(d,c,y,str(an),OS(int(52*k)),encre,4*k) if an else None
    y=h*.945; f=OS(int(24*k)); d.text((e+95*k,y),vol,font=f,fill=encre,anchor='ls'); d.text((w-e-95*k,y),'75 cl',font=f,fill=encre,anchor='rs'); ligne(d,c,y,mention,OI(int(27*k)),encre)
    return im
E=dict(
 cypres=dict(papier=(243,240,232),encre=(52,44,42),accent=(120,24,34),nom='Clos des Cyprès',region='Bordeaux',an=2018,vol='13,5 % vol.',mention='Élevé en fût de chêne',photo='b122693458c27fd6',box=(0,10,700,330)),
 pierre=dict(papier=(238,232,214),encre=(48,44,38),accent=(48,44,38),nom='La Haute Pierre',region='Bourgogne',an=2020,vol='13 % vol.',mention='Pinot noir',photo='d204c81c3d1040ba',box=(60,120,960,540)),
 rousses=dict(papier=(240,234,222),encre=(62,44,36),accent=(150,62,34),nom='Les Terres Rousses',region='Vallée du Rhône',an=2019,vol='14 % vol.',mention='Syrah et grenache',photo='30b474062afad31f',box=(180,20,840,420)),
 aube=dict(papier=(244,242,234),encre=(58,60,46),accent=(58,60,46),nom='L’Aube Claire',region='Bourgogne',an=2022,vol='13 % vol.',mention='Chardonnay',photo='d459ce6c1872157e',box=(0,40,1000,560)),
 soir=dict(papier=(240,236,224),encre=(40,38,40),accent=(120,92,40),nom='Grand Soir',region='Champagne',an=2016,vol='12 % vol.',mention='Brut nature',photo='0bc168b6f88c823a',box=(180,60,840,440)),
 avril=dict(papier=(246,242,236),encre=(92,62,60),accent=(176,74,70),nom='Rosée d’Avril',region='Provence',an=2023,vol='12,5 % vol.',mention='Grenache et cinsault',photo='ca2b228cbf72e3fc',box=(120,240,768,660)))
def basse(w,h,papier,encre,accent,nom,region,an,vol,mention,**_):   # etiquette large de champagne
    im=etiquette.__globals__['papier_'](w,h,papier); d=ImageDraw.Draw(im); k=w/900; c=w/2; e=int(24*k); q=k*min(1,h/w/.56)
    d.rectangle([e,e,w-e,h-e],outline=accent,width=int(3*k)); d.rectangle([e+9*k,e+9*k,w-e-9*k,h-e-9*k],outline=accent,width=max(1,int(k)))
    ligne(d,c,h*.27,'Maison Vérane',SC(int(72*q)),encre); ligne(d,c,h*.53,nom,ajuste(nom,DI,int(116*q),w*.62,3*k),accent,3*k)
    ligne(d,c,h*.67,region.upper(),OS(int(40*q)),encre,10*q); ligne(d,c,h*.79,str(an),OS(int(50*q)),encre,5*q)
    y=h*.895; f=OS(int(24*q)); d.text((e+100*k,y),vol,font=f,fill=encre,anchor='ls'); d.text((w-e-100*k,y),'75 cl',font=f,fill=encre,anchor='rs'); ligne(d,c,y,mention,OI(int(28*q)),encre)
    return im
def faire(i,w,h,**o):
    if h/w<.8: return basse(w,h,**{**E[i],**o})
    return _f(i,w,h,**o)
def _f(i,w,h,**o): return etiquette(w,h,**{**E[i],**o})
if __name__=='__main__':
    L=[faire(i,900,1100) for i in E]; c=Image.new('RGB',(1500,1240),'grey')
    for j,m in enumerate(L): c.paste(m.resize((490,600),3),(j%3*500,j//3*620))
    c.save('oi/a.png')
