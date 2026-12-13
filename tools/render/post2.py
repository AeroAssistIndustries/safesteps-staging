import json,os,sys
from PIL import Image
import numpy as np
IMG='/home/claude/ss/web/src/img/'
def feather(im,fx,fb):
    a=np.asarray(im).astype(np.float32).copy();h,w=a.shape[:2]
    ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
    x=np.arange(w);rx=ss(np.minimum(x,w-1-x)/max(1,fx*w));y=np.arange(h);ry=ss((h-1-y)/max(1,fb*h))
    a[...,3]*=rx[None,:]*ry[:,None];return Image.fromarray(a.astype(np.uint8),'RGBA')
def bbox(im,thr=60):return im.split()[3].point(lambda v:255 if v>thr else 0).getbbox()
def crop_pad(path,out,maxw,pxf=.06,pyf=.05,q=88,fe=(.09,.07),anch=None):
    im=Image.open(path).convert('RGBA');b=bbox(im);w,h=im.size;px=int((b[2]-b[0])*pxf);py=int((b[3]-b[1])*pyf)
    box=(max(0,b[0]-px),max(0,b[1]-py),min(w,b[2]+px),min(h,b[3]+int(py*2.4)));c=feather(im.crop(box),fe[0],fe[1]);cw,ch=c.size
    if c.width>maxw:c=c.resize((maxw,round(maxw*c.height/c.width)),Image.LANCZOS)
    c.save(IMG+out,quality=q,method=6);r={'size':list(c.size)}
    if anch:r['pts']=[[round((x*w-box[0])/cw*100,2),round((y*h-box[1])/ch*100,2)] for x,y in json.load(open(anch))]
    return r
meta=json.load(open('meta.json'));have=lambda f:os.path.exists(f)
if have('f_exploded.png'):meta['exploded']=crop_pad('f_exploded.png','slate-exploded.webp',1800,.04,.06,86,(.03,.08),'f_exploded.json')
if have('f_back2.png'):meta['back']=crop_pad('f_back2.png','slate-back.webp',640,.16,.045)['size']
if have('f_foot.png'):meta['foot']=crop_pad('f_foot.png','slate-foot.webp',640,.12,.045)['size']
for n,o in [('hang','slate-hang'),('stick','slate-stick'),('stand','slate-stand'),('plug','slate-plug')]:
    if have(f'f_{n}.png'):
        im=Image.open(f'f_{n}.png').convert('RGB').resize((1120,840),Image.LANCZOS);im.save(IMG+o+'.webp',quality=88,method=6)
for n,o,w in [('tv','slate-tv',1600),('nightroom','slate-room',1600)]:
    if have(f'f_{n}.png'):
        im=Image.open(f'f_{n}.png').convert('RGB');im.save(IMG+o+'.webp',quality=90,method=6);meta[o]=list(im.size)
        s=im.resize((900,round(900*im.height/im.width)),Image.LANCZOS);s.save(IMG+o+'-s.webp',quality=86,method=6);meta[o+'-s']=list(s.size)
if have('f_ports.png'):
    im=Image.open('f_ports.png').convert('RGBA');w,h=im.size;an=json.load(open('f_ports.json'))
    x0=float(os.environ.get('PX0','.28'));x1=float(os.environ.get('PX1','.80'));box=(int(w*x0),0,int(w*x1),h);cw,ch=box[2]-box[0],h
    yy=np.linspace(0,1,ch)[:,None,None];top=np.array([245,247,250]);bot=np.array([222,227,234]);bgA=(top*(1-yy)+bot*yy).repeat(cw,1).astype(np.uint8)
    bg=Image.fromarray(bgA,'RGB').convert('RGBA');bg.alpha_composite(im.crop(box));out=bg.convert('RGB')
    if out.width>1100:out=out.resize((1100,round(1100*ch/cw)),Image.LANCZOS)
    out.save(IMG+'slate-ports.webp',quality=84,method=6);meta['ports']={'size':list(out.size),'pts':[[round((x*w-box[0])/cw*100,2),round(y*100,2)] for x,y in an]}
if have('spin2/s_35.png') and '--spin' in sys.argv:
    fr=[Image.open(f'spin2/s_{i:02d}.png').convert('RGBA') for i in range(36)];fw,fh=fr[0].size;sp=Image.new('RGBA',(fw*6,fh*6),(0,0,0,0))
    for i,f in enumerate(fr):sp.paste(f,((i%6)*fw,(i//6)*fh))
    sp.save(IMG+'slate-spin.webp',quality=80,method=6);meta['spin']=[fw,fh]
json.dump(meta,open('meta.json','w'),indent=1)
for f in sorted(os.listdir(IMG)):
    if f.startswith('slate-'):print(f,os.path.getsize(IMG+f)//1024,'KB',Image.open(IMG+f).size)
print({k:meta[k] for k in meta if k not in('callouts',)})
