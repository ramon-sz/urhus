# Vraies photos de bouteilles : detourage, retrait des marques, etiquette de la maison posee sur le verre avec la lumiere de la photo
import numpy as np,cv2,sys
from PIL import Image,ImageFilter,ImageDraw,ImageFont
from scipy.interpolate import PchipInterpolator as PI
from scipy.ndimage import gaussian_filter as gf,gaussian_filter1d as g1,map_coordinates as mc
from etiq import faire,OS
K=3
def charge(n,box=None):
    m=Image.open(f'oi/im/{n}.jpg').convert('RGB'); 
    if box: m=m.crop(box)
    return np.asarray(m.resize((m.width*K,m.height*K),3),float)
def courbe(P,H):          # P : (y,xg,xd) en pixels source -> bords par ligne
    P=np.array(P,float); y=np.arange(H)/K; return PI(P[:,0],P[:,1],extrapolate=True)(y)*K,PI(P[:,0],P[:,2],extrapolate=True)(y)*K
def bords(a,P,r=7,sens=1,doux=5,fixe=()):  # recale chaque bord sur le plus fort contraste
    H,W=a.shape[:2]; L,R=courbe(P,H); g=gf(a.mean(2),(2.5,1.5)); d=np.abs(np.gradient(g,axis=1)); y0,y1=int(P[0][0]*K),int(P[-1][0]*K)
    out=[]
    for B in (L,R):
        B2=B.copy()
        for y in range(max(0,y0),min(H,y1)):
            c=int(round(B[y])); a0=max(1,c-r*K); s=d[y,a0:c+r*K+1]; w=np.exp(-((np.arange(len(s))+a0-c)/(r*K*.7))**2)
            if len(s): B2[y]=a0+np.argmax(s*w)
        from scipy.signal import medfilt
        B2[y0:y1]=g1(medfilt(B2[y0:y1],31),doux); out.append(B2)
    return out
def etale(a,y0,y1,src,L,R,force=1,grain=1.2,marge=0):  # remplace les lignes y0..y1 par le profil horizontal de lignes propres
    H,W=a.shape[:2]; u=np.linspace(0,1,600); prof=[]
    for (s0,s1) in src:
        q=[]
        for y in range(int(s0*K),int(s1*K)): x=L[y]+u*(R[y]-L[y]); q.append(np.stack([np.interp(x,np.arange(W),a[y,:,c]) for c in range(3)],1))
        prof.append((np.mean(q,0),(s0+s1)/2*K))
    r=np.random.default_rng(1); Y0,Y1=int(y0*K),int(y1*K)
    for y in range(Y0,Y1):
        if len(prof)==1: p=prof[0][0]
        else: t=np.clip((y-prof[0][1])/(prof[1][1]-prof[0][1]),0,1); p=prof[0][0]*(1-t)+prof[1][0]*t
        x0,x1=int(np.ceil(L[y]+marge*K)),int(R[y]-marge*K); xs=np.arange(x0,x1); v=(xs-L[y])/(R[y]-L[y])
        n=np.stack([np.interp(v,u,p[:,c]) for c in range(3)],1)+r.normal(0,grain,(len(xs),1))
        f=force*min(1,(y-Y0+1)/(3*K),(Y1-y)/(3*K)); a[y,x0:x1]=a[y,x0:x1]*(1-f)+n*f
def efface(a,masque,r=4):
    return cv2.inpaint(np.clip(a,0,255).astype('uint8'),masque.astype('uint8')*255,r,cv2.INPAINT_TELEA).astype(float)
def pose(a,im,cx,R,xg,xd,yh,yb,ch,cb,ombre,flou=.8,grain=1.5,bord=1.0):
    """im posee sur un cylindre d'axe cx et rayon R (px source), entre xg et xd ; yh,yb au centre ; ch,cb fleche du bord haut et bas (>0 : le centre descend)
    ombre(u) -> multiplicateur RGB, u = position -1..1 dans l'etiquette"""
    if isinstance(im,str):   # etiquette dessinee aux proportions reelles : arc deplie sur le verre
        A=lambda v:np.arcsin(np.clip((v-cx)/R,-.9995,.9995)); w0=1500; im=faire(im,w0,int(w0*(yb-yh)/(R*(A(xd)-A(xg)))))
    H,W=a.shape[:2]; y,x=np.mgrid[0:H,0:W].astype(float); X=(x+.5)/K; Y=(y+.5)/K
    s=np.clip((X-cx)/R,-.9995,.9995); th=np.arcsin(s); tg,td=np.arcsin(np.clip((xg-cx)/R,-.9995,.9995)),np.arcsin(np.clip((xd-cx)/R,-.9995,.9995))
    u=(th-tg)/(td-tg); f=1-np.sqrt(1-s*s)   # 0 au centre, 1 au bord
    T=yh-ch*f; B=yb-cb*f; v=(Y-T)/(B-T); e=np.asarray(im,float); h,w=e.shape[:2]
    # reduction propre avant projection
    pw=int((td-tg)*R*K*1.15); 
    if pw<w: e=np.asarray(im.resize((pw,int(h*pw/w)),Image.LANCZOS),float); h,w=e.shape[:2]
    c=np.stack([mc(e[...,k],[np.clip(v,0,1)*(h-1),np.clip(u,0,1)*(w-1)],order=1) for k in range(3)],2)
    c=gf(c,(flou,flou,0)); m=np.clip(np.minimum((X-xg),(xd-X))*K/bord+.5,0,1)*np.clip(np.minimum(Y-T,B-Y)*K/bord+.5,0,1); m=gf(m,flou*.7)
    c=c*ombre(np.clip((X-xg)/(xd-xg)*2-1,-1,1),np.clip(v,0,1)); c+=np.random.default_rng(2).normal(0,grain,c.shape[:2])[...,None]
    o=gf(np.roll(m,2*K//3,0),1.4)*.35      # fine ombre d'epaisseur du papier
    a=a*(1-(o*(1-m))[...,None]); return a*(1-m[...,None])+c*m[...,None]
def profil(p,teinte=(1,1,1)):   # points (u,luminosite)
    p=np.array(p,float); f=PI(p[:,0],p[:,1]); t=np.array(teinte,float); return lambda u,v:f(u)[...,None]*t
def alpha(L,R,H,W,yt,yb,rt=2,cb=10,cx=None,ct=3):   # masque : bords lateraux + galbe du haut et du fond
    y,x=np.mgrid[0:H,0:W].astype(float); X=x+.5; l=np.minimum(X-L[:,None],R[:,None]-X); m=np.clip(l/1.6+.5,0,1); return m
def sort(a,m,i,box,ratio=None):
    x0,y0,x1,y1=[int(v*K) for v in box]; o=np.dstack([np.clip(a,0,255),m*255])[y0:y1,x0:x1].astype('uint8'); Image.fromarray(o).save(f'ph/b-{i}.png')
def forme(P,H,W,doux=2.2):   # contour ferme (px source) -> alpha lisse
    im=Image.new('L',(W,H),0); ImageDraw.Draw(im).polygon([(x*K,y*K) for x,y in P],fill=255); m=np.asarray(im.filter(ImageFilter.GaussianBlur(doux)),float)/255; return np.clip((m-.5)*2.2+.35,0,1)
