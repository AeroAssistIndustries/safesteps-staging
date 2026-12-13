(function(){
var m=document.getElementById('menu'),l=document.getElementById('links');
if(m){var shut=function(){l.classList.remove('open');m.setAttribute('aria-expanded','false')};
m.addEventListener('click',function(e){e.stopPropagation();var o=l.classList.toggle('open');m.setAttribute('aria-expanded',o)});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&l.classList.contains('open')){shut();m.focus()}});
document.addEventListener('click',function(e){if(l.classList.contains('open')&&!l.contains(e.target))shut()});}
var sk=document.querySelector('a.skip'),mn=document.getElementById('main');
if(sk&&mn){sk.addEventListener('click',function(){setTimeout(function(){mn.focus()},0)})}
var tabs=[].slice.call(document.querySelectorAll('.tab')),img=document.getElementById('stageimg');
tabs.forEach(function(t,i){
t.addEventListener('click',function(){tabs.forEach(function(x){x.setAttribute('aria-selected',x===t)});img.src=t.dataset.img;img.alt=t.dataset.alt});
t.addEventListener('keydown',function(e){var d=e.key==='ArrowDown'||e.key==='ArrowRight'?1:e.key==='ArrowUp'||e.key==='ArrowLeft'?-1:0;if(d){e.preventDefault();var n=tabs[(i+d+tabs.length)%tabs.length];n.focus();n.click()}});
});
[].forEach.call(document.querySelectorAll('form[data-mail]'),function(f){
var note=f.parentNode.querySelector('.note');
f.addEventListener('submit',function(e){e.preventDefault();
var lines=[],bad=[];
[].forEach.call(f.elements,function(el){if(!el.name)return;var v=(el.value||'').trim(),inv=false;
if(el.required&&!v)inv=true;
if(el.type==='email'&&!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(v))inv=true;
if(inv){bad.push(el);el.setAttribute('aria-invalid','true')}else{el.removeAttribute('aria-invalid')}
if(v)lines.push(el.dataset.label+': '+v)});
if(bad.length){note.textContent=f.dataset.err||'Please fill in the required fields with a valid email.';bad[0].focus();return}
note.textContent=f.dataset.ok||'Opening your email app to send this to info@safesteps.app.';
window.location.href='mailto:info@safesteps.app?subject='+encodeURIComponent(f.dataset.mail)+'&body='+encodeURIComponent(lines.join('\n'))})});
var q=document.getElementById('faqsearch');
if(q){var fn=document.getElementById('faqnone');q.addEventListener('input',function(){var v=q.value.trim().toLowerCase(),n=0;
[].forEach.call(document.querySelectorAll('.faq details'),function(d){var hide=!!v&&d.textContent.toLowerCase().indexOf(v)<0;d.hidden=hide;if(!hide)n++});
[].forEach.call(document.querySelectorAll('.faq h2'),function(h){var e=h.nextElementSibling,any=false;while(e&&e.tagName==='DETAILS'){if(!e.hidden)any=true;e=e.nextElementSibling}h.hidden=!any});
if(fn)fn.hidden=n>0})}
var pf=document.getElementById('plan');
if(pf){var pb=document.getElementById('po-body'),pt=document.getElementById('po-title'),pn=document.getElementById('plannote');
var esc=function(s){return s.replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
var val=function(k){var e=pf.querySelector('[data-k="'+k+'"]');return e?e.value.trim():''};
var rows=function(){var r=[],c=[val('c1'),val('c2'),val('c3')].filter(Boolean);
if(c.length)r.push(['If something is wrong, contact',c]);
if(val('code'))r.push(['Our code word',[val('code')+' (means: I need help and cannot say so)']]);
var s=[val('s1'),val('s2')].filter(Boolean);if(s.length)r.push(['My safe stops',s]);
if(val('route'))r.push(['My usual route home',[val('route')]]);
var n=[];if(val('ne'))n.push('Police non-emergency: '+val('ne'));if(val('cs'))n.push('Campus or workplace security: '+val('cs'));n.push('Emergency: 911');r.push(['Numbers',n]);
r.push(['If I miss a check-in',['Wait '+val('wait')+'.',val('then')+'.']]);
if(val('note'))r.push(['Also',[val('note')]]);return r};
var draw=function(){pt.textContent=(val('name')?val('name')+"'s":'My')+' safety plan';
pb.innerHTML=rows().map(function(x){return '<h3>'+esc(x[0])+'</h3><ul>'+x[1].map(function(i){return '<li>'+esc(i)+'</li>'}).join('')+'</ul>'}).join('')};
pf.addEventListener('input',draw);pf.addEventListener('submit',function(e){e.preventDefault()});draw();
document.getElementById('plancopy').addEventListener('click',function(){var t=pt.textContent+'\n\n'+rows().map(function(x){return x[0]+'\n'+x[1].map(function(i){return '- '+i}).join('\n')}).join('\n\n');
if(navigator.clipboard){navigator.clipboard.writeText(t).then(function(){pn.textContent='Copied. Paste it into a message to your contacts.'},function(){pn.textContent='Copy was blocked. Select the plan text and copy it by hand.'})}else{pn.textContent='Select the plan text and copy it by hand.'}});
document.getElementById('planprint').addEventListener('click',function(){try{window.print()}catch(e){pn.textContent='Printing is not available here. Use Copy as text.'}});}
var sq=document.getElementById('sq');
if(sq&&window.SS_INDEX){var sr=document.getElementById('sres'),sc=document.getElementById('scount');
var e2=function(s){return s.replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
var run=function(){var q=sq.value.trim().toLowerCase();if(q.length<2){sr.innerHTML='';sc.textContent='';return}
var w=q.split(/\s+/),res=[];window.SS_INDEX.forEach(function(p){var t=p.t.toLowerCase(),d=p.d.toLowerCase(),x=p.x.toLowerCase(),sco=0,all=true;
w.forEach(function(k){var h=0;if(t.indexOf(k)>=0)h+=10;if(d.indexOf(k)>=0)h+=4;if(x.indexOf(k)>=0)h+=1;if(!h)all=false;sco+=h});if(all)res.push([sco,p])});
res.sort(function(a,b){return b[0]-a[0]});sc.textContent=res.length?res.length+(res.length===1?' page':' pages')+' found':'No pages found. Try a different word.';
sr.innerHTML=res.slice(0,12).map(function(r){return '<a class="card" href="'+r[1].u+'"><h3>'+e2(r[1].t)+'</h3><p>'+e2(r[1].d)+'</p></a>'}).join('')};
sq.addEventListener('input',run);var m0=/[?&]q=([^&]+)/.exec(location.search);if(m0){sq.value=decodeURIComponent(m0[1].replace(/\+/g,' '));run()}}
var els=document.querySelectorAll('.card,.stat,.prom>div,.steps li,.tl li');
if('IntersectionObserver' in window&&!matchMedia('(prefers-reduced-motion:reduce)').matches){
var io=new IntersectionObserver(function(en){en.forEach(function(x){if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target)}})},{threshold:.1});
[].forEach.call(els,function(el){el.classList.add('rv');io.observe(el)});}
})();

