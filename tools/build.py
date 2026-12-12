#!/usr/bin/env python3
"""Build the SafeSteps site.  usage: build.py BASE_URL OUT_DIR [public] [pretty]
public = let search engines index it.  pretty = link to /page/ instead of /page/index.html (use on real hosting)."""
import sys,os,re,json,shutil,html,glob
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=HERE+'/src'
BASE=sys.argv[1].rstrip('/')+'/'; OUT=sys.argv[2]; PUBLIC='public' in sys.argv[3:]; PRETTY='pretty' in sys.argv[3:]
ORDER=['home','features','how-it-works','app','who-its-for','cities','agencies','agency-faq','campus','safe-places','safe-place-guide','about','support','volunteer','safety','demo','safety-plan','safety-check','guides','guide-walking-at-night','guide-rideshare','guide-transit','guide-meeting-someone-new','guide-running','guide-parking','guide-campus','guide-travel','guide-helping-a-friend','family-agreement','resources','travel','room-monitor','connected-camera','faq','press','contact','waitlist','search','es','es-ayuda','es-privacidad','es-caminar-de-noche','es-lista-de-espera','privacy','terms','community-guidelines','government-requests','security','accessibility']
NAV=[('features','Features'),('travel','Travel'),('how-it-works','How it works'),('who-its-for','Who it is for'),('agencies','For agencies'),('faq','FAQ')]
SHIELD='<svg aria-hidden="true" viewBox="12 6 76 90" width="{w}" height="{h}"><path d="M50 10 84 21v27c0 21-14 35-34 43-20-8-34-22-34-43V21z" fill="#F4F6F8"/><path d="M41 76C41 64 59 64 59 52S41 40 41 30" fill="none" stroke="#0E1B2E" stroke-width="8" stroke-linecap="round"/><circle cx="41" cy="27" r="7" fill="#2BE8B0"/></svg>'
ROUTE='<svg class="route" aria-hidden="true" viewBox="0 0 640 320" preserveAspectRatio="xMaxYMid slice"><g stroke="#2A3E5C" stroke-width="1.5" fill="none"><path d="M0 60h640M0 140h640M0 220h640M0 300h640M80 0v320M200 0v320M320 0v320M440 0v320M560 0v320"/></g><path d="M80 300V220h120v-80h240V60h120" fill="none" stroke="#2BE8B0" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="2 14"/><circle cx="80" cy="300" r="9" fill="none" stroke="#F4F6F8" stroke-width="4"/><circle cx="560" cy="60" r="11" fill="#2BE8B0"/></svg>'
ICONS={'signal':'<path d="M4 20v-3M9 20v-7M14 20V9M19 20V4"/>','video':'<rect x="3" y="6" width="13" height="12" rx="2.5"/><path d="M16 10l5-3v10l-5-3z"/>','plane':'<path d="M3 13l18-8-6 16-3-7z"/><path d="M12 14l9-9"/>','globe':'<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>','door':'<path d="M6 21V4h10v17M4 21h16"/><circle cx="13" cy="13" r="1"/>','phone':'<path d="M6 3h3l2 5-2 1a12 12 0 0 0 6 6l1-2 5 2v3a2 2 0 0 1-2 2A17 17 0 0 1 4 5a2 2 0 0 1 2-2z"/>','car':'<path d="M5 16l1.5-5h11L19 16M4 16h16v3H4z"/><circle cx="8" cy="19" r="1.5"/><circle cx="16" cy="19" r="1.5"/>','batt':'<rect x="3" y="8" width="16" height="8" rx="2"/><path d="M21 11v2M6 11v2"/>','lock':'<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>','mic':'<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>','clock':'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>','wave':'<path d="M3 12h3l2-6 4 12 3-9 2 3h4"/>','card':'<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M7 10h5M7 14h10"/>','pin':'<path d="M12 21s7-6.2 7-11a7 7 0 1 0-14 0c0 4.8 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>','sos':'<circle cx="12" cy="12" r="9"/><path d="M12 7v6M12 16.5v.5"/>','route':'<circle cx="6" cy="18" r="2"/><circle cx="18" cy="6" r="2"/><path d="M8 18h7a3 3 0 0 0 0-6H9a3 3 0 0 1 0-6h7"/>','shield':'<path d="M12 3l8 3v6c0 5-3.4 8-8 9-4.6-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>','people':'<circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12 0M16 5a3 3 0 0 1 0 6M18 14a6 6 0 0 1 3 6"/>','bell':'<path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 21h4"/>'}
GFX={'cam':'''<svg class="camgfx" role="img" aria-label="Illustration of a small round camera with its own mobile data connection" viewBox="0 0 520 440"><defs><radialGradient id="cg1" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="#2A3F63"/><stop offset="1" stop-color="#0E1B2E"/></radialGradient><radialGradient id="cg2" cx=".4" cy=".35" r=".7"><stop offset="0" stop-color="#3B6BD6"/><stop offset=".5" stop-color="#16243B"/><stop offset="1" stop-color="#05090F"/></radialGradient><radialGradient id="cg3" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#2BE8B0" stop-opacity=".35"/><stop offset="1" stop-color="#2BE8B0" stop-opacity="0"/></radialGradient></defs><circle cx="260" cy="230" r="210" fill="url(#cg3)"/><g fill="none" stroke="#2BE8B0" stroke-width="3" stroke-linecap="round"><path class="arc fast" d="M330 96a110 110 0 0 1 78 78"/><path class="arc fast a2" d="M346 56a156 156 0 0 1 106 106" opacity=".6"/><path class="arc fast a3" d="M362 18a200 200 0 0 1 132 132" opacity=".35"/></g><ellipse cx="260" cy="392" rx="120" ry="16" fill="#000" opacity=".35"/><path d="M196 330h128l18 52a10 10 0 0 1-10 13H188a10 10 0 0 1-10-13z" fill="#16243B" stroke="#31435F" stroke-width="2"/><circle cx="260" cy="226" r="132" fill="url(#cg1)" stroke="#3A4D6C" stroke-width="3"/><circle cx="260" cy="226" r="84" fill="#05090F" stroke="#465B7E" stroke-width="3"/><circle cx="260" cy="226" r="56" fill="url(#cg2)"/><circle cx="240" cy="206" r="12" fill="#fff" opacity=".35"/><circle cx="260" cy="118" r="7" fill="#2BE8B0"/><circle class="gdot" cx="260" cy="118" r="15" fill="#2BE8B0" opacity=".3"/><g fill="#2BE8B0"><rect x="330" y="300" width="7" height="12" rx="2"/><rect x="342" y="292" width="7" height="20" rx="2"/><rect x="354" y="284" width="7" height="28" rx="2"/></g></svg>''','globe':'''<svg class="globe" aria-hidden="true" viewBox="0 0 520 520"><defs><radialGradient id="gg" cx=".38" cy=".32" r=".8"><stop offset="0" stop-color="#1D3F7A"/><stop offset=".55" stop-color="#0E2242"/><stop offset="1" stop-color="#070E1A"/></radialGradient><radialGradient id="gh" cx=".5" cy=".5" r=".5"><stop offset=".72" stop-color="#2F6BFF" stop-opacity="0"/><stop offset=".86" stop-color="#2F6BFF" stop-opacity=".35"/><stop offset="1" stop-color="#2F6BFF" stop-opacity="0"/></radialGradient></defs><circle cx="260" cy="260" r="258" fill="url(#gh)"/><circle cx="260" cy="260" r="200" fill="url(#gg)" stroke="#3B6BD6" stroke-opacity=".6" stroke-width="1.5"/><g fill="none" stroke="#6C95EE" stroke-opacity=".28" stroke-width="1.2"><ellipse cx="260" cy="260" rx="200" ry="200"/><ellipse cx="260" cy="260" rx="150" ry="200"/><ellipse cx="260" cy="260" rx="92" ry="200"/><ellipse cx="260" cy="260" rx="32" ry="200"/><ellipse cx="260" cy="260" rx="200" ry="150"/><ellipse cx="260" cy="260" rx="200" ry="92"/><ellipse cx="260" cy="260" rx="200" ry="32"/></g><g fill="none" stroke="#2BE8B0" stroke-width="2.5" stroke-linecap="round"><path class="arc" d="M150 300C190 150 330 130 392 226"/><path class="arc a2" d="M150 300C230 360 330 380 372 332"/><path class="arc a3" d="M392 226C330 200 250 190 214 170"/></g><g><circle class="gdot" cx="150" cy="300" r="20" fill="#2BE8B0" opacity=".2"/><circle cx="150" cy="300" r="6" fill="#2BE8B0"/><circle class="gdot d2" cx="392" cy="226" r="20" fill="#7BE0A6" opacity=".25"/><circle cx="392" cy="226" r="6" fill="#7BE0A6"/><circle class="gdot d3" cx="372" cy="332" r="16" fill="#2BE8B0" opacity=".2"/><circle cx="372" cy="332" r="5" fill="#2BE8B0"/><circle cx="214" cy="170" r="5" fill="#fff"/></g><g fill="none" stroke="#6C95EE" stroke-opacity=".35" stroke-width="1" stroke-dasharray="2 8"><circle cx="260" cy="260" r="232"/></g></svg>''','beam':'''<svg class="beamsvg" aria-hidden="true" viewBox="0 0 400 200" preserveAspectRatio="none"><defs><linearGradient id="bm" x1="0" x2="1"><stop offset="0" stop-color="#2BE8B0"/><stop offset="1" stop-color="#2F6BFF"/></linearGradient></defs><path d="M0 100C100 20 300 180 400 100" fill="none" stroke="url(#bm)" stroke-width="3" stroke-linecap="round" stroke-dasharray="3 12" class="arc fast"/><path d="M0 100C100 180 300 20 400 100" fill="none" stroke="url(#bm)" stroke-width="2" stroke-opacity=".45" stroke-dasharray="3 12" class="arc fast a2"/></svg>'''}
def icons(doc):
    doc=re.sub(r'\{g:([a-z]+)\}',lambda m:GFX[m.group(1)],doc)
    return re.sub(r'\{i:([a-z]+)\}',lambda m:'<svg class="i" aria-hidden="true" viewBox="0 0 24 24">'+ICONS[m.group(1)]+'</svg>',doc)
