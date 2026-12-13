import sys,asyncio,random
sys.path.insert(0,'/home/claude/ss/web')
import slate_gfx as g
from playwright.async_api import async_playwright
F='/home/claude/ss/web/src/fonts/'
css=''.join(f"@font-face{{font-family:{fam};font-weight:{w};src:url(file://{F}{fam.lower()}-latin-{w}-normal.woff2)}}" for fam,w in [('Sora',600),('Sora',700),('Inter',400),('Inter',500),('Inter',600)])
base=f'<!doctype html><meta charset="utf-8"><style>{css}html,body{{margin:0}}*{{box-sizing:border-box}}</style>'
shield='<svg viewBox="12 6 76 90" width="{w}" height="{h}"><path d="M50 10 84 21v27c0 21-14 35-34 43-20-8-34-22-34-43V21z" fill="{f}"/><path d="M41 76C41 64 59 64 59 52S41 40 41 30" fill="none" stroke="{s}" stroke-width="8" stroke-linecap="round"/><circle cx="41" cy="27" r="7" fill="#2BE8B0"/></svg>'
rnd=random.Random(5);N=25
def qr():
    cells=[[rnd.random()<.5 for _ in range(N)] for _ in range(N)]
    def finder(r,c):
        for i in range(-1,8):
            for j in range(-1,8):
                if 0<=r+i<N and 0<=c+j<N:cells[r+i][c+j]=(0<=i<=6 and 0<=j<=6) and (i in(0,6) or j in(0,6) or (2<=i<=4 and 2<=j<=4))
    finder(0,0);finder(0,N-7);finder(N-7,0)
    return '<svg viewBox="0 0 %d %d" width="300" height="300" shape-rendering="crispEdges">'%(N,N)+''.join(f'<rect x="{c}" y="{r}" width="1" height="1" fill="#0E1B2E"/>' for r in range(N) for c in range(N) if cells[r][c])+'</svg>'
box=f'''<body style="width:1900px;height:1050px;background:#FAFAF8;font-family:Inter;position:relative;color:#0E1B2E">
<div style="position:absolute;left:110px;top:100px;display:flex;align-items:center;gap:22px;font:700 44px Sora">{shield.format(w=62,h=74,f="#0E1B2E",s="#fff")}SafeSteps</div>
<div style="position:absolute;left:104px;bottom:210px;font:700 250px/1 Sora;letter-spacing:-12px">Slate</div>
<div style="position:absolute;left:116px;bottom:120px;font:500 46px Inter;color:#5B677A">Connected camera with a screen</div>
<div style="position:absolute;right:110px;bottom:120px;display:flex;align-items:center;gap:20px;font:600 44px Inter"><span style="width:46px;height:46px;border-radius:50%;background:#0D1930;display:block"></span>Night</div>
<div style="position:absolute;right:110px;top:112px;font:600 40px Inter;color:#5B677A">4-inch touchscreen &nbsp;·&nbsp; 5G &nbsp;·&nbsp; HDMI</div></body>'''
pair=f'''<body style="width:856px;height:540px;background:#FFFFFF;font-family:Inter;position:relative;color:#0E1B2E">
<div style="position:absolute;left:54px;top:60px;font:700 62px/1.05 Sora;letter-spacing:-2px">Scan<br>to pair.</div>
<div style="position:absolute;left:56px;top:230px;width:330px;font:500 26px/1.4 Inter;color:#5B677A">Open SafeSteps and point your camera here.</div>
<div style="position:absolute;left:56px;bottom:52px">{shield.format(w=40,h=48,f="#0E1B2E",s="#fff")}</div>
<div style="position:absolute;right:56px;top:120px">{qr()}</div></body>'''
bars=''.join(f'<span style="display:inline-block;width:{rnd.choice([3,5,8,11])}px;height:150px;background:#0E1B2E;margin-right:{rnd.choice([3,4,6])}px"></span>' for _ in range(52))
board=f'''<body style="width:2000px;height:800px;background:#FDFDFB;font-family:Inter;position:relative;color:#0E1B2E">
<div style="position:absolute;left:0;top:0;right:0;height:150px;background:#0E1B2E;color:#fff;display:flex;align-items:center;padding:0 80px;font:700 58px Sora;letter-spacing:6px">BOARDING PASS<span style="margin-left:auto;font:500 40px Inter;letter-spacing:2px;color:#9FB0C8">ECONOMY</span></div>
<div style="position:absolute;left:80px;top:220px;font:700 210px/1 Sora;letter-spacing:-6px">PHX <span style="color:#2BB894">→</span> LIS</div>
<div style="position:absolute;left:84px;top:470px;display:flex;gap:110px;font:500 34px Inter;color:#7A8597">
<div>GATE<div style="font:700 74px Sora;color:#0E1B2E">B7</div></div><div>SEAT<div style="font:700 74px Sora;color:#0E1B2E">14A</div></div><div>BOARDS<div style="font:700 74px Sora;color:#0E1B2E">7:05</div></div></div>
<div style="position:absolute;right:0;top:150px;bottom:0;width:520px;border-left:6px dashed #C9CED6;padding:70px 60px">{bars}</div></body>'''
passp='''<body style="width:880px;height:1250px;background:#18284A;font-family:Sora;position:relative;color:#C9A85A">
<div style="position:absolute;left:0;right:0;top:250px;text-align:center;font:700 96px Sora;letter-spacing:14px">PASSPORT</div>
<svg viewBox="0 0 200 200" width="330" height="330" style="position:absolute;left:275px;top:520px" fill="none" stroke="#C9A85A" stroke-width="7"><circle cx="100" cy="100" r="84"/><ellipse cx="100" cy="100" rx="38" ry="84"/><path d="M16 100h168M28 58h144M28 142h144"/></svg></body>'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':752,'height':1056})
        for m in ['pet','locate']:
            html=f'{base}<body style="background:#05090F"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 188 264" width="752" height="1056"><rect width="188" height="264" fill="#05090F"/>{g.screen(m).replace("stroke=\"#31435F\" stroke-width=\"2\"","",1)}</svg>'
            open(f'ui_{m}.html','w').write(html);await pg.goto(f'file:///home/claude/ss/render/ui_{m}.html');await pg.wait_for_timeout(500);await pg.screenshot(path=f'ui_{m}.png')
        for name,html,w,h in [('box_top',base+box,1900,1050),('paircard',base+pair,856,540),('boarding',base+board,2000,800),('passport',base+passp,880,1250)]:
            open(f't_{name}.html','w').write(html);q=await b.new_page(viewport={'width':w,'height':h});await q.goto(f'file:///home/claude/ss/render/t_{name}.html');await q.wait_for_timeout(600);await q.screenshot(path=f'{name}.png');await q.close()
        await b.close()
asyncio.run(main())
from PIL import Image
S=Image.new('RGB',(1700,640),'#444');x=0
for n,hh in [('ui_pet',620),('ui_locate',620),('box_top',300),('paircard',300)]:
    i=Image.open(n+'.png').convert('RGB');i=i.resize((round(i.width*hh/i.height),hh));S.paste(i,(x,10));x+=i.width+10
i=Image.open('boarding.png').convert('RGB').resize((700,280));S.paste(i,(900,330));i=Image.open('passport.png').convert('RGB').resize((211,300));S.paste(i,(1440,10))
S.save('tex3_check.png')
