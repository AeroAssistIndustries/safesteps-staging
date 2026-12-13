import sys,asyncio,re
sys.path.insert(0,'/home/claude/ss/web')
import slate_gfx as g
from playwright.async_api import async_playwright
from PIL import Image
F='/home/claude/ss/web/src/fonts/'
css=''.join(f"@font-face{{font-family:{fam};font-weight:{w};src:url(file://{F}{fam.lower()}-latin-{w}-normal.woff2)}}" for fam,w in [('Sora',600),('Sora',700),('Inter',400),('Inter',500),('Inter',600)])
base=f'<!doctype html><meta charset="utf-8"><style>{css}html,body{{margin:0}}*{{box-sizing:border-box}}</style>'
tv=g.tv().replace('class="tvv c-night"','style="--b1:#16243B;--b2:#0E1B2E;--b3:#0A1322;--st:#31435F;--gr:#05090F"')
tv=re.sub(r'<svg ','<svg xmlns="http://www.w3.org/2000/svg" width="3040" height="1720" ',tv,1)
phone='''<body style="width:720px;height:1520px;background:linear-gradient(180deg,#0B1220,#05080F);color:#F4F6F8;font-family:Inter;display:flex;flex-direction:column;align-items:center">
<div style="margin-top:150px;font:500 34px Inter;color:#9AA7BD">9:42</div>
<div style="margin-top:150px;width:420px;height:420px;border-radius:50%;background:conic-gradient(#2BE8B0 0 68%,#1B2638 68% 100%);display:flex;align-items:center;justify-content:center"><div style="width:360px;height:360px;border-radius:50%;background:#070C16;display:flex;flex-direction:column;align-items:center;justify-content:center"><div style="font:700 120px Sora;letter-spacing:-4px">68<span style="font-size:56px;color:#9AA7BD">%</span></div></div></div>
<div style="margin-top:70px;font:600 44px Sora">Charging</div>
<div style="margin-top:14px;font:500 30px Inter;color:#2BE8B0">from your Slate</div>
<div style="margin-top:auto;margin-bottom:120px;padding:22px 40px;border-radius:40px;background:#121B2B;font:500 28px Inter;color:#9AA7BD">Full in about 40 min</div></body>'''
batt='''<body style="width:1000px;height:1100px;background:#0C0F14;color:#E9EDF3;font-family:Inter;padding:70px 70px">
<div style="font:700 70px Sora;letter-spacing:-1px">SafeSteps Slate</div>
<div style="font:500 36px Inter;color:#9AA7BD;margin-top:8px">Rechargeable lithium-ion battery</div>
<div style="margin-top:110px;font:700 150px Sora;letter-spacing:-5px;color:#2BE8B0">8,000<span style="font-size:64px;color:#E9EDF3;letter-spacing:0"> mAh</span></div>
<div style="font:600 64px Sora;margin-top:10px">29.6 Wh &nbsp;·&nbsp; 3.7 V</div>
<div style="margin-top:150px;border-top:3px solid #2A3342;padding-top:36px;font:500 32px Inter;color:#9AA7BD;line-height:1.5">Under the 100 Wh carry-on limit.<br>Do not open, crush or heat.</div></body>'''
card='''<body style="width:856px;height:540px;background:#F3F1EC;font-family:Inter;position:relative">
<div style="position:absolute;left:0;top:0;bottom:0;width:150px;background:#0E1B2E"></div>
<div style="position:absolute;left:210px;top:150px;font:500 30px Inter;color:#7A8597;letter-spacing:6px">ROOM</div>
<div style="position:absolute;left:204px;top:186px;font:700 170px Sora;color:#0E1B2E;letter-spacing:-6px">614</div>
<div style="position:absolute;right:50px;bottom:44px;width:120px;height:14px;border-radius:7px;background:#2BE8B0"></div></body>'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
        for name,html,w,h in [('tv_full',base+'<body style="background:#05090F">'+tv,3040,1720),('phone_ui',base+phone,720,1520),('batt_label',base+batt,1000,1100),('keycard',base+card,856,540)]:
            open(f't_{name}.html','w').write(html);pg=await b.new_page(viewport={'width':w,'height':h})
            await pg.goto(f'file:///home/claude/ss/render/t_{name}.html');await pg.wait_for_timeout(600);await pg.screenshot(path=f'{name}.png');await pg.close()
        await b.close()
asyncio.run(main())
im=Image.open('tv_full.png');im.crop((112*4,36*4,608*4,322*4)).save('tv_ui.png');print(Image.open('tv_ui.png').size)
S=Image.new('RGB',(1500,700),'#333');x=0
for n,hh in [('tv_ui',600),('phone_ui',680),('batt_label',600),('keycard',300)]:
    i=Image.open(n+'.png').convert('RGB');i=i.resize((round(i.width*hh/i.height),hh));S.paste(i,(x,10));x+=i.width+10
S.save('tex2_check.png')
