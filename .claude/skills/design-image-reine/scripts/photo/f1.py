import sys; sys.path.insert(0,'ph')
from bout import *
from multiprocessing import Pool
def galbe(P,H,W,flou=1.6):      # alpha lisse depuis les bords (y,xg,xd)
    L,R=courbe(P,H); y,x=np.mgrid[0:H,0:W].astype(float); X=x+.5; m=np.clip(np.minimum(X-L[:,None],R[:,None]-X)/1.5+.5,0,1); 
    for a_,b_,q in ((P[0],P[1],-1),(P[-1],P[-2],1)):   # haut et fond bombes, dans le prolongement du contour
        hw=(a_[2]-a_[1])/2; pente=abs(a_[0]-b_[0])/max(.5,(abs(a_[1]-b_[1])+abs(a_[2]-b_[2]))/2); d=min(pente*hw/2,3.2); c0=(a_[1]+a_[2])/2; u=np.clip((X/K-c0)/hw,-1,1); lim=a_[0]+q*d*(1-u*u); Y=(y+.5)/K; hors=((Y-lim)*q>0); m=np.where(hors,0,np.where((Y-a_[0])*q>0,(np.abs(X/K-c0)<hw).astype(float),m))
    return np.clip((gf(m,flou)-.5)*1.8+.42,0,1),L,R
def blanc(a,seuil=232,flou=1.3):  # detourage sur fond blanc : ce qui touche le bord et reste clair est du fond
    g=(a.min(2)>seuil).astype('uint8'); n,l=cv2.connectedComponents(g); b=np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]]); f=np.isin(l,b[b>0]); m=gf(1-f.astype(float),flou+.6); return np.clip((m-.5)*2+.28,0,1)
def trait(a,zone,sigma,ecart,clair=False,dil=5,canal=None):
    y0,y1,x0,x1=[int(v*K) for v in zone]; g=a.mean(2) if canal is None else a[...,canal]; b=gf(g,sigma); t=np.zeros(g.shape,bool); d=(g-b if clair else b-g)[y0:y1,x0:x1]; t[y0:y1,x0:x1]=d>ecart; return cv2.dilate(t.astype('uint8'),np.ones((dil,dil)))
def cypres():
    a=charge('02eae24b8e4b123e'); H,W=a.shape[:2]
    P=[(32.5,163,231),(35,158.5,235),(39,157,237),(49,156.5,237.5),(55,154,240.5),(82,154,240.5),(87,156,238.5),(215,155,247),(262,153,250),(280,146,255),(293,135,266),(305,121,279),(320,107,294),(340,94.5,310),(360,88,319.5),(380,87,321.5),(450,87,322),(750,90.5,324),(900,92.5,328.5),(955,93.5,331),(972,96,330),(984,102,320),(994,113,300),(1001,136,270),(1005.5,170,238)]
    m,L,R=galbe(P,H,W)
    etale(a,99,213.5,[(92,98)],L,R,grain=1.5)
    a=efface(a,trait(a,(57,70,153,242),20,10,canal=0),5)
    a=efface(a,trait(a,(936,966,135,205),12,5,True,9),6); a=efface(a,trait(a,(960,986,304,317),8,14,False,7),6)
    lum=profil([(-1,.62),(-.95,.78),(-.8,.90),(-.4,.97),(0,.985),(.5,.965),(.82,.92),(.95,.80),(1,.68)],(.98,.985,1))
    return 'cypres',pose(a,'cypres',204.5,117.2,89.3,321.5,456,757,3,9,lum,.7),m,(75,20,345,1015)
def pierre():
    a=charge('04ccc295dcd850e9'); H,W=a.shape[:2]; m=blanc(a)
    P=[(45,130,218),(60,125,222),(95,125,222),(105,127,219),(208,127,221),(232,126,223),(300,115,234),(400,86,263),(500,59,290),(600,51.5,299),(900,51.5,299),(960,60,290)]; L,R=courbe(P,H)
    u=(np.arange(W)[None]-L[:,None])/(R-L)[:,None]; pr=PI([-1,0,.06,.2,.45,.7,.92,1,2],[.45,.5,.78,1,.94,.98,.76,.5,.45])(np.clip(u,-1,2)); yy=(np.arange(H)[:,None]+.5)/K; fl=3.2*(1-(2*u-1)**2)   # filet dore sans nom
    f=gf((np.clip(np.minimum(yy-(206.5+fl),(226.5+fl)-yy)*K+.5,0,1)*((u>0)&(u<1))),.7)[...,None]; a=a*(1-f)+pr[...,None]*np.array([206,184,128])*f
    a=efface(a,cv2.dilate((gf(a,(2,2,0)).mean(2)>150).astype('uint8')*0,np.ones((3,3)))) if 0 else a
    # medaillon de col : on garde le papier, on change le texte
    y,x=np.mgrid[0:H,0:W]/K; o=(((x-174.5)/66)**2+((y-390)/33)**2)<1; md=cv2.morphologyEx(((a.min(2)>125)&o).astype('uint8'),cv2.MORPH_CLOSE,np.ones((41,41))); md=gf(md.astype(float),1.6)[...,None]; pa=np.array([232,226,206])*(1.0-.10*np.abs((x-174.5)/66)[...,None]**2.5)+np.random.default_rng(4).normal(0,1.5,(H,W,1)); a=a*(1-md)+pa*md
    im=Image.fromarray(np.clip(a,0,255).astype('uint8')); d=ImageDraw.Draw(im); d.text((174.5*K,404*K),'2020',font=OS(25*K),fill=(58,54,46),anchor='ms'); a=np.asarray(im.filter(ImageFilter.GaussianBlur(.6)),float)*o[...,None]+a*(1-o[...,None])
    lum=profil([(-1,.62),(-.96,.78),(-.85,.90),(-.5,.97),(0,.985),(.5,.97),(.85,.90),(.96,.78),(1,.60)])
    return 'pierre',pose(a,'pierre',175,124.6,50.8,299.2,677,916.5,10.5,17,lum,.7),m,(30,30,320,1005)