def load(slug):
    t=open(f'{SRC}/pages/{slug}.html').read(); head,body=t.split('\n---\n',1)
    meta=dict(l.split(': ',1) for l in head.strip().split('\n'))
    return meta,icons(body)
PAGES={s:load(s) for s in ORDER}
def url(slug,depth,anchor=''):
    pre='../'*depth
    if slug=='home': p=pre if (PRETTY and pre) else (pre+('' if PRETTY else 'index.html')) or './'
    else: p=pre+slug+'/'+('' if PRETTY else 'index.html')
    return p+anchor
def resolve(doc,depth):
    def lk(m):
        slug,anchor=m.group(1),m.group(2) or ''
        assert slug in PAGES,('bad link',slug)
        return 'href="%s"'%url(slug,depth,anchor)
    doc=re.sub(r'href="@([a-z0-9-]+)(#[a-z0-9-]+)?"',lk,doc)
    doc=re.sub(r'data-href="@([a-z0-9-]+)(#[a-z0-9-]+)?"',lambda m:'data-'+lk(m),doc)
    return doc.replace('@a/','../'*depth)
def slugify(t): return re.sub(r'[^a-z0-9]+','-',html.unescape(re.sub('<[^>]+>','',t)).lower()).strip('-')
def legal(body):
    toc=[]
    def h(m):
        i='s-'+slugify(m.group(1)); toc.append((i,re.sub('<[^>]+>','',m.group(1)))); return '<h2 id="%s">%s</h2>'%(i,m.group(1))
    body=re.sub(r'<h2>(.*?)</h2>',h,body)
    nav='<nav class="toc" aria-label="On this page"><b>On this page</b><ol>'+''.join('<li><a href="#%s">%s</a></li>'%x for x in toc)+'</ol></nav>'
    return '<section><div class="wrap legal">'+nav+'<div class="prose">'+body+'</div></div></section>'