(function(){var tabs=[].slice.call(document.querySelectorAll('.stab'));if(!tabs.length)return;
var img=document.getElementById('showimg'),h=document.getElementById('showh'),p=document.getElementById('showp'),a=document.getElementById('showa'),scn=document.getElementById('showscene'),cur=0,timer=null,
still=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function go(i,user){cur=i;var t=tabs[i];tabs.forEach(function(x){x.setAttribute('aria-selected',x===t);x.tabIndex=x===t?0:-1});
img.classList.add('out');var n=new Image();n.onload=n.onerror=function(){img.src=t.dataset.img;img.alt=t.dataset.alt;img.classList.remove('out')};n.src=t.dataset.img;
if(scn&&t.dataset.scene){scn.classList.add('out');var m=new Image();m.onload=m.onerror=function(){scn.srcset=t.dataset.sceneS+' 900w, '+t.dataset.scene+' 1600w';scn.src=t.dataset.scene;scn.alt=t.dataset.sceneAlt;scn.classList.remove('out')};m.src=window.innerWidth<700?t.dataset.sceneS:t.dataset.scene}
h.textContent=t.dataset.h;p.textContent=t.dataset.p;a.textContent=t.dataset.link;a.href=t.dataset.href;
if(user){stop()}}
function stop(){if(timer){clearInterval(timer);timer=null}}
tabs.forEach(function(t,i){t.tabIndex=i?-1:0;t.addEventListener('click',function(){go(i,true)});
t.addEventListener('keydown',function(e){var d=e.key==='ArrowRight'||e.key==='ArrowDown'?1:e.key==='ArrowLeft'||e.key==='ArrowUp'?-1:0;if(d){e.preventDefault();var n=(i+d+tabs.length)%tabs.length;go(n,true);tabs[n].focus()}})});
var sec=tabs[0].closest('section');
if(!still&&'IntersectionObserver' in window){new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting&&!timer&&!sec.dataset.touched){timer=setInterval(function(){go((cur+1)%tabs.length)},4200)}else if(!e.isIntersecting){stop()}})},{threshold:.35}).observe(sec);
['pointerdown','focusin'].forEach(function(ev){sec.addEventListener(ev,function(){sec.dataset.touched=1;stop()})})}
})();
(function(){var b=document.createElement('div');b.className='prog';b.setAttribute('aria-hidden','true');document.body.appendChild(b);
function u(){var d=document.documentElement,m=d.scrollHeight-d.clientHeight;b.style.transform='scaleX('+(m>0?Math.min(1,d.scrollTop/m):0)+')'}
window.addEventListener('scroll',u,{passive:true});u()})();

