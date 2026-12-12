import sys,asyncio
sys.path.insert(0,'/home/claude/ss/web')
import slate_gfx as g
from playwright.async_api import async_playwright
from PIL import Image,ImageDraw,ImageFilter
F='/home/claude/ss/web/src/fonts/'
css=''.join(f"@font-face{{font-family:{fam};font-weight:{w};src:url(file://{F}{fam.lower()}-latin-{w}-normal.woff2)}}" for fam,w in [('Sora',600),('Sora',700),('Inter',500),('Inter',600)])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':752,'height':1056})
        for m in ['guard','baby','music','sos']:
            html=f'<!doctype html><meta charset="utf-8"><style>{css}html,body{{margin:0;background:#05090F}}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 188 264" width="752" height="1056"><rect width="188" height="264" fill="#05090F"/>{g.screen(m).replace("stroke=\"#31435F\" stroke-width=\"2\"","")}</svg>'
            open(f'ui_{m}.html','w').write(html)
            await pg.goto(f'file:///home/claude/ss/render/ui_{m}.html');await pg.wait_for_timeout(500);await pg.screenshot(path=f'ui_{m}.png')
        await b.close()
asyncio.run(main())
# speaker grille mask: white = hole. 52 x 15 mm at 40 px/mm
W,H=2080,600;im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im)
pitch=4.33*40/3*0.75  # ~ 13px/3 = 4.33mm pitch scaled
px=int(4.33/1*40*0.5);row=0;y=px
import math
step=2.0*40   # 2 mm pitch
r=0.55*40     # 1.1 mm holes
y=step*0.7;row=0
while y<H-step*0.4:
    x=step*0.7+(step/2 if row%2 else 0)
    while x<W-step*0.5:
        d.ellipse([x-r,y-r,x+r,y+r],fill=255);x+=step
    y+=step*0.866;row+=1
im.filter(ImageFilter.GaussianBlur(2)).save('dots.png');print('dots rows',row)
