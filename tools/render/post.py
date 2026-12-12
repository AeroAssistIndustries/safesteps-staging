import json,os
from PIL import Image
IMG='/home/claude/ss/web/src/img/'
import numpy as np
def feather(im,fx,fb):
    a=np.asarray(im).astype(np.float32).copy();h,w=a.shape[:2]
    def ss(t):
        t=np.clip(t,0,1);return t*t*(3-2*t)
    x=np.arange(w);rx=ss(np.minimum(x,w-1-x)/max(1,fx*w));y=np.arange(h);ry=ss((h-1-y)/max(1,fb*h))
    a[...,3]*=rx[None,:]*ry[:,None];return Image.fromarray(a.astype(np.uint8),'RGBA')
def body_bbox(im,thr=60):
    a=im.split()[3].point(lambda v:255 if v>thr else 0);return a.getbbox()
V=['night','paper','signal','rescue']
ims={v:Image.open(f'f_hero_{v}.png').convert('RGBA') for v in V}
bbs=[body_bbox(i) for i in ims.values()]
x0=min(b[0] for b in bbs);y0=min(b[1] for b in bbs);x1=max(b[2] for b in bbs);y1=max(b[3] for b in bbs)
W,H=ims['night'].size;px=int((x1-x0)*.16);py=int((y1-y0)*.045)
box=(max(0,x0-px),max(0,y0-py),min(W,x1+px),min(H,y1+int(py*2.2)))
cw,ch=box[2]-box[0],box[3]-box[1];meta={'hero':[cw,ch]}
for v,im in ims.items():
    c=feather(im.crop(box),.09,.07);c.save(IMG+f'slate-{v}.webp',quality=90,method=6)
    s=c.resize((360,round(360*ch/cw)),Image.LANCZOS);s.save(IMG+f'slate-{v}-s.webp',quality=88,method=6);meta['small']=list(s.size)
an=json.load(open('f_hero_night.json'));meta['callouts']={k:[round((x*W-box[0])/cw*100,2),round((y*H-box[1])/ch*100,2)] for k,(x,y) in an.items()}
def crop_pad(path,out,maxw,pxf=.06,pyf=.05,q=88,fe=(.09,.07)):
    im=Image.open(path).convert('RGBA');b=body_bbox(im);w,h=im.size;px=int((b[2]-b[0])*pxf);py=int((b[3]-b[1])*pyf)
    c=im.crop((max(0,b[0]-px),max(0,b[1]-py),min(w,b[2]+px),min(h,b[3]+int(py*2.4))))
    c=feather(c,fe[0],fe[1])
    if c.width>maxw:c=c.resize((maxw,round(maxw*c.height/c.width)),Image.LANCZOS)
    c.save(IMG+out,quality=q,method=6);return list(c.size)
meta['back']=crop_pad('f_back.png','slate-back.webp',640,.16,.045)
meta['group']=crop_pad('f_group.png','slate-group.webp',1700,.04,.06,fe=(.035,.09))
g=Image.open(IMG+'slate-group.webp');gs=g.resize((900,round(900*g.height/g.width)),Image.LANCZOS);gs.save(IMG+'slate-group-s.webp',quality=86,method=6);meta['group_s']=list(gs.size)
m=Image.open('f_macro.png').convert('RGBA');bg=Image.new('RGBA',m.size,'#070E1A');bg.alpha_composite(m);bg=bg.convert('RGB').resize((1400,round(1400*m.height/m.width)),Image.LANCZOS);bg.save(IMG+'slate-macro.webp',quality=84,method=6);meta['macro']=list(bg.size)
fr=[Image.open(f'spin/s_{i:02d}.png').convert('RGBA') for i in range(36)];fw,fh=fr[0].size
sp=Image.new('RGBA',(fw*6,fh*6),(0,0,0,0))
for i,f in enumerate(fr):sp.paste(f,((i%6)*fw,(i//6)*fh))
sp.save(IMG+'slate-spin.webp',quality=80,method=6);meta['spin']=[fw,fh]
json.dump(meta,open('meta.json','w'),indent=1)
for f in sorted(os.listdir(IMG)):
    if f.startswith('slate-'):print(f,os.path.getsize(IMG+f)//1024,'KB')
print(meta)