(function(){var sw=[].slice.call(document.querySelectorAll('.swb')),s=document.getElementById('heroSlab');if(!sw.length||!s)return;
sw.forEach(function(b){var pre=new Image();b.addEventListener('pointerenter',function(){pre.src=s.src.replace(/slate-[a-z]+\.webp/,'slate-'+b.dataset.c+'.webp')});
b.addEventListener('click',function(){sw.forEach(function(x){x.setAttribute('aria-pressed',x===b)});var u=s.src.replace(/slate-[a-z]+\.webp/,'slate-'+b.dataset.c+'.webp');s.classList.add('out');var n=new Image();n.onload=n.onerror=function(){s.src=u;s.alt='The SafeSteps Slate in '+b.dataset.n;s.classList.remove('out')};n.src=u})})})();
(function(){var el=document.getElementById('spin');if(!el)return;var N=36,C=6,f=0,x0=0,f0=0,down=false,auto=null,loaded=false,names=['Front','Right side','Back','Left side'],
still=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function show(i){f=((i%N)+N)%N;el.style.backgroundPosition=(f%C)*20+'% '+Math.floor(f/C)*20+'%';el.setAttribute('aria-valuenow',f*10);el.setAttribute('aria-valuetext',names[Math.round(f/9)%4])}
function stop(){if(auto){clearInterval(auto);auto=null}}
function load(){if(loaded)return;loaded=true;var im=new Image();im.onload=function(){el.style.backgroundImage='url('+el.dataset.sprite+')';el.classList.add('on');show(0);if(!still)auto=setInterval(function(){show(f+1)},110)};im.src=el.dataset.sprite}
if('IntersectionObserver' in window){new IntersectionObserver(function(es,o){es.forEach(function(e){if(e.isIntersecting){load();o.disconnect()}})},{rootMargin:'300px'}).observe(el)}else{load()}
el.addEventListener('pointerdown',function(e){stop();down=true;x0=e.clientX;f0=f;try{el.setPointerCapture(e.pointerId)}catch(_){}});
el.addEventListener('pointermove',function(e){if(down)show(f0+Math.round((e.clientX-x0)/7))});
['pointerup','pointercancel'].forEach(function(n){el.addEventListener(n,function(){down=false})});
el.addEventListener('keydown',function(e){var d=e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0;if(d){e.preventDefault();stop();show(f+d)}});
})();