def aube():
    a=charge('758de2f0c9fda72a'); H,W=a.shape[:2]; m=blanc(a,238)
    # verre tire du citron vert vers l'or pale, capsule en cire paille
    hsv=cv2.cvtColor((np.clip(a,0,255)/255).astype('float32'),cv2.COLOR_RGB2HSV); h=hsv[...,0]; v=(h>45)&(h<110)&(hsv[...,1]>.12); vf=gf(v.astype(float),2)
    h2=np.where(v,h-(h-47)*.86,h); s2=hsv[...,1]*(1-.40*vf); w2=hsv[...,2]*(1-.13*vf); cap=((h<30)|(h>345))&(hsv[...,1]>.35)&(np.arange(H)[:,None]<222*K); cf=gf(cap.astype(float),1.5)
    q=cv2.cvtColor(np.dstack([h2,s2,w2]).astype('float32'),cv2.COLOR_HSV2RGB)*255.; tq=((h>120)&(h<230)&(hsv[...,2]>.15)); tf=gf(tq.astype(float),2)[...,None]; gq=q.mean(2,keepdims=True)*np.array([.98,1,.86]); q=q*(1-tf)+gq*tf; lu=a.max(2)/245.; cire=np.dstack([lu*214,lu*190,lu*132]); a=q*(1-cf[...,None])+cire*cf[...,None]
    lum=profil([(-1,.80),(-.95,.90),(-.8,.96),(-.3,1),(.3,.985),(.8,.94),(.95,.87),(1,.78)],(1,1,.985))
    return 'aube',pose(a,'aube',152.5,128,33.5,276.5,682,888,1.2,3.5,lum,.7),m,(5,20,300,1010)
def soir():
    a=charge('046cc588de5ce29f'); H,W=a.shape[:2]
    P=[(57.5,306,379),(61,300,385),(70,298.5,388),(100,298,389),(150,298.5,389.5),(172,300,388),(185,301.5,388),(240,300,390),(300,296,395),(350,287,402),(400,273,415),(450,254,433),(500,239,446),(550,228,456),(600,222,460.5),(650,220,462),(700,219,462),(900,218,460),(915,219,458.5),(930,223,453),(943,233,441),(953,248,424),(961,272,400),(966,300,370)]
    m,L,R=galbe(P,H,W)
    z=trait(a,(196,424,302,372),16,5,True,9); yy=np.arange(H)[:,None]/K; xx=np.arange(W)[None]/K
    arc=404+20*np.exp(-((xx-339)/26)**2); z=z*((yy<arc-6)).astype('uint8'); a=efface(a,z,8); zn=gf(((yy<arc-6)&(yy>200)&(xx>302)&(xx<374)).astype(float),6)[...,None]; gr=np.minimum(gf(a.mean(2),4)[...,None],60)*np.array([.99,1,1.02]); a=a*(1-zn)+gr*zn
    lum=profil([(-1,.55),(-.95,.70),(-.8,.88),(-.5,.97),(0,.93),(.4,.95),(.75,.97),(.92,.82),(1,.58)])
    return 'soir',pose(a,'soir',340,121.6,218.6,461.8,741,907,11,17,lum,.7),m,(195,40,485,985)
