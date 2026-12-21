import sys,base64
sys.path.insert(0,'/home/claude/ss/web')
import slate_gfx as g
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw,ImageFilter
F='/home/claude/ss/web/src/fonts/'
css=''.join(f"@font-face{{font-family:{fam};font-weight:{w};src:url(file://{F}{fam.lower()}-latin-{w}-normal.woff2)}}" for fam,w in [('Sora',600),('Sora',700),('Inter',500),('Inter',600)])
T=g.T
def screen2(mode):
    s=g.screen(mode);s=s[s.index('/>')+2:]
    foot=T(16,250,'72%',11,'#7F8CA3',600,'start','Inter')+T(172,250,'5G',11,'#7F8CA3',600,'end','Inter')+'<rect x="50" y="242" width="88" height="5" rx="2.5" fill="#16243B"/><rect x="50" y="242" width="62" height="5" rx="2.5" fill="#2BE8B0"/>'
    assert foot in s; s=s.replace(foot,'')
    top=T(16,20,'9:42' if mode!='guard' else 'Mon 21',10.5,'#7F8CA3',600,'start','Inter')+T(172,20,'5G  72%',10.5,'#7F8CA3',600,'end','Inter')
    talk='<rect x="20" y="268" width="148" height="34" rx="17" fill="#0F1C30" stroke="#26395A" stroke-width="1.2"/><circle cx="40" cy="285" r="9" fill="#2BE8B0"/>'+g.glyph('mic',40,285,.5,'#0E1B2E')+T(56,282,'Walkie-talkie',10.5,'#F4F6F8',600,'start','Inter')+T(56,295,'Channel 7 · hold side key',8.6,'#7F8CA3',500,'start','Inter')
    bar='<rect x="64" y="318" width="60" height="4" rx="2" fill="#26395A"/>'
    return top+f'<g transform="translate(0 30)">{s}</g>'+talk+bar
def talk(rx):
    c='#2BE8B0' if not rx else '#F2B84B'
    o=T(16,20,'9:42',10.5,'#7F8CA3',600,'start','Inter')+T(172,20,'No signal  72%',10.5,'#7F8CA3',600,'end','Inter')
    o+=T(94,58,'Walkie-talkie',13,'#9FB0C8',600)+T(94,92,'Channel 7',27)+T(94,112,'Privacy code 12',10.5,'#7F8CA3',500,'middle','Inter')
    o+=f'<circle cx="94" cy="182" r="52" fill="none" stroke="{c}" stroke-opacity=".25" stroke-width="10"/><circle cx="94" cy="182" r="38" fill="{c}"/>'+g.glyph('mic',94,182,1.5,'#0E1B2E')
    hs=[6,14,9,20,12,24,10,18,7,15,22,9,13,6]
    o+=''.join(f'<rect x="{31+i*9.2:.1f}" y="{262-h/2:.1f}" width="4.6" height="{h}" rx="2.3" fill="{c}" opacity="{.9 if rx or i%2 else .6}"/>' for i,h in enumerate(hs))
    o+=T(94,296,'Receiving' if rx else 'Talking',13,'#F4F6F8',600)+T(94,312,'Release the side key to listen' if not rx else 'Hold the side key to answer',9,'#7F8CA3',500,'middle','Inter')
    return o
_s2=screen2
def screen2(m): return talk(m=='talk2') if m in ('talk','talk2') else _s2(m)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',args=['--no-sandbox','--allow-file-access-from-files']);pg=b.new_page(viewport={'width':720,'height':1280})
    for m in ['guard','baby','music','sos','pet','locate','talk','talk2']:
        html=f'<!doctype html><meta charset="utf-8"><style>{css}html,body{{margin:0;background:#05090F}}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 188 334.2" width="720" height="1280"><rect width="188" height="335" fill="#05090F"/>{screen2(m)}</svg>'
        open(f'ui_{m}.html','w').write(html);pg.goto(f'file:///home/claude/ss/render/ui_{m}.html');pg.wait_for_timeout(400);pg.screenshot(path=f'ui_{m}.png')
    b.close()
W,H=1760,280;im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);step=1.5*40;r=.42*40;y=step*.75;row=0
while y<H-step*.5:
    x=step*.8+(step/2 if row%2 else 0)
    while x<W-step*.6:
        d.ellipse([x-r,y-r,x+r,y+r],fill=255);x+=step
    y+=step*.866;row+=1
im.filter(ImageFilter.GaussianBlur(2)).save('dots2.png');print('rows',row)