(function(){var ls=document.querySelectorAll('a.lb');if(!ls.length||!window.HTMLDialogElement)return;
var d=document.createElement('dialog');d.className='lbd';d.setAttribute('aria-label','Enlarged image');
d.innerHTML='<form method="dialog"><button class="lbx" aria-label="Close">\u00d7</button></form>';document.body.appendChild(d);var im=document.createElement('img');
d.addEventListener('click',function(e){if(e.target===d||e.target===im)d.close()});
[].forEach.call(ls,function(a){a.addEventListener('click',function(e){if(e.metaKey||e.ctrlKey||e.shiftKey)return;e.preventDefault();var i=a.querySelector('img');im.src=a.href;im.alt=i?i.alt:'';if(!im.parentNode)d.appendChild(im);d.showModal()})})})();
(function(){var b=document.getElementById('buybar');if(!b||!('IntersectionObserver' in window))return;var top=document.querySelector('main section'),end=document.querySelector('section.join'),foot=document.querySelector('footer.site'),past=false,low=false,seen={};
function set(){b.hidden=!(past&&!low)}
new IntersectionObserver(function(es){es.forEach(function(e){past=!e.isIntersecting&&e.boundingClientRect.top<0;set()})}).observe(top);
var io=new IntersectionObserver(function(es){es.forEach(function(e){seen[e.target===end?'e':'f']=e.isIntersecting});low=!!(seen.e||seen.f);set()});if(end)io.observe(end);if(foot)io.observe(foot);
var s=document.getElementById('bbjump');s.addEventListener('change',function(){var t=s.value&&document.querySelector(s.value);if(t){var still=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;t.scrollIntoView({behavior:still?'auto':'smooth',block:'start'});history.replaceState(null,'',s.value)}s.value=''})})();

(function(){var cs=document.querySelectorAll('canvas[data-rock]');if(!cs.length)return;
var still=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
[].forEach.call(cs,function(c){var n=+c.getAttribute('data-n')||1,swap=c.hasAttribute('data-swap'),img=new Image(),ctx=c.getContext('2d'),S=c.width,on=false,vis=false,ok=false,raf=0,t0=0;
function draw(t){var a=Math.floor(t),f=t-a,b=Math.min(n-1,a+1);ctx.clearRect(0,0,S,S);ctx.globalCompositeOperation='source-over';ctx.globalAlpha=1-f;ctx.drawImage(img,a*S,0,S,S,0,0,S,S);if(f>0){ctx.globalCompositeOperation='lighter';ctx.globalAlpha=f;ctx.drawImage(img,b*S,0,S,S,0,0,S,S)}}
function tick(ts){if(!on)return;if(!t0)t0=ts;draw((1-Math.cos((ts-t0)/5600*2*Math.PI))/2*(n-1));raf=requestAnimationFrame(tick)}
function start(){if(on||!ok||still)return;on=true;raf=requestAnimationFrame(tick)}
function stop(){on=false;cancelAnimationFrame(raf)}
function load(){if(img.src)return;img.onload=function(){ok=true;draw((n-1)*.3);if(swap){var p=c.previousElementSibling;if(p)p.style.display='none';c.hidden=false}if(vis)start()};img.src=c.getAttribute('data-rock')}
if('IntersectionObserver' in window){new IntersectionObserver(function(es){vis=es[es.length-1].isIntersecting;if(vis){load();start()}else stop()},{rootMargin:'160px'}).observe(swap?c.parentNode:c)}else{vis=true;load()}
document.addEventListener('visibilitychange',function(){if(document.hidden)stop();else if(vis)start()})})})();
(function(){var sel=document.getElementById('ecty');if(sel){var nb=document.getElementById('enum'),nt=document.getElementById('enote');var up=function(){var o=sel.options[sel.selectedIndex];nb.textContent=o.value;nt.textContent=o.getAttribute('data-note')};sel.addEventListener('change',up);up()}
var box=document.getElementById('hcd');if(!box)return;var D;try{D=JSON.parse(document.getElementById('hcdata').textContent)}catch(e){return}
var say=document.getElementById('hcsay'),en=document.getElementById('hcen'),play=document.getElementById('hcplay'),L=0,P=0,can='speechSynthesis' in window&&'SpeechSynthesisUtterance' in window;
function press(g,i){[].forEach.call(box.querySelectorAll('[data-'+g+']'),function(b){b.setAttribute('aria-pressed',b.getAttribute('data-'+g)==i?'true':'false')})}
function show(){var l=D.langs[L];say.textContent=l.p[P];say.setAttribute('lang',l.code);en.textContent=D.en[P];press('l',L);press('p',P);if(can)speechSynthesis.cancel()}
box.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;if(b.hasAttribute('data-l')){L=+b.getAttribute('data-l');show()}else if(b.hasAttribute('data-p')){P=+b.getAttribute('data-p');show()}else if(b===play&&can){speechSynthesis.cancel();var u=new SpeechSynthesisUtterance(D.langs[L].p[P]);u.lang=D.langs[L].voice;u.rate=.9;speechSynthesis.speak(u)}});
if(can)play.hidden=false;show()})();