def cname(meta): return meta.get('crumb') or (meta['h1'] if meta.get('kicker') in ('Legal','Safety guide') else meta['kicker'])
def page(slug):
    meta,body=PAGES[slug]; depth=0 if slug=='home' else 1
    canon=BASE+('' if slug=='home' else slug+'/')
    t=html.escape(meta['title'],quote=True); d=html.escape(meta['desc'],quote=True)
    assert len(meta['desc'])<=165,(slug,len(meta['desc']))
    lang=meta.get('lang','en'); es=lang=='es'
    nav=''.join('<a href="@%s"%s>%s%s</a>'%(s,' aria-current="page"' if s==slug else '',n,'<span class="nw">New</span>' if s=='travel' else '') for s,n in NAV)
    ld=[{"@context":"https://schema.org","@type":"NGO","name":"SafeSteps","url":BASE,"email":"info@safesteps.app","address":{"@type":"PostalAddress","streetAddress":"4750 S 44th Pl","addressLocality":"Phoenix","addressRegion":"AZ","postalCode":"85040","addressCountry":"US"},"description":"A 501(c)(3) nonprofit building a free personal safety app."}] if slug=='home' else [{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"SafeSteps","item":BASE},{"@type":"ListItem","position":2,"name":cname(meta),"item":canon}]}]
    if slug in ('faq','agency-faq'):
        qa=re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>',body,re.S)
        ld.append({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":re.sub('<[^>]+>','',q),"acceptedAnswer":{"@type":"Answer","text":re.sub('<[^>]+>','',a)}} for q,a in qa]})
    if meta.get('layout')=='legal':
        if slug.startswith('guide-') or slug=='family-agreement': body+='<h2>More guides</h2><ul>'+''.join('<li><a href="@%s">%s</a></li>'%(g,PAGES[g][0]['h1']) for g in ORDER if g.startswith('guide-') and g!=slug)+'<li><a href="@resources">Help lines</a></li></ul>'
        body=legal(body)
    if slug=='home': top=''
    else:
        par=meta.get('parent')
        crumb='<p class="crumbs"><a href="@%s">%s</a> / '%(('es','Inicio') if es else ('home','Home'))+('<a href="@%s">%s</a> / '%(par,cname(PAGES[par][0])) if (par and not es) else '')+cname(meta)+'</p>'
        cta=meta.get('cta'); ctah=''
        if cta:
            s,label=cta.split('|'); ctah='<div class="cta"><a class="btn" href="@%s">%s</a></div>'%(s,label)
        top='<div class="phead">'+ROUTE+'<div class="wrap">'+crumb+'<p class="eyebrow">'+meta['kicker']+'</p><h1>'+meta['h1']+'</h1><p class="sub">'+meta['lede']+'</p>'+ctah+'</div></div>'
    if es: navh='<a href="@es"%s>Inicio</a><a href="@es-ayuda"%s>Líneas de ayuda</a><a href="@es-privacidad">Privacidad</a><a href="@es-caminar-de-noche">Guía</a><a href="@home" lang="en">English</a><a class="btn sm" href="@es-lista-de-espera">Lista de espera</a>'%(' aria-current="page"' if slug=='es' else '',' aria-current="page"' if slug=='es-ayuda' else '')
    else: navh=nav+'<a href="@es" lang="es">Español</a><a class="btn sm" href="@waitlist">Join the waitlist</a>'
    skip='Saltar al contenido' if es else 'Skip to content'
    emlabel='Números de emergencia' if es else 'Emergency numbers'
    em=('<b>En una emergencia, llama al 911.</b> En EE. UU. puedes llamar o enviar un mensaje de texto al 988. <a href="@es-ayuda">Más líneas de ayuda</a>' if es else '<b>In an emergency, call 911.</b> In the U.S. you can call or text 988 for the Suicide and Crisis Lifeline. <a href="@resources">More help lines</a>')
    if slug=='search':
        idx=[]
        for s2 in ORDER:
            if s2=='search': continue
            m2,b2=PAGES[s2]
            txt=re.sub(r'\s+',' ',html.unescape(re.sub(r'<script.*?</script>|<[^>]+>',' ',b2,flags=re.S))).strip()
            idx.append({'t':m2['h1'] if s2!='home' else 'Home','d':m2['desc'],'u':url(s2,1),'x':txt[:6000]})
        body=body.replace('@INDEX@',json.dumps(idx).replace('</','<\\/'))
    footer=(f'''<footer class="site"><div class="wrap">
<div class="fcols">
<div><a class="logo" href="@es">{SHIELD.format(w=27,h=32)}SafeSteps</a><p>Seguridad personal, gratis para todos.</p><p style="margin-top:14px">info@safesteps.app<br>4750 S 44th Pl, Phoenix, AZ 85040</p></div>
<div><h2 class="fh">En español</h2><ul><li><a href="@es">Inicio</a></li><li><a href="@es-ayuda">Líneas de ayuda</a></li><li><a href="@es-privacidad">Promesa de privacidad</a></li><li><a href="@es-caminar-de-noche">Guía: caminar de noche</a></li><li><a href="@es-lista-de-espera">Lista de espera</a></li></ul></div>
<div><h2 class="fh">In English</h2><ul lang="en"><li><a href="@home">Full site</a></li><li><a href="@features">Features</a></li><li><a href="@guides">Safety guides</a></li><li><a href="@privacy">Privacy policy</a></li><li><a href="@terms">Terms of use</a></li></ul></div>
</div>
<div class="fine"><p>© 2026 SafeSteps, Inc. Organización sin fines de lucro 501(c)(3).</p><p>Los nombres de productos y empresas que aparecen en este sitio pertenecen a sus propietarios y se usan solo con fines de identificación. No implican afiliación ni respaldo. SafeSteps es una organización independiente sin fines de lucro.</p></div>
</div></footer>''' if es else f'''<footer class="site"><div class="wrap">
<div class="fcols">
<div><a class="logo" href="@home">{SHIELD.format(w=27,h=32)}SafeSteps</a><p>Personal safety, free for everyone.</p><p style="margin-top:14px">info@safesteps.app<br>4750 S 44th Pl, Phoenix, AZ 85040</p></div>
<div><h2 class="fh">The app</h2><ul><li><a href="@features">Features</a></li><li><a href="@travel">Travel mode</a></li><li><a href="@room-monitor">Room Monitor</a></li><li><a href="@connected-camera">Connected Camera</a></li><li><a href="@how-it-works">How it works</a></li><li><a href="@demo">Try the demo</a></li><li><a href="@app">Screens</a></li><li><a href="@who-its-for">Who it is for</a></li><li><a href="@cities">Launch cities</a></li><li><a href="@faq">FAQ</a></li><li><a href="@search">Search</a></li></ul></div>
<div><h2 class="fh">Organization</h2><ul><li><a href="@about">About</a></li><li><a href="@agencies">For agencies</a></li><li><a href="@agency-faq">Agency FAQ</a></li><li><a href="@campus">Campus programs</a></li><li><a href="@safe-places">Safe-place partners</a></li><li><a href="@support">Support SafeSteps</a></li><li><a href="@volunteer">Volunteer</a></li><li><a href="@press">Press and brand</a></li><li><a href="@contact">Contact</a></li></ul></div>
<div><h2 class="fh">Safety</h2><ul><li><a href="@safety">Our privacy promise</a></li><li><a href="@guides">Safety guides</a></li><li><a href="@safety-plan">Safety plan builder</a></li><li><a href="@safety-check">Safety check quiz</a></li><li><a href="@resources">Help lines</a></li><li><a href="@es" lang="es">Español</a></li><li><a href="@community-guidelines">Community guidelines</a></li></ul></div>
<div><h2 class="fh">Legal</h2><ul><li><a href="@privacy">Privacy policy</a></li><li><a href="@terms">Terms of use</a></li><li><a href="@government-requests">Government requests</a></li><li><a href="@security">Security</a></li><li><a href="@accessibility">Accessibility</a></li></ul></div>
</div>
<div class="fine"><p>© 2026 SafeSteps, Inc. A 501(c)(3) nonprofit organization.</p><p>Product and company names shown on this site belong to their owners and are used for identification only. No affiliation or endorsement is implied. SafeSteps is an independent nonprofit.</p></div>
</div></footer>''')
    doc=f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{canon}">
{'' if PUBLIC else '<meta name="robots" content="noindex, nofollow">'}
<meta property="og:type" content="website">
<meta property="og:site_name" content="SafeSteps">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{BASE}img/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0E1B2E">
<link rel="icon" href="@a/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="@a/img/icon-180.png">
<link rel="manifest" href="@a/manifest.webmanifest">
<link rel="preload" href="@a/fonts/sora-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="@a/site.css">
<script type="application/ld+json">{json.dumps(ld)}</script>
</head>
<body>
<a class="skip" href="#main">{skip}</a>
<header class="site"><div class="wrap nav">
<a class="logo" href="@home" aria-label="SafeSteps home">{SHIELD.format(w=30,h=36)}SafeSteps</a>
<button class="menu" id="menu" aria-label="Menu" aria-expanded="false" aria-controls="links"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
<nav class="links" id="links" aria-label="Main">{navh}</nav>
</div></header>
<main id="main" tabindex="-1">
{top}
{body}
</main>
<aside class="em911" aria-label="{emlabel}"><div class="wrap">{em}</div></aside>
{footer}
<script src="@a/site.js" defer></script>
</body>
</html>
'''
    doc=re.sub(r'<button(?![^>]*\btype=)','<button type="button"',doc)
    doc=re.sub(r'<input(?![^>]*\btype=)','<input type="text"',doc)
    doc=doc.replace('<div class="tablewrap"','<div class="tablewrap" tabindex="0" role="region" aria-label="%s"'%('Tabla' if es else 'Table, scroll sideways if needed'))
    def tw(m):
        cols=len(re.findall(r'<th scope="col"',m.group(0).split('</thead>')[0]))
        if cols<=2: return m.group(0).replace('<table','<table class="two"',1)
        return '<p class="swipe">%s</p>'%('Desliza para ver toda la tabla' if es else 'Swipe sideways to see the whole table')+m.group(0)
    doc=re.sub(r'<div class="tablewrap".*?</table></div>',tw,doc,flags=re.S)
    doc=re.sub(r'<img class="screen" src="([^"]+)"([^>]*?) alt="([^"]*)"([^>]*)>',lambda m:'<a class="zoom" href="%s" target="_blank" rel="noopener" aria-label="%s: %s"><img class="screen" src="%s"%s alt="%s"%s></a>'%(m.group(1),'Abrir imagen más grande' if es else 'Open larger image',m.group(3),m.group(1),m.group(2),m.group(3),m.group(4)),doc)
    doc=doc.replace('<th scope="col">&nbsp;</th>','<th scope="col"><span class="vh">Item</span></th>')
    return resolve(doc,depth)
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)
for s in ORDER:
    if s=='home': open(OUT+'/index.html','w').write(page(s))
    else:
        os.makedirs(OUT+'/'+s); open(OUT+'/'+s+'/index.html','w').write(page(s))
for d in ('img','fonts'): shutil.copytree(SRC+'/'+d,OUT+'/'+d)
for f in ('site.css','site.js','favicon.svg','manifest.webmanifest'): shutil.copy(SRC+'/'+f,OUT+'/'+f)
n404=open(SRC+'/404.html').read().replace('@BASE@',BASE); open(OUT+'/404.html','w').write(n404)
open(OUT+'/.nojekyll','w').write('')
os.makedirs(OUT+'/.well-known'); open(OUT+'/.well-known/security.txt','w').write('Contact: mailto:info@safesteps.app\nPolicy: %ssecurity/\nPreferred-Languages: en, es\n'%BASE)
open(OUT+'/robots.txt','w').write(('User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n'%BASE) if PUBLIC else 'User-agent: *\nDisallow: /\n')
open(OUT+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>%s</loc></url>\n'%(BASE+('' if s=='home' else s+'/')) for s in ORDER)+'</urlset>\n')
print(len(ORDER),'pages ->',OUT)
