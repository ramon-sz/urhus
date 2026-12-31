import sys, os; os.makedirs("vin",exist_ok=True)
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont as inst
from PIL import Image,ImageDraw,ImageFont
import numpy as np
P=sys.argv[1]  # dossier + préfixe des woff2 variables, terminé par « wght- » (npm : @fontsource-variable/cormorant-garamond)
for st,w in(('normal',400),('normal',600),('italic',500)):
    f=TTFont(P+st+'.woff2'); f=inst(f,{'wght':w}); f.flavor=None; f.save(f'vin/{st}{w}.ttf')
F=lambda n,s:ImageFont.truetype(f'vin/{n}.ttf',s)
def etiq(nom,l1,l2,cru,an,region,fond=(238,229,212),encre=(58,44,36),accent=(104,28,38)):
    W,H=1100,1240; rng=np.random.default_rng(3); a=np.ones((H,W,3))*fond; a+=rng.normal(0,2.4,(H,W,1)); a+=np.repeat(rng.normal(0,1.6,(H//2,W,1)),2,0)
    im=Image.fromarray(a.clip(0,255).astype('uint8')); d=ImageDraw.Draw(im)
    def t(y,s,f,c=encre,sp=0):
        w=sum(d.textlength(ch,font=f)+sp for ch in s)-sp; x=(W-w)/2
        for ch in s: d.text((x,y),ch,font=f,fill=c,anchor='ls'); x+=d.textlength(ch,font=f)+sp
    t(190,'V',F('italic500',120),accent); t(268,'Maison Vérane',F('normal400',56),encre,2); d.line((W/2-60,318,W/2+60,318),fill=accent,width=3)
    t(520,l1,F('normal600',92),encre,12); s=118
    while sum(d.textlength(c,font=F('normal600',s))+10 for c in l2)>800: s-=4
    t(520+s+18,l2,F('normal600',s),encre,10); d.line((290,700,W-290,700),fill=encre,width=2)
    t(774,cru,F('italic500',58)); t(930,an,F('normal400',104),accent,8); t(1120,region,F('normal600',40),encre,14)
    d.rectangle((44,44,W-44,H-44),outline=(170,140,96),width=3); im.save(f'vin/e_{nom}.png')
etiq('cypres','CLOS DES','CYPRÈS','Grande réserve','2018','BORDEAUX')
etiq('pierre','LA HAUTE','PIERRE','Vieilles vignes','2020','BOURGOGNE',(232,226,214))
etiq('rousses','LES TERRES','ROUSSES','Vendange de nuit','2019','RHÔNE',(226,212,194))
etiq('aube','L’AUBE','CLAIRE','Sur lies fines','2022','BOURGOGNE',(244,240,230),accent=(150,116,52))
etiq('soir','GRAND','SOIR','Brut nature','2016','CHAMPAGNE',(240,236,228),accent=(150,116,52))
etiq('avril','ROSÉE','D’AVRIL','Pressurage direct','2023','PROVENCE',(246,236,228),accent=(176,82,74))
