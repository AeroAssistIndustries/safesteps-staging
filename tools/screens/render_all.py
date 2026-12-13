import asyncio,os
from playwright.async_api import async_playwright
from PIL import Image
g2=open('gen2.py').read(); exec(g2[:g2.index('\nasync def main')]); S2=dict(S)
g3=open('gen3.py').read(); exec(g3[:g3.index('\nasync def main')]); S2.update(S); S=S2
exec(open('gen4.py').read())
exec(open('gen5.py').read())
exec(open('gen6.py').read())
DARK={'baby','pet','sos','alerts','arrived','monitor','camera','fakecall','impact','helpcard'}
CSS+='''
html,body{background:transparent}
.btn{border-radius:99px}.card{border-radius:20px;box-shadow:0 10px 22px -18px rgba(14,27,46,.35)}.tile{border-radius:18px}.icb{border-radius:12px}
.tabs .on{position:relative}.tabs .on::before{content:"";position:absolute;top:-9px;width:22px;height:3px;border-radius:3px;background:#2BE8B0}
.sb{position:absolute;z-index:9;top:10px;left:22px;right:20px;display:flex;justify-content:space-between;align-items:center;font-family:Sora;font-weight:600;font-size:11.5px;letter-spacing:-.2px}
.sb i{display:flex;gap:5px;align-items:center}
.sb .bars{display:flex;gap:1.5px;align-items:flex-end}.sb .bars b{width:3px;border-radius:1px;background:currentColor}
.sb .bat{width:21px;height:10.5px;border:1.4px solid currentColor;border-radius:3.5px;padding:1.2px;opacity:.95}.sb .bat b{display:block;height:100%;width:78%;background:currentColor;border-radius:1.5px}
'''
def sb(dark): return f'<div class="sb" style="color:{"#F4F6F8" if dark else "#0E1B2E"}"><span>9:41</span><i><span class="bars"><b style="height:4px"></b><b style="height:6px"></b><b style="height:8px"></b><b style="height:10px"></b></span><span class="bat"><b></b></span></i></div>'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':390,'height':693},device_scale_factor=2)
        for k,v in S.items():
            open(f'r_{k}.html','w').write(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="ph" style="position:absolute">{v}{sb(k in DARK)}</div>')
            await pg.goto(f'file://{os.getcwd()}/r_{k}.html');await pg.wait_for_timeout(350)
            await pg.screenshot(path=f'r_{k}.png',omit_background=True,clip={'x':30,'y':4,'width':330,'height':685})
            Image.open(f'r_{k}.png').resize((520,1079),Image.LANCZOS).save(f'/home/claude/ss/web/src/img/p-{k}.webp',quality=88,method=6)
        await b.close()
    ks=list(S); 
    for n in range(0,len(ks),8):
        part=ks[n:n+8]; sh=Image.new('RGB',(248*len(part),514),'#8a93a0')
        for i,k in enumerate(part):
            im=Image.open(f'r_{k}.png').resize((248,514)); sh.paste(im,(248*i,0),im)
        sh.save(f'r_sheet{n//8}.png')
    print(ks)
asyncio.run(main())
