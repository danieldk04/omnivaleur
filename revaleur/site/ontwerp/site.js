/* Revaleur winkel, 04-12-2026. Teksten komen per taal uit window.RV_T (bouw.py). Werkt zonder bibliotheken. */
(function(){
var D=document,NL=D.documentElement.lang==='nl',P=NL?'/nl':'',T=window.RV_T||{},API=window.REVALEUR_API,KEY='revaleur_cart_v1';
var $=function(s,c){return(c||D).querySelector(s)},$$=function(s,c){return[].slice.call((c||D).querySelectorAll(s))};
var esc=function(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
var fmt=function(x){var s=Number(x).toFixed(2);return '€'+(NL?s.replace('.',','):s)};
var STIL=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
var ic=function(n){return '<svg class="ic" aria-hidden="true"><use href="#i-'+n+'"/></svg>'};

/* foto's: verkleinde versie via Cloudflare; lukt dat niet, dan het origineel */
function terug(img){var o=img.getAttribute('data-orig');if(o&&img.src!==o){img.removeAttribute('srcset');img.src=o}}
D.addEventListener('error',function(e){if(e.target.tagName==='IMG')terug(e.target)},true);
$$('img[data-orig]').forEach(function(i){if(i.complete&&!i.naturalWidth)terug(i)});

/* ---------- winkelmand */
function get(){try{return JSON.parse(localStorage.getItem(KEY)||'[]')}catch(e){return[]}}
function set(c){try{localStorage.setItem(KEY,JSON.stringify(c))}catch(e){}badge();tekenLade()}
function badge(bump){var n=get().length;$$('.cartlink b').forEach(function(b){b.textContent=n;b.style.display=n?'block':'none'});
 if(bump)$$('.cartlink').forEach(function(a){a.classList.remove('bump');void a.offsetWidth;a.classList.add('bump')})}
window.rvCart={get:get,set:set,add:function(p){var c=get();if(!c.some(function(x){return x.id===p.id}))c.push(p);set(c);badge(true)},rm:function(id){set(get().filter(function(x){return x.id!==id}))}};
function verzend(sub,land){if(land==='NL'||land==='BE')return 0;if(sub>=100)return 0;return land==='EU'?3.95:4.95}
function voortgang(sub){var rest=Math.max(0,100-sub),pct=Math.min(100,sub);
 return '<div class="voortgang">'+(rest>0?T.nog.replace('{x}',fmt(rest)):T.gratisEU)+'<div class="balk"><i style="width:'+pct+'%"></i></div></div>'}

/* ---------- lades */
var achter=$('.lade-achter');
function open(l){if(!l)return;l.classList.add('aan');achter.classList.add('aan');D.body.style.overflow='hidden';var f=$('button,a',l);if(f)f.focus({preventScroll:true})}
function dicht(){$$('.lade.aan').forEach(function(l){l.classList.remove('aan')});if(achter)achter.classList.remove('aan');D.body.style.overflow=''}
if(achter)achter.onclick=dicht;
$$('[data-dicht]').forEach(function(b){b.onclick=dicht});
D.addEventListener('keydown',function(e){if(e.key==='Escape'){dicht();sluitZoek();sluitLicht()}});
var mk=$('#menuknop');if(mk)mk.onclick=function(){open($('#menulade'))};
var lade=$('#mandlade');
function tekenLade(){if(!lade)return;var c=get(),b=$('.lade-inhoud',lade),v=$('.lade-voet',lade);
 if(!c.length){b.innerHTML='<div class="leegmand">'+ic('tas')+'<p>'+T.leeg+'</p><a class="knop rand" href="'+P+'/collections/all">'+T.verder+'</a></div>';v.style.display='none';return}
 var sub=c.reduce(function(a,x){return a+x.p},0);v.style.display='';
 var lv=$('[data-land]',lade);b.innerHTML=((!lv||lv.value==='EU'||lv.value==='INT')?voortgang(sub):'')+c.map(function(x){return '<div class="mandregel"><img src="'+esc(x.img)+'" alt=""><div><a href="'+P+'/products/'+esc(x.h)+'">'+esc(x.t)+'</a><button class="weg" data-rm="'+esc(x.id)+'">'+T.weg+'</button></div><b>'+fmt(x.p)+'</b></div>'}).join('');
 $('.som b',v).textContent=fmt(sub);
 $$('[data-rm]',b).forEach(function(k){k.onclick=function(){rvCart.rm(k.dataset.rm);tekenWinkelmand()}})}
$$('.cartlink').forEach(function(a){a.addEventListener('click',function(e){if(lade&&!$('#winkelmand')){e.preventDefault();tekenLade();open(lade)}})});
badge();tekenLade();

/* ---------- toevoegen */
var toastEl;function toast(t){if(!toastEl){toastEl=D.createElement('div');toastEl.className='toast';toastEl.setAttribute('role','status');D.body.appendChild(toastEl)}
 toastEl.innerHTML=ic('vink')+esc(t);toastEl.classList.add('aan');clearTimeout(toastEl._t);toastEl._t=setTimeout(function(){toastEl.classList.remove('aan')},2600)}
$$('[data-add]').forEach(function(b){
 var p=JSON.parse(b.getAttribute('data-add')),lbl=b.querySelector('.lbl')||b,orig=lbl.textContent;
 function sync(){var al=get().some(function(x){return x.id===p.id});lbl.textContent=al?b.dataset.in:orig;b.classList.toggle('goud',al)}
 sync();
 b.addEventListener('click',function(){if(get().some(function(x){return x.id===p.id})){tekenLade();open(lade);return}
  rvCart.add(p);$$('[data-add]').forEach(function(x){x.dispatchEvent(new Event('rv-sync'))});toast(T.toegevoegd);setTimeout(function(){open(lade)},250)});
 b.addEventListener('rv-sync',sync);
});

/* ---------- kop: schaduw bij scrollen */
var kop=$('header.top');
function scr(){if(kop)kop.classList.toggle('scrolled',scrollY>8)}addEventListener('scroll',scr,{passive:true});scr();

/* ---------- zoeken met directe resultaten */
var zk=$('#zoek'),zi=$('#zoekveld'),snel=$('#zoeksnel'),idx=null;
function laadIdx(){return idx?Promise.resolve(idx):fetch('/search-index.json').then(function(r){return r.json()}).then(function(d){idx=d;return d})}
function zoekIn(d,q){var w=q.toLowerCase().split(/\s+/).filter(Boolean);return d.filter(function(p){var s=(p.t+' '+p.m+' '+p.y+' '+(p.s||'')).toLowerCase();return w.every(function(x){return s.indexOf(x)>-1})})}
function kaartHtml(p){return '<a class="kaart" href="'+P+'/products/'+p.h+'"><div class="foto"><img loading="lazy" src="'+esc(p.i)+'" data-orig="'+esc(p.o||p.i)+'" alt="">'+(p.s?'<div class="labels"><span class="label">'+esc(p.s)+'</span></div>':'')+'</div><div class="tekst"><div class="merk">'+esc(p.m)+'</div><div class="tit">'+esc(NL&&p.n?p.n:p.t)+'</div><div class="prijs">'+esc(NL?p.p.replace('.',','):p.p)+'</div></div></a>'}
function sluitZoek(){if(zk&&zk.classList.contains('aan')){zk.classList.remove('aan');D.body.style.overflow=''}}
$$('[data-zoek]').forEach(function(k){k.addEventListener('click',function(e){e.preventDefault();dicht();zk.classList.add('aan');D.body.style.overflow='hidden';laadIdx();setTimeout(function(){zi.focus()},60)})});
if(zk){zk.addEventListener('click',function(e){if(e.target===zk)sluitZoek()});$('.sluit',zk).onclick=sluitZoek;
 var tm;zi.addEventListener('input',function(){clearTimeout(tm);tm=setTimeout(function(){var q=zi.value.trim();if(q.length<2){snel.innerHTML='';return}
  laadIdx().then(function(d){var h=zoekIn(d,q);snel.innerHTML=h.length?h.slice(0,6).map(kaartHtml).join('')+(h.length>6?'<a class="pijllink" href="'+P+'/search?q='+encodeURIComponent(q)+'">'+T.alle.replace('{n}',h.length)+ic('pijl')+'</a>':''):'<p class="leeg">'+T.niets+'</p>'})},140)});
 zi.closest('form').addEventListener('submit',function(e){e.preventDefault();location.href=P+'/search?q='+encodeURIComponent(zi.value)})}
var sr=$('#zoekresultaat');
if(sr){var q=(new URLSearchParams(location.search).get('q')||'').trim();$('#zoekterm').textContent=q;
 laadIdx().then(function(d){var h=q?zoekIn(d,q):[];$('#zoektelling').textContent=h.length;sr.innerHTML=h.length?h.map(kaartHtml).join(''):'<p class="geen">'+T.niets+'</p>'})}

/* ---------- collectie: filters (maat, soort, merk, prijs, staat), meerdere tegelijk, aantallen, in de URL */
var raster=$('#raster'),fz=$('#filters');
if(raster&&fz){
 var kaarten=$$('.kaart',raster),GROEPEN=['gender','maat','soort','merk','band','staat'],ATTR={gender:'gender',maat:'maat',soort:'soort',merk:'merk',band:'band',staat:'staat'};
 var heeft=function(x,g,v){return String(x.dataset[ATTR[g]]||'').split('|').indexOf(v)>-1};
 var vinkjes=$$('input[type=checkbox]',fz),alleenOp=$('input[name=beschikbaar]',fz),sorteer=$('#sorteer');
 function keuze(){var k={};GROEPEN.forEach(function(g){k[g]=$$('input[name='+g+']:checked',fz).map(function(i){return i.value})});return k}
 function past(kaart,k,behalve){if(alleenOp&&alleenOp.checked&&kaart.dataset.op!=='1')return false;
  return GROEPEN.every(function(g){return g===behalve||!k[g].length||k[g].some(function(v){return heeft(kaart,g,v)})})}
 function toepas(urlOok){var k=keuze(),s=sorteer.value;
  var z=kaarten.filter(function(x){return past(x,k)});
  z.sort(function(a,b){var v=b.dataset.op-a.dataset.op;if(v)return v;return s==='laag'?a.dataset.prijs-b.dataset.prijs:s==='hoog'?b.dataset.prijs-a.dataset.prijs:a.dataset.nr-b.dataset.nr});
  kaarten.forEach(function(x){x.style.display='none'});z.forEach(function(x){x.style.display='';raster.appendChild(x)});
  $('#telling').textContent=z.length;var g=$('.geen',raster.parentNode);if(g)g.style.display=z.length?'none':'';
  /* aantallen per optie, nul = uitgegrijsd */
  vinkjes.forEach(function(i){if(i.name==='beschikbaar')return;var n=kaarten.filter(function(x){return past(x,k,i.name)&&heeft(x,i.name,i.value)}).length;
   var lbl=i.closest('label');lbl.classList.toggle('nul',!n&&!i.checked);var t=$('small',lbl);if(t)t.textContent=n});
  /* actieve filters als chips */
  var act=[],n=0;GROEPEN.forEach(function(g){k[g].forEach(function(v){n++;var l=$('input[name='+g+'][value="'+v.replace(/"/g,'\\"')+'"]',fz).closest('label').querySelector('span').textContent;
   act.push('<button type="button" class="chip aan" data-weg="'+g+'|'+esc(v)+'">'+esc(l)+' ✕</button>')})});
  $('#actief').innerHTML=act.join('')+(n?'<button type="button" class="tekstlink" data-wis style="background:none;border:0;cursor:pointer">'+T.wis+'</button>':'');
  $('#filteraantal').textContent=n?'('+n+')':'';
  var toon=$('[data-toon]',fz);if(toon)toon.textContent=toon.dataset.toon.replace('{n}',z.length);
  $$('[data-weg]').forEach(function(c){c.onclick=function(){var d=c.dataset.weg.split('|'),i=$('input[name='+d[0]+'][value="'+d[1].replace(/"/g,'\\"')+'"]',fz);if(i){i.checked=false;toepas(true)}}});
  $$('#actief [data-wis]').forEach(function(w){w.onclick=wis});
  if(urlOok){var q=new URLSearchParams();GROEPEN.forEach(function(g){if(k[g].length)q.set(g,k[g].join(','))});if(s!=='nieuw')q.set('sort',s);if(alleenOp&&!alleenOp.checked)q.set('ook','verkocht');
   history.replaceState(null,'',location.pathname+(q.toString()?'?'+q:''))}}
 function wis(){vinkjes.forEach(function(i){i.checked=i.name==='beschikbaar'});sorteer.value='nieuw';toepas(true)}
 /* uit de URL */
 var q0=new URLSearchParams(location.search);GROEPEN.forEach(function(g){(q0.get(g)||'').split(',').filter(Boolean).forEach(function(v){var i=$('input[name='+g+'][value="'+v.replace(/"/g,'\\"')+'"]',fz);if(i)i.checked=true})});
 if(q0.get('sort'))sorteer.value=q0.get('sort');if(q0.get('ook')==='verkocht'&&alleenOp)alleenOp.checked=false;
 vinkjes.forEach(function(i){i.onchange=function(){toepas(true)}});sorteer.onchange=function(){toepas(true)};
 $$('[data-wis]').forEach(function(w){w.onclick=wis});
 var fa=$('.filters-achter');
 function fopen(){fz.classList.add('aan');if(fa)fa.classList.add('aan');D.body.style.overflow='hidden'}
 function fdicht(){fz.classList.remove('aan');if(fa)fa.classList.remove('aan');D.body.style.overflow=''}
 $$('[data-filters-open]').forEach(function(b){b.onclick=fopen});$$('[data-filters-dicht]').forEach(function(b){b.addEventListener('click',fdicht)});if(fa)fa.onclick=fdicht;
 D.addEventListener('keydown',function(e){if(e.key==='Escape')fdicht()});
 toepas(false);
}

/* ---------- galerij en lichtbak */
var spoor=$('.spoor');
if(spoor){var figs=$$('figure',spoor),thumbs=$$('.thumbs button'),tel=$('.galerij .teller'),nu=0;
 function ga(i){i=(i+figs.length)%figs.length;spoor.scrollTo({left:figs[i].offsetLeft,behavior:STIL?'auto':'smooth'})}
 spoor.addEventListener('scroll',function(){var i=Math.round(spoor.scrollLeft/spoor.clientWidth);if(i!==nu){nu=i;thumbs.forEach(function(t,j){t.classList.toggle('aan',j===i)});if(tel)tel.textContent=(i+1)+' / '+figs.length}},{passive:true});
 thumbs.forEach(function(t,i){t.onclick=function(){ga(i)}});
 var l=$('.galerij .pijl-l'),r=$('.galerij .pijl-r');if(l)l.onclick=function(){ga(nu-1)};if(r)r.onclick=function(){ga(nu+1)};
 /* zoom bij hover (alleen met muis) */
 figs.forEach(function(f){var im=$('img',f);
  f.addEventListener('mousemove',function(e){if(STIL||matchMedia('(hover:none)').matches)return;var b=f.getBoundingClientRect();im.style.transformOrigin=((e.clientX-b.left)/b.width*100)+'% '+((e.clientY-b.top)/b.height*100)+'%';im.style.transform='scale(1.6)'});
  f.addEventListener('mouseleave',function(){im.style.transform=''});
  f.addEventListener('click',function(){openLicht(figs.indexOf(f))})});
 var lb=$('.lichtbak'),li=0,groot=figs.map(function(f){return $('img',f).dataset.groot});
 function toonLicht(){var im=$('img',lb);im.src=groot[li];$('.n',lb).textContent=(li+1)+' / '+groot.length}
 window.openLicht=function(i){if(!lb)return;li=i;toonLicht();lb.classList.add('aan');D.body.style.overflow='hidden';$('.x',lb).focus()};
 if(lb){$('.x',lb).onclick=sluitLicht;$('.l',lb).onclick=function(){li=(li-1+groot.length)%groot.length;toonLicht()};$('.r',lb).onclick=function(){li=(li+1)%groot.length;toonLicht()};
  lb.addEventListener('click',function(e){if(e.target===lb)sluitLicht()});
  D.addEventListener('keydown',function(e){if(!lb.classList.contains('aan'))return;if(e.key==='ArrowLeft')$('.l',lb).click();if(e.key==='ArrowRight')$('.r',lb).click()});
  var sx=0;lb.addEventListener('touchstart',function(e){sx=e.touches[0].clientX},{passive:true});lb.addEventListener('touchend',function(e){var dx=e.changedTouches[0].clientX-sx;if(Math.abs(dx)>50)(dx>0?$('.l',lb):$('.r',lb)).click()})}
}
function sluitLicht(){var lb=$('.lichtbak');if(lb&&lb.classList.contains('aan')){lb.classList.remove('aan');D.body.style.overflow=''}}

/* plakbalk op mobiel zodra de knop uit beeld is */
var hk=$('.info [data-add]'),pb=$('.plakbalk');
if(hk&&pb){var pz=function(){pb.classList.toggle('aan',hk.getBoundingClientRect().bottom<0)};addEventListener('scroll',pz,{passive:true});pz()}

/* onlangs bekeken */
var RK='revaleur_bekeken',pp=$('[data-bekeken]');
try{var bk=JSON.parse(localStorage.getItem(RK)||'[]');
 if(pp){var me=JSON.parse(pp.dataset.bekeken);bk=[me].concat(bk.filter(function(x){return x.h!==me.h})).slice(0,12);localStorage.setItem(RK,JSON.stringify(bk));bk=bk.slice(1)}
 var ob=$('#onlangs');if(ob&&bk.length>=2){ob.hidden=false;$('.raster',ob).innerHTML=bk.slice(0,4).map(kaartHtml).join('')}}catch(e){}

/* sliders */
$$('[data-slider]').forEach(function(w){var s=$('.slider',w);$$('[data-stap]',w).forEach(function(k){k.onclick=function(){s.scrollBy({left:k.dataset.stap*s.clientWidth*.8,behavior:'smooth'})}})});

/* binnenkomen bij scrollen, en tellers */
if('IntersectionObserver'in window&&!STIL){
 var io=new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting)return;var el=e.target;io.unobserve(el);el.classList.add('in');
  if(el.dataset.tel){var doel=+el.dataset.tel,t0=performance.now(),fx=el.dataset.fx||'';(function stap(t){var k=Math.min(1,(t-t0)/1400),v=Math.round(doel*(1-Math.pow(1-k,3)));el.textContent=(NL?v.toLocaleString('nl-NL'):v.toLocaleString('en-GB'))+fx;if(k<1)requestAnimationFrame(stap)})(t0)}})},{rootMargin:'0px 0px -8% 0px'});
 $$('.rv,[data-tel]').forEach(function(el,i){var p=el.parentNode;if(el.classList.contains('rv')&&p){var n=[].indexOf.call(p.children,el)%4;el.style.transitionDelay=(n*70)+'ms'}io.observe(el)});
}else{$$('.rv').forEach(function(e){e.classList.add('in')})}

/* ---------- afrekenen (lade en winkelmand-pagina) */
var LK='revaleur_land';
function standaardLand(){try{var l=localStorage.getItem(LK);if(l)return l}catch(e){}var n=(navigator.language||'').toLowerCase();
 if(NL||n.indexOf('nl')===0)return n.indexOf('be')>-1?'BE':'NL';if(/^(fr-be|de-be)/.test(n))return 'BE';return /^(de|fr|es|it|pt|pl|da|sv|fi|cs|sk|hu|ro|bg|hr|sl|el|et|lv|lt)/.test(n)?'EU':'NL'}
function bewaarLand(l){try{localStorage.setItem(LK,l)}catch(e){}}
function afrekenen(land,k,m){var lbl=$('.lbl',k)||k,o=lbl.textContent;m.style.display='none';k.disabled=true;lbl.textContent=T.bezig;
 fetch(API+'/checkout',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ids:get().map(function(x){return x.id}),prijzen:get().reduce(function(a,x){a[x.id]=x.p;return a},{}),land:land,taal:NL?'nl':'en'})})
 .then(function(r){return r.json().then(function(j){return{ok:r.ok,j:j}})})
 .then(function(r){if(r.ok&&r.j.url){location.href=r.j.url;return}
   var d=(r.j&&r.j.detail&&typeof r.j.detail==='object')?r.j.detail:(r.j||{});
   if(d.verkocht&&d.verkocht.length){set(get().filter(function(x){return d.verkocht.indexOf(x.id)<0}));tekenWinkelmand();m.textContent=T.verkocht}
   else if(d.prijs_gewijzigd){m.textContent=T.prijs}else{m.textContent=T.storing}
   m.style.display='block';k.disabled=false;lbl.textContent=o})
 .catch(function(){m.textContent=T.storing;m.style.display='block';k.disabled=false;lbl.textContent=o})}
if(lade){var ll=$('[data-land]',lade);ll.value=standaardLand();
 function ladeVerzend(){var sub=get().reduce(function(a,x){return a+x.p},0),sh=verzend(sub,ll.value);$('[data-verzend]',lade).textContent=sh?fmt(sh):T.gratis}
 ll.onchange=function(){bewaarLand(ll.value);tekenLade()};ladeVerzend();
 var _tl=tekenLade;tekenLade=function(){_tl();if(ll)ladeVerzend()};
 $('[data-afrekenen]',lade).onclick=function(){afrekenen(ll.value,this,$('[data-fout]',lade))}}

/* ---------- productpagina: alle foto's, meeschuivende kolom, levering, direct afrekenen */
var af=$('[data-allefotos]');if(af)af.onclick=function(){var sp=$('.spoor');sp.classList.toggle('ingeklapt',false);var m=$('figure.meer',sp);if(m)m.scrollIntoView({behavior:STIL?'auto':'smooth',block:'center'})};
var inf=$('.pp .info');
if(inf){var plak2=function(){if(innerWidth<901){inf.style.top='';return}inf.style.top=Math.min(84,innerHeight-inf.offsetHeight-24)+'px'};
 addEventListener('resize',plak2);$$('details',inf).forEach(function(d){d.addEventListener('toggle',plak2)});plak2()}
var lev=$('[data-levering]');
if(lev){var ls=$('select',lev),pp0=+lev.dataset.prijs;ls.value=standaardLand();
 var werkdag=function(d,n){d=new Date(d);while(n>0){d.setDate(d.getDate()+1);var w=d.getDay();if(w>0&&w<6)n--}return d};
 var dag=function(d){return d.toLocaleDateString(NL?'nl-NL':'en-GB',{weekday:'short',day:'numeric',month:'short'})};
 var levTeken=function(){var l=ls.value,r={NL:[1,2],BE:[1,2],EU:[2,5],INT:[5,10]}[l]||[1,2],uit=werkdag(new Date(),1),a=werkdag(uit,r[0]),b=werkdag(uit,r[1]);
  $('[data-levdatum]',lev).textContent=T.lev.replace('{d}',dag(a)+' – '+dag(b));var sh=verzend(pp0,l);$('[data-levkost]',lev).textContent=sh?fmt(sh):T.gratis};
 ls.onchange=function(){bewaarLand(ls.value);var lx=lade&&$('[data-land]',lade);if(lx){lx.value=ls.value;tekenLade()}levTeken()};levTeken()}
$$('[data-direct]').forEach(function(b){b.onclick=function(){var p=JSON.parse(b.getAttribute('data-direct'));
 if(!get().some(function(x){return x.id===p.id})){rvCart.add(p);$$('[data-add]').forEach(function(x){x.dispatchEvent(new Event('rv-sync'))})}
 var ls2=$('[data-ppland]');afrekenen(ls2?ls2.value:standaardLand(),b,$('[data-ppfout]'))}});

/* ---------- winkelmand-pagina */
var wm=$('#winkelmand');
function tekenWinkelmand(){if(!wm)return;var c=get(),land=$('#land'),b=$('#mandbody');
 if(!c.length){$('.vol',wm).style.display='none';$('.leegmand',wm).style.display='';return}
 $('.vol',wm).style.display='';$('.leegmand',wm).style.display='none';
 b.innerHTML=c.map(function(x){return '<div class="mandregel"><img src="'+esc(x.img)+'" alt=""><div><a href="'+P+'/products/'+esc(x.h)+'">'+esc(x.t)+'</a><button class="weg" data-rm="'+esc(x.id)+'">'+T.weg+'</button></div><b>'+fmt(x.p)+'</b></div>'}).join('');
 var sub=c.reduce(function(a,x){return a+x.p},0),sh=verzend(sub,land.value);
 $('#sub').textContent=fmt(sub);$('#sh').textContent=sh?fmt(sh):T.gratis;$('#tot').textContent=fmt(sub+sh);
 $('#mandvoortgang').innerHTML=(land.value==='EU'||land.value==='INT')?voortgang(sub):'';
 $$('[data-rm]',b).forEach(function(k){k.onclick=function(){rvCart.rm(k.dataset.rm);tekenWinkelmand()}})}
if(wm){var land=$('#land');land.value=standaardLand();land.onchange=function(){bewaarLand(land.value);tekenWinkelmand()};tekenWinkelmand();
 $('#afrekenen').onclick=function(){afrekenen(land.value,this,$('#fout'))}}

/* ---------- toestemming (Google Consent Mode; Klaviyo en Metricool pas na "Accepteren") */
var TK='revaleur_toestemming';
function laadExtra(){var c=window.REVALEUR_CFG||{};
 if(c.klaviyo&&!window._rvKl){window._rvKl=1;var k=D.createElement('script');k.async=1;k.src='https://static.klaviyo.com/onsite/js/'+c.klaviyo+'/klaviyo.js?company_id='+c.klaviyo;D.head.appendChild(k)}
 if(c.metricool&&!window._rvMc){window._rvMc=1;new Image().src='https://tracker.metricool.com/c3po.jpg?hash='+c.metricool+'&url='+encodeURIComponent(location.href)+'&ref='+encodeURIComponent(D.referrer)}}
function toestaan(ja){try{localStorage.setItem(TK,ja?'ja':'nee')}catch(e){}
 var v=ja?'granted':'denied';gtag('consent','update',{ad_storage:v,ad_user_data:v,ad_personalization:v,analytics_storage:v});if(ja)laadExtra();
 var b=$('#toestemming');if(b)b.remove()}
var keuze=null;try{keuze=localStorage.getItem(TK)}catch(e){}
if(keuze==='ja')toestaan(true);else if(keuze!=='nee'){var tb=$('#toestemming-sjabloon');if(tb){setTimeout(function(){D.body.insertAdjacentHTML('beforeend',tb.innerHTML);
 $('#tk-ja').onclick=function(){toestaan(true)};$('#tk-nee').onclick=function(){toestaan(false)}},900)}}
var bt=$('#bedankt');
if(bt){var mand=get();if(mand.length&&window.gtag){var w=mand.reduce(function(a,x){return a+x.p},0);
  gtag('event','purchase',{transaction_id:new URLSearchParams(location.search).get('sessie')||String(Date.now()),value:w,currency:'EUR',
   items:mand.map(function(x){return{item_id:x.id,item_name:x.t,price:x.p,quantity:1}})});
  gtag('event','conversion',{send_to:(window.REVALEUR_CFG||{}).ads,value:w,currency:'EUR'})}
 try{localStorage.removeItem(KEY)}catch(e){}badge()}

/* ---------- formulieren: contact, bestelstatus, retour */
function post(pad,body){return fetch(API+pad,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}).then(function(r){return r.json().catch(function(){return{}}).then(function(j){return{ok:r.ok,s:r.status,j:j}})})}
function veld(f,n){var e=f.querySelector('[name='+n+']');return e?e.value.trim():''}
var cf=$('#contactform');
if(cf)cf.onsubmit=function(e){e.preventDefault();var m=$('#contactmelding'),k=cf.querySelector('button');k.disabled=true;
 post('/contact',{naam:veld(cf,'naam'),email:veld(cf,'email'),bericht:veld(cf,'bericht'),website:veld(cf,'website'),taal:NL?'nl':'en'})
 .then(function(r){m.textContent=r.ok?cf.dataset.ok:cf.dataset.fout;m.className='melding'+(r.ok?' goed':'');m.style.display='block';if(r.ok)cf.reset();k.disabled=false})
 .catch(function(){m.textContent=cf.dataset.fout;m.style.display='block';k.disabled=false})};
var sf=$('#statusform');
if(sf){var uit=$('#statusuit'),S=JSON.parse(sf.dataset.t);
 var dag=function(s){return s?new Date(s).toLocaleDateString(NL?'nl-NL':'en-GB'):''};
 sf.onsubmit=function(e){e.preventDefault();var nr=veld(sf,'nummer'),em=veld(sf,'email');uit.innerHTML='<p>'+S.bezig+'</p>';
  post('/bestelling-status',{nummer:nr,email:em}).then(function(r){if(!r.ok){uit.innerHTML='<p class="melding">'+S.nietgevonden+'</p>';return}
   var b=r.j,st={betaald:S.betaald,verzonden:S.verzonden,afgeleverd:S.bezorgd,terugbetaald:S.terug,deels_terugbetaald:S.deels}[b.status]||b.status;
   var h='<div class="kaartje"><p><b>#'+b.nummer+'</b> · '+esc(st)+'</p><p>'+S.betaald+': '+dag(b.betaald_op)+(b.verzonden_op?'<br>'+S.verzonden+': '+dag(b.verzonden_op):'')+(b.afgeleverd_op?'<br>'+S.bezorgd+': '+dag(b.afgeleverd_op):'')+'</p>'
    +(b.tracking_url?'<p><a class="knop" href="'+esc(b.tracking_url)+'" target="_blank" rel="noopener">'+S.volg+'</a></p>':'')
    +(b.terugbetaald>0?'<p>'+S.terug+': '+fmt(b.terugbetaald)+'</p>':'')+'<ul>'+b.artikelen.map(function(a){return '<li>'+esc(a.titel)+' ('+fmt(a.prijs)+')</li>'}).join('')+'</ul></div>';
   if(sf.dataset.retour){if(!b.retour_open){h+='<p class="melding">'+S.termijn+'</p>'}else{
    var kan=b.artikelen.filter(function(a){return a.retour_mogelijk});
    h+='<form id="retourform" class="formulier"><p><b>'+S.welke+'</b></p>'+kan.map(function(a){return '<label style="display:flex;gap:10px;align-items:center"><input type="checkbox" value="'+esc(a.product_id)+'"> '+esc(a.titel)+'</label>'}).join('')
     +'<textarea class="veld" name="reden" rows="3" placeholder="'+S.reden+'"></textarea><button class="knop">'+S.aanmelden+'</button><p class="melding" id="retourmelding" style="display:none"></p><p><small>'+S.tot+' '+dag(b.retour_tot)+'</small></p></form>'}}
   uit.innerHTML=h;var rf=$('#retourform');
   if(rf)rf.onsubmit=function(e){e.preventDefault();var ids=$$('input:checked',rf).map(function(x){return x.value}),rm=$('#retourmelding');
    if(!ids.length){rm.textContent=S.kies;rm.style.display='block';return}
    post('/retour',{nummer:nr,email:em,product_ids:ids,reden:veld(rf,'reden')}).then(function(r){
     if(r.ok){rf.innerHTML='<p class="melding goed">'+S.gelukt+'</p>'}else{rm.textContent=r.s===409?S.termijn:S.fout;rm.style.display='block'}})}
  }).catch(function(){uit.innerHTML='<p class="melding">'+S.fout+'</p>'})}}
})();
