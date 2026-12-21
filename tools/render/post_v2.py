import os, json, sys, subprocess
from PIL import Image
import numpy as np
os.chdir('/home/claude/ss/render'); IMG='/home/claude/ss/web/src/img/'
subprocess.run([sys.executable,'post.py'],check=True,stdout=subprocess.DEVNULL)
subprocess.run([sys.executable,'post2.py','--spin'],check=True,stdout=subprocess.DEVNULL)
for n in ['nursery','pet','kit','box']:
    im=Image.open(f'f_{n}.png').convert('RGB').resize((1600,1000),Image.LANCZOS); im.save(IMG+f'slate-{n}.webp',quality=90,method=6); im.resize((900,562),Image.LANCZOS).save(IMG+f'slate-{n}-s.webp',quality=86,method=6)
a=Image.open('f_studio_a.png').convert('RGB'); a.save(IMG+'slate-studio.webp',quality=90,method=6); a.resize((900,round(900*a.height/a.width)),Image.LANCZOS).save(IMG+'slate-studio-s.webp',quality=86,method=6)
for n,o in [('b','pair'),('c','detail')]: Image.open(f'f_studio_{n}.png').convert('RGB').resize((1400,875),Image.LANCZOS).save(IMG+f'slate-studio-{o}.webp',quality=90,method=6)
t=Image.open('f_talk.png').convert('RGBA'); A=np.asarray(t).astype(np.float32).copy(); h,w=A.shape[:2]
ss=lambda v:(lambda v:v*v*(3-2*v))(np.clip(v,0,1)); x=np.arange(w); rx=ss(np.minimum(x,w-1-x)/(.16*w)); y=np.arange(h); ry=ss((h-1-y)/(.06*h))
A[...,3]=np.where(A[...,3]>250,A[...,3],A[...,3]*rx[None,:]*ry[:,None]); Image.fromarray(A.astype(np.uint8),'RGBA').resize((900,1200),Image.LANCZOS).save(IMG+'slate-talk.webp',quality=90,method=6)
m=Image.open('f_privacy.png').convert('RGBA'); bg=Image.new('RGBA',m.size,'#070E1A'); bg.alpha_composite(m); bg.convert('RGB').resize((1400,round(1400*m.height/m.width)),Image.LANCZOS).save(IMG+'slate-privacy.webp',quality=86,method=6)
print(json.dumps(json.load(open('meta.json'))))
