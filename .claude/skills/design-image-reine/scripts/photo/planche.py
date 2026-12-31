import sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor as T
from PIL import Image,ImageDraw
# sheet.py sortie.png fichier_ids (id,split) debut n
out,f,a,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); L=[l.strip().split(',')[:2] for l in open(f)][a:a+n]
def g(x):
    p=f'im/{x[0]}.jpg'
    if not os.path.exists(p): subprocess.run(['curl','-s','-f','-m','15','-o',p,f'https://open-images-dataset.s3.amazonaws.com/{x[1]}/{x[0]}.jpg'])
    try: im=Image.open(p).convert('RGB'); s=im.size; im.thumbnail((228,190)); return x[0],im,s
    except Exception as e: return x[0],None,None
R=list(T(24).map(g,L)); C=8; c=Image.new('RGB',(C*232,((len(R)+C-1)//C)*206),'white'); d=ImageDraw.Draw(c)
for i,(k,im,s) in enumerate(R):
    x,y=i%C*232,i//C*206
    if im: c.paste(im,(x,y))
    d.text((x+2,y+192),f'{a+i} {k[:16]} {s}',fill='black')
c.save(out)