def avril():
    a=charge('02f58b81b8eff066'); H,W=a.shape[:2]
    P=[(18,401,469),(20.5,396,474.5),(26,394,478),(50,393.5,479),(60,391.5,481),(100,391,481.5),(200,391,481.5),(204,393,479.5),(225,392.5,481),(243,389.5,484),(255,383,491),(270,371,503),(285,357,517),(300,345,528),(320,333,538.5),(340,325,544),(360,321,546.5),(400,320.5,547),(600,319,546),(880,317.5,545),(915,319,543.5),(930,323,539),(941,332,530),(950,346,517),(957,362,498),(962,384,478)]
    m,L,R=galbe(P,H,W)
    a=efface(a,trait(a,(930,952,462,520),9,7,False,7),5)
    # la photo est prise sous les arbres : on retire le vert reflete
    g=a.copy(); vert=np.clip(a[...,1]-(a[...,0]*.62+a[...,2]*.38),0,None); g[...,1]-=vert*.9; g[...,0]+=vert*.35; a=g*np.array([1.07,1.0,.97])
    bl=np.clip(a[...,2]-a[...,0]*.86,0,None); a[...,2]-=bl*.9; a[...,1]-=bl*.25; y=np.arange(H)[:,None]/K; t=np.clip((y-206)/8,0,1); a=a*(1-t[...,None])+ (255*(np.clip(a,0,255)/255)**.66*np.array([1.0,.93,.92]))*t[...,None]
    lum=profil([(-1,.74),(-.95,.86),(-.7,.95),(-.2,1),(.3,.98),(.8,.93),(1,.84)],(1,.99,.975))
    return 'avril',pose(a,'avril',432,113.6,319.8,536,538.5,871.5,1,18,lum,.7),m,(300,5,565,972)
def rousses():
    a=charge('05042c1c59b415c5'); H,W=a.shape[:2]; y,x=np.mgrid[0:H,0:W]/K
    P=[(78.5,521,589),(82,516,594),(95,513.5,597),(100,511,598.5),(126,510.5,599),(130,513,597),(200,512,598),(249,510,599.5),(300,503,606),(350,489,618),(380,480,626),(400,473,632),(440,460,644),(480,451,653),(520,444,660),(570,438,666),(640,436,671),(800,435,672.5),(900,436,672),(935,438,669),(950,446,662),(960,458,650),(968,478,630),(972,510,600)]
    m,L,R=galbe(P,H,W); etale(a,216,241,[(208,214),(243,246)],L,R,grain=1.4)
    # collerette
    c=[(471,392),(485,386),(500,382),(520,379.5),(540,381.5),(556,391),(572,399),(590,401),(608,395),(624,385.5),(630,392),(637,410),(645,437),(640,446),(618,450.5),(592,453),(572,457),(558,466),(542,474),(524,476),(506,472),(490,461),(476,457),(455.5,455),(460,432),(466,410)]
    n=np.array(c); n=np.vstack([n,n[:1]]); t=np.arange(len(n)); u=np.linspace(0,len(c),400); from scipy.interpolate import CubicSpline as CS
    def masque(k):
        q=np.stack([PI(t,n[:,0])(u),PI(t,n[:,1])(u)],1); g=q.mean(0); q=g+(q-g)*k; im=Image.new('L',(W,H),0); ImageDraw.Draw(im).polygon([(X*K,Y*K) for X,Y in q],fill=255); return gf(np.asarray(im,float)/255,1.5)
    md=masque(1.035); s=(x-(459+(644-459)/2))/93; pa=np.array([216,208,196])*PI([-1.2,-1,-.75,-.2,.3,.8,1,1.2],[.66,.74,.93,1.02,1,.93,.8,.7])(np.clip(s,-1.2,1.2))[...,None]+np.random.default_rng(4).normal(0,1.6,(H,W,1)); fil=masque(.965)-masque(.945)
    pa=pa*(1-fil[...,None]*.55)+np.array([92,58,44])*fil[...,None]*.55
    im=Image.fromarray(np.clip(pa,0,255).astype('uint8')); d=ImageDraw.Draw(im); d.text((536*K,449*K),'2019',font=OS(30*K),fill=(82,50,40),anchor='ms'); pa=np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)),float); a=a*(1-md[...,None])+pa*md[...,None]
    lum=profil([(-1,.60),(-.95,.74),(-.82,.86),(-.4,.95),(0,.93),(.4,.90),(.8,.85),(.95,.77),(1,.66)],(1,.985,.955))
    a=pose(a,'rousses',553,120,433.6,664.5,645.5,926,4.5,12,lum,1.1,1.8)
    b=np.clip(a,0,255); Image.fromarray(b.astype('uint8')).save('ph/scene.png')
    # reflets verts des arbres neutralises sur la bouteille isolee
    g=b.mean(2,keepdims=True); v=gf(np.clip(b[...,1]-(b[...,0]+b[...,2])/2,0,None),2)[...,None]; w=np.clip(v/10,0,1)*.85; b=b*(1-w)+g*w
    return 'rousses',b,m,(425,70,682,980)
def lance(f):
    i,a,m,b=globals()[f](); sort(a,m,i,b); return i
if __name__=='__main__':
    q=sys.argv[1:] or ['cypres','pierre','aube','soir','avril','rousses']
    with Pool(4) as p: print(p.map(lance,q))
    L=[Image.open(f'ph/b-{i}.png') for i in ['cypres','pierre','aube','soir','avril','rousses']]; h=1500; c=Image.new('RGB',(6*470,h+60),(226,222,215))
    for j,m in enumerate(L): m=m.resize((int(m.width*h/m.height),h),3); c.paste(m,(j*470+(470-m.width)//2,30),m)
    c.save('oi/a.png')
