# Metallic SafeSteps mark. chrome = polished steel (for dark backgrounds); enamel = navy enamel in a steel rim (for light backgrounds).
S='M50 10 84 21v27c0 21-14 35-34 43-20-8-34-22-34-43V21z'
P='M41 76C41 64 59 64 59 52S41 40 41 30'
INSET='translate(50 50.6) scale(.885) translate(-50 -50.6)'
def _stops(st): return ''.join(f'<stop offset="{o}" stop-color="{c}"'+(f' stop-opacity="{a}"' if a is not None else '')+'/>' for o,c,a in st)
def _lin(i,x1,y1,x2,y2,st): return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{_stops(st)}</linearGradient>'
def _rad(i,cx,cy,r,st): return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">{_stops(st)}</radialGradient>'
def defs(u,variant):
    d=[_lin(f'r{u}',.12,0,.88,1,[(0,'#FFFFFF',None),(.2,'#C6D1DE',None),(.4,'#74869F',None),(.5,'#F6F9FC',None),(.62,'#A7B6C9',None),(.82,'#56687F',None),(1,'#C5D0DD',None)]),
       _lin(f'e{u}',0,0,1,1,[(0,'#FFFFFF',.95),(.45,'#FFFFFF',0),(.6,'#0A1322',0),(1,'#0A1322',.55)]),
       _lin(f'g{u}',0,0,.35,1,[(0,'#FFFFFF',.78),(.55,'#FFFFFF',.12),(1,'#FFFFFF',0)]),
       _lin(f'l{u}',0,0,1,0,[(0,'#FFFFFF',0),(.5,'#FFFFFF',.95),(1,'#FFFFFF',0)]),
       _rad(f'm{u}',.36,.3,.78,[(0,'#F0FFFA',None),(.3,'#7DF6D2',None),(.68,'#2BE8B0',None),(1,'#0A8F6C',None)]),
       _rad(f'w{u}',.5,.5,.5,[(0,'#2BE8B0',.6),(.55,'#2BE8B0',.16),(1,'#2BE8B0',0)]),
       f'<clipPath id="c{u}"><path d="{S}" transform="{INSET}"/></clipPath>']
    if variant=='chrome':
        d+=[_lin(f'f{u}',.15,0,.85,1,[(0,'#FFFFFF',None),(.2,'#D5DEE8',None),(.43,'#8496AF',None),(.5,'#55688A',None),(.535,'#F4F7FA',None),(.7,'#B4C1D2',None),(1,'#5F7190',None)]),
            _lin(f'k{u}',0,0,0,1,[(0,'#22365A',None),(1,'#070E1A',None)])]
    else:
        d+=[_lin(f'f{u}',.1,0,.9,1,[(0,'#34507C',None),(.4,'#172844',None),(1,'#060C17',None)]),
            _lin(f'k{u}',.1,0,.9,1,[(0,'#FFFFFF',None),(.5,'#CBD5E1',None),(1,'#8C9DB5',None)])]
    return '<defs>'+''.join(d)+'</defs>'
def body(u,variant,glint=False):
    ch=variant=='chrome'
    o=[f'<path d="{S}" fill="url(#r{u})"/>']
    if not ch:o.append(f'<path d="{S}" fill="none" stroke="#33445C" stroke-opacity=".55" stroke-width=".7"/>')
    o.append(f'<path d="{S}" transform="{INSET}" fill="url(#f{u})"/>')
    o.append(f'<g clip-path="url(#c{u})"><path d="M10 6h80v22C66 30 38 42 10 66z" fill="url(#g{u})" opacity="{.55 if ch else .42}"/>'+(f'<rect class="glint" x="-34" y="0" width="30" height="100" fill="url(#l{u})" transform="skewX(-20)"/>' if glint else '')+'</g>')
    o.append(f'<path d="{S}" transform="{INSET}" fill="none" stroke="url(#e{u})" stroke-width="1.1"/>')
    if ch:
        o.append(f'<path d="{P}" fill="none" stroke="#FFFFFF" stroke-opacity=".7" stroke-width="8" stroke-linecap="round" transform="translate(.7 1)"/>')
        o.append(f'<path d="{P}" fill="none" stroke="url(#k{u})" stroke-width="8" stroke-linecap="round"/>')
        o.append(f'<path d="{P}" fill="none" stroke="#5B79A8" stroke-opacity=".5" stroke-width="1.8" stroke-linecap="round" transform="translate(-1.5 -.6)"/>')
    else:
        o.append(f'<path d="{P}" fill="none" stroke="#000" stroke-opacity=".5" stroke-width="8" stroke-linecap="round" transform="translate(.8 1.1)"/>')
        o.append(f'<path d="{P}" fill="none" stroke="url(#k{u})" stroke-width="8" stroke-linecap="round"/>')
        o.append(f'<path d="{P}" fill="none" stroke="#FFFFFF" stroke-opacity=".8" stroke-width="1.6" stroke-linecap="round" transform="translate(-1.6 -.7)"/>')
    o.append(f'<circle cx="41" cy="27" r="13" fill="url(#w{u})"/><circle cx="41" cy="27" r="8.3" fill="url(#r{u})"/><circle cx="41" cy="27" r="8.3" fill="none" stroke="#0A1322" stroke-opacity=".35" stroke-width=".6"/><circle cx="41" cy="27" r="6.5" fill="url(#m{u})"/><ellipse cx="38.7" cy="24.5" rx="2.3" ry="1.4" fill="#fff" opacity=".9" transform="rotate(-30 38.7 24.5)"/>')
    return ''.join(o)
def mark(variant='chrome',u='a',glint=False): return defs(u,variant)+body(u,variant,glint)
def svg(variant='chrome',u='a',w=None,h=None,vb='12 6 76 90',attrs='aria-hidden="true"',glint=False,xmlns=False):
    size=(f' width="{w}"' if w else '')+(f' height="{h}"' if h else '')
    return f'<svg {attrs} viewBox="{vb}"{size}'+(' xmlns="http://www.w3.org/2000/svg"' if xmlns else '')+'>'+mark(variant,u,glint)+'</svg>'

import re as _re
_FLAT=_re.compile(r'<path d="M50 10 84 21v27c0 21-14 35-34 43-20-8-34-22-34-43V21z" fill="(#[0-9A-Fa-f]{3,6})"/><path d="M41 76C41 64 59 64 59 52S41 40 41 30" fill="none" stroke="[^"]+" stroke-width="8" stroke-linecap="round"/><circle cx="41" cy="27" r="7" fill="#[0-9A-Fa-f]{6}"/>')
def metalize(doc,prefix='z',glint_after=None):
    n=[0]
    def rep(m):
        n[0]+=1;dark=m.group(1).upper() in('#0E1B2E','#0A1322','#070E1A')
        gl=bool(glint_after) and glint_after in doc[max(0,m.start()-260):m.start()]
        return mark('enamel' if dark else 'chrome',f'{prefix}{n[0]}',gl)
    return _FLAT.sub(rep,doc)
