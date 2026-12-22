/* ---- çalıştırma ---- */
const G={st:'off',pl:'p',ph:'n',lang:'tk',pg:0,g:1,ny:0,tip:0};
function paint(root){(root||document).querySelectorAll('.scr').forEach(s=>{const L=T[G.lang],c=G.pl=='p'?'de':'tr',d=s.dataset;d.c=c;d.st=G.st;d.pl=G.pl;d.ph=G.ph;d.pg=G.pg;d.ny=G.ny;d.tip=G.tip;
 s.querySelectorAll('[data-t]').forEach(e=>{const v=L[e.dataset.t];if(e.textContent!==v)e.textContent=v});s.querySelectorAll('[data-l]').forEach(e=>e.setAttribute('aria-label',L[e.dataset.l]));
 const S={t:L[G.st],h:L[G.st+'H'],c:L[c],ms:(c=='de'?120:200)+' ms'};s.querySelectorAll('[data-s]').forEach(e=>e.textContent=S[e.dataset.s]);
 s.querySelectorAll('.h0').forEach(e=>e.hidden=G.st=='on'&&G.pl=='f');s.querySelectorAll('.lf').forEach(e=>e.src=`i/${G.lang=='tk'?'tm':G.lang}.svg`);s.querySelectorAll('.cf').forEach(e=>e.src=`i/${c}.svg`);
 s.querySelectorAll('[data-g]').forEach(e=>e.classList.toggle('gld',+e.dataset.g==G.g));s.querySelectorAll('.noton2').forEach(e=>{e.style.transition='opacity .4s';e.style.opacity=G.st=='con'?0:1});
 if(s._x)s._x(c)})}
let tm=0,tm2=0;
function set(o){Object.assign(G,o);paint();window.onset&&onset()}
function on(){clearTimeout(tm);clearTimeout(tm2);set({st:'on'});tm2=setTimeout(()=>{set({tip:1});tm2=setTimeout(()=>set({tip:0}),15000)},3200)}
function power(){clearTimeout(tm);clearTimeout(tm2);if(G.st=='off'){set({st:'con',tip:0});tm=setTimeout(on,3000)}else set({st:'off',tip:0})}
document.addEventListener('click',e=>{const s=e.target.closest('.scr');if(!s)return;const b=e.target.closest('[data-a],[data-g]');if(!b||b._skip)return;const a=b.dataset.a;if(b.dataset.g)set({g:+b.dataset.g});else if(a=='pow')power();else if(a=='pubg')set({pg:G.pg?0:1});else if(a=='tipx'){clearTimeout(tm2);set({tip:0})}else if(a=='lang')set({lang:{tk:'ru',ru:'tr',tr:'tk'}[G.lang]});else if(a=='note')b.classList.toggle('act')});
