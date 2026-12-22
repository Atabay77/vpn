/* ---- çalıştırma ---- */
const G={st:'off',pl:'p',ph:'n',lang:'tk',pg:0,g:1};
const MINI={tm:[142,100.1],de:[84.9,77.6],tr:[109.3,101.2]};
function paint(root){(root||document).querySelectorAll('.scr').forEach(s=>{const L=T[G.lang],c=G.pl=='p'?'de':'tr';s.dataset.st=G.st;s.dataset.pl=G.pl;s.dataset.ph=G.ph;s.dataset.pg=G.pg;
 s.querySelectorAll('[data-t]').forEach(e=>e.textContent=L[e.dataset.t]);s.querySelectorAll('[data-l]').forEach(e=>e.setAttribute('aria-label',L[e.dataset.l]));
 const S={t:L[G.st],h:L[G.st+'H'],c:L[c],ms:(c=='de'?120:200)+' ms'};s.querySelectorAll('[data-s]').forEach(e=>e.textContent=S[e.dataset.s]);
 s.querySelectorAll('.h0').forEach(e=>e.hidden=G.st=='on'&&G.pl=='f');s.querySelectorAll('.lf').forEach(e=>e.src=`i/${G.lang=='tk'?'tm':G.lang}.svg`);s.querySelectorAll('.cf').forEach(e=>e.src=`i/${c}.svg`);
 s.querySelectorAll('.dl .o').forEach(e=>e.src=`i/dial_${G.ph}.webp`);s.querySelectorAll('[data-g]').forEach(e=>e.classList.toggle('gld',+e.dataset.g==G.g));
 const a=MINI.tm,b=MINI[c],g=s.querySelector('.ga');if(g){g.setAttribute('d',`M${a}Q${(a[0]+b[0])/2} ${Math.min(a[1],b[1])-34} ${b}`);const q=(k,p)=>{const e=s.querySelector(k);e.setAttribute('cx',p[0]);e.setAttribute('cy',p[1])};q('.gb1',a);q('.gb2',b)}
 if(s._x)s._x(c)})}
let tm=0;
function set(o){Object.assign(G,o);paint();window.onset&&onset()}
function power(){clearTimeout(tm);if(G.st=='off'){set({st:'con'});tm=setTimeout(()=>set({st:'on'}),2600)}else set({st:'off'})}
document.addEventListener('click',e=>{const s=e.target.closest('.scr');if(!s)return;const b=e.target.closest('[data-a],[data-g]');if(!b)return;const a=b.dataset.a;if(b.dataset.g)set({g:+b.dataset.g});else if(a=='pow')power();else if(a=='pubg')set({pg:G.pg?0:1});else if(a=='lang')set({lang:{tk:'ru',ru:'tr',tr:'tk'}[G.lang]});else if(a=='note')b.classList.toggle('act')});
