/* ARCHILABLE — 패널, 메뉴, 갤러리, 사진 크게 보기 */
(function(){
'use strict';
var root=document.documentElement,$=function(s,p){return (p||document).querySelector(s)},$$=function(s,p){return [].slice.call((p||document).querySelectorAll(s))};
var HASH={'alh-ab':'about-philosophy','alh-fp':'founder-profile'},from=null,fromTop=0,lastFocus=null,homeY=0;
function hashOf(id){return HASH[id]||id.replace('alh-st-','stay-')}
function idOf(h){h=(h||'').replace('#','');for(var k in HASH)if(HASH[k]===h)return k;return h.indexOf('stay-')===0?'alh-st-'+h.slice(5):null}
function setHash(h){try{history.replaceState(null,'',h?'#'+h:location.pathname+location.search)}catch(e){}syncLang(h)}
function syncLang(h){$$('.alh-lang a').forEach(function(a){a.setAttribute('href',a.dataset.base+(h?'#'+h:''))})}
function shut(){$$('.alh-fp.on').forEach(function(e){e.classList.remove('on');e.setAttribute('aria-hidden','true')})}
function closeAll(){if(!$('.alh-fp.on'))return;shut();root.style.overflow='';from=null;setHash('');if(lastFocus&&lastFocus.isConnected)lastFocus.focus({preventScroll:true})}
function open(id,keepTop){var e=document.getElementById(id);if(!e)return;if(!$('.alh-fp.on'))lastFocus=document.activeElement;shut();e.classList.add('on');e.setAttribute('aria-hidden','false');e.scrollTop=keepTop||0;root.style.overflow='hidden';setHash(hashOf(id));var x=$('.alh-x',e);if(x)x.focus({preventScroll:true})}
function menu(o){var d=$('.alh-dd');if(d)d.open=o}
function goto(id){var s=document.getElementById(id);if(s)s.scrollIntoView()}
function back(){if(from){var t=fromTop;from=null;open('alh-ab',t)}else closeAll()}

document.addEventListener('click',function(e){
 var t=e.target.closest&&e.target.closest('[data-open],[data-close],[data-stays],a[href^="#"]');if(!t)return;
 if(t.dataset.open){e.preventDefault();menu(false);if(t.closest('#alh-ab')){from='alh-ab';fromTop=$('#alh-ab').scrollTop}else if(t.closest('.alh-fp'))from=null;open(t.dataset.open);return}
 if('close' in t.dataset){e.preventDefault();back();return}
 if('stays' in t.dataset){e.preventDefault();from=null;closeAll();goto('stays');return}
 var h=t.getAttribute('href').slice(1);if(document.getElementById(h)){e.preventDefault();menu(false);closeAll();goto(h)}
});
document.addEventListener('keydown',function(e){if(e.key!=='Escape'||lbOn())return;var d=$('.alh-dd');if(d&&d.open){menu(false);return}if($('.alh-fp.on'))back()});
addEventListener('scroll',function(){var t=$('#topBar');if(t)t.classList.toggle('is-scrolled',scrollY>120)},{passive:true});

/* 사진 크게 보기: 화살표 단추 없이 좌우로 */
var lb,im,ct,list=[],idx=0;
function lbOn(){return lb&&lb.classList.contains('on')}
function pad(n){return(n<10?'0':'')+n}
function show(i){if(!list.length)return;idx=(i+list.length)%list.length;im.src=list[idx];ct.textContent=pad(idx+1)+' / '+pad(list.length)}
function lbClose(){lb.classList.remove('on');lb.setAttribute('aria-hidden','true');im.removeAttribute('src')}
function lbOpen(a,i){list=a;lb.classList.add('on');lb.setAttribute('aria-hidden','false');show(i)}
function buildLb(){
 var w=root.lang==='en'?['Close','Previous photo','Next photo']:['닫기','이전 사진','다음 사진'];
 if(lb)lb.remove();
 lb=document.createElement('div');lb.id='alh-lb';lb.setAttribute('aria-hidden','true');
 lb.innerHTML='<button class="lb-x" type="button"></button><button class="lb-p" type="button"></button><button class="lb-n" type="button"></button><img alt=""><div class="lb-c"></div>';
 ['.lb-x','.lb-p','.lb-n'].forEach(function(s,i){$(s,lb).setAttribute('aria-label',w[i])});
 document.body.appendChild(lb);im=$('img',lb);ct=$('.lb-c',lb);
 $('.lb-x',lb).onclick=function(e){e.stopPropagation();lbClose()};
 $('.lb-p',lb).onclick=function(e){e.stopPropagation();show(idx-1)};
 $('.lb-n',lb).onclick=function(e){e.stopPropagation();show(idx+1)};
 im.onclick=function(e){e.stopPropagation();show(idx+1)};
 lb.onclick=function(e){if(e.target===lb||e.target===ct)lbClose()};
 var tx=null,ty=0;
 lb.addEventListener('touchstart',function(e){tx=e.touches[0].clientX;ty=e.touches[0].clientY},{passive:true});
 lb.addEventListener('touchend',function(e){if(tx===null)return;var dx=e.changedTouches[0].clientX-tx,dy=e.changedTouches[0].clientY-ty;tx=null;if(Math.abs(dx)>40&&Math.abs(dx)>Math.abs(dy))show(idx+(dx<0?1:-1))});
}
document.addEventListener('keydown',function(e){if(!lbOn())return;if(e.key==='Escape')lbClose();else if(e.key==='ArrowLeft')show(idx-1);else if(e.key==='ArrowRight')show(idx+1);else return;e.preventDefault();e.stopImmediatePropagation()},true);

function gallery(sw){
 var tr=$('.alh-sw-track',sw),bar=$('.alh-sw-bar i',sw),imgs=$$('img',tr),srcs=imgs.map(function(x){return x.src});
 function upd(){var max=tr.scrollWidth-tr.clientWidth,w=Math.max(.12,Math.min(1,tr.clientWidth/Math.max(1,tr.scrollWidth)));bar.style.width=(w*100)+'%';var p=max>0?tr.scrollLeft/max:0;bar.style.transform='translateX('+(p*(1/w-1)*100)+'%)'}
 tr.addEventListener('scroll',upd,{passive:true});addEventListener('resize',upd);imgs.forEach(function(x){x.addEventListener('load',upd)});setTimeout(upd,300);
 var down=false,sx=0,sl=0,moved=0;
 tr.addEventListener('mousedown',function(e){if(e.button!==0)return;down=true;moved=0;sx=e.pageX;sl=tr.scrollLeft;e.preventDefault()});
 addEventListener('mousemove',function(e){if(!down)return;var d=e.pageX-sx;moved=Math.max(moved,Math.abs(d));if(moved>4)tr.classList.add('drag');tr.scrollLeft=sl-d});
 addEventListener('mouseup',function(){if(!down)return;down=false;setTimeout(function(){tr.classList.remove('drag')},0)});
 tr.addEventListener('keydown',function(e){var s=e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0;if(s){e.preventDefault();tr.scrollBy({left:s*tr.clientWidth*.7,behavior:'smooth'})}});
 imgs.forEach(function(x,i){x.addEventListener('click',function(e){if(moved>4){e.preventDefault();moved=0;return}lbOpen(srcs,i)})});
}
window.__alhInit=function(){
 buildLb();$$('.alh-sw').forEach(gallery);
 $$('.alh-st-hero img').forEach(function(x){x.addEventListener('click',function(){lbOpen([x.src],0)})});
 var c=$('#alh-os .c');if(c)c.onclick=function(){var o=$('#alh-os');$('details',o).open=false;o.scrollIntoView()};
 var h=location.hash,id=idOf(h);if(id)open(id);else{syncLang(h.slice(1));}
};
window.__alhOpenId=function(){var e=$('.alh-fp.on');return e?e.id:null};
window.__alhOpen=open;
if(!window.__ALH_PREVIEW)window.__alhInit();
})();
