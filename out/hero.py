#!/usr/bin/env python3
"""Hero for paths.html: a constellation graph of the real mechanisms over dithered hills.

Nodes are mechanisms (colour = era, size = current FIT). Edges are a minimum spanning tree
over genome distance plus each node's two nearest neighbours, so lines mean "similar design".
SHARED_JS (also used by the 3D page) must come first. The JS expects ROWS and openRow from the page, and exposes hero.update(scored).
"""
import brand as B

HTML = f"""<header id=hero><canvas id=land aria-hidden=true></canvas><canvas id=graph role=img aria-label="Graph of the 50 mechanisms, linking similar designs. The table below lists the same data."></canvas>
<nav>{B.LOCKUP}<a class=btn href="space3d.html">Compare dimensions \u2192</a></nav>
<div class=herogrid><div class=herotext><h1>Love.fund <span class=hl>design space</span> explorer</h1>
<p>Pick what matters most to you and the ranking updates. <b>Click any column header</b> for what it means. <b>Click any row</b> or dot for detail and what a pilot would look like.</p></div>
<div id=gbox></div></div>
<div id=eras></div><div id=gtip></div></header>"""

CSS = """
#hero{position:relative;overflow:hidden;background:var(--brown);color:var(--beige);border-bottom:6px double var(--beige);outline:1px solid var(--brown)}
#hero canvas{position:absolute;left:0;top:0;width:100%;height:100%}
#land{image-rendering:pixelated}
#hero nav,.herogrid,#eras{position:relative;max-width:1148px;margin:0 auto;padding-left:24px;padding-right:24px;pointer-events:none}
#hero nav a{pointer-events:auto}
#hero .btn{border-color:var(--beige);box-shadow:3px 3px 0 var(--beige)}
#hero .btn:hover{background:var(--beige);color:var(--brown)}
.herogrid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:32px;min-height:540px}
.herotext{padding:32px 0 215px}
#hero h1{font-size:clamp(44px,6.6vw,84px);line-height:1.14;letter-spacing:-.035em;font-weight:500;margin:0 0 24px;isolation:isolate}
#hero .hl{color:var(--brown)}
#hero .hl::before{inset:.24em -.08em .1em}
.herotext p{margin:0;max-width:440px}
#gbox{margin:8px 0 165px}
#eras{display:flex;flex-wrap:wrap;gap:6px 18px;padding-top:10px;padding-bottom:12px;font-size:14px}
#eras::before{content:"";position:absolute;z-index:-1;inset:0 -100vw;background:var(--brown);border-top:1px solid var(--beige)}
#eras{z-index:1}
#eras i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px}
#eras .key{margin-left:auto}
#gtip{position:absolute;display:none;z-index:2;pointer-events:none;background:var(--beige);color:var(--brown);border:3px double var(--brown);padding:6px 12px;font-size:15px;white-space:nowrap}
#gtip b{color:var(--orange)}
@media(max-width:800px){.herogrid{grid-template-columns:1fr;gap:8px}.herotext{padding:20px 0 0}#gbox{height:320px;margin:0 0 90px}#hero nav,.herogrid,#eras{padding-left:16px;padding-right:16px}#eras .key{margin-left:0}}
"""

SHARED_JS = r"""
const ERA={'Hunter-Gatherer':'#E8663A','Agricultural':'#8FBF3A','Industrial':'#F5D6C2','Information':'#4FA9D0','Onchain':'#C9B52A'};
const hash=(x,y)=>{const s=Math.sin(x*127.1+y*311.7)*43758.5453;return s-Math.floor(s)};
const dist=(a,b)=>Math.sqrt(a.v.reduce((t,q,i)=>t+(q-b.v[i])**2,0));
// edges over genome vectors .v: a spanning tree keeps it connected, two nearest neighbours add clusters
function similarEdges(N){const E=new Map(),add=(i,j)=>E.set(Math.min(i,j)+'-'+Math.max(i,j),[i,j,dist(N[i],N[j])]);
const inn=[0],out=new Set(N.map((_,i)=>i).slice(1));
while(out.size){let b=[1e9];for(const i of inn)for(const j of out){const d=dist(N[i],N[j]);if(d<b[0])b=[d,i,j]}add(b[1],b[2]);inn.push(b[2]);out.delete(b[2])}
N.forEach((n,i)=>N.map((m,j)=>[dist(n,m),j]).filter(a=>a[1]!==i).sort((a,b)=>a[0]-b[0]).slice(0,2).forEach(a=>add(i,a[1])));
return[...E.values()]}
// dithered hills under a low sun, drawn at 1/3 scale
const M=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5];
const noise=(x,y)=>{const i=Math.floor(x),j=Math.floor(y),f=x-i,h=y-j,u=f*f*(3-2*f),v=h*h*(3-2*h);return(hash(i,j)*(1-u)+hash(i+1,j)*u)*(1-v)+(hash(i,j+1)*(1-u)+hash(i+1,j+1)*u)*v};
const fbm=(x,y)=>noise(x,y)*.6+noise(x*2.2,y*2.2)*.28+noise(x*4.6,y*4.6)*.12;
const LAYERS=[[62,67,116,190,90],[34,116,152,150,80],[106,147,24,112,64],[201,72,29,70,60]];
function drawLand(land,W,H,sx,sy,sr,k0=1,stars=0){const p=3,w=Math.ceil(W/p),h=Math.ceil(H/p);land.width=w;land.height=h;const c=land.getContext('2d'),im=c.createImageData(w,h),d=im.data;
 for(let i=0;i<w;i++){const X=i*p,R=LAYERS.map((L,k)=>H-k0*(46+L[3]*.8+(fbm(X/(330-k*45)+k*17,k*5.3)-.5)*L[4]*2.6));
  for(let j=0;j<h;j++){const Y=j*p,o=(j*w+i)*4,m=(M[(j%4)*4+i%4]+.5)/16;let col=[38,17,3];
   if(stars&&hash(i+.5,j+.5)<stars)col=hash(j,i)<.3?[250,241,219]:[120,98,80];
   const sd=Math.hypot(X-sx,Y-sy);let t=sd<sr?.95-(Y-sy+sr)/(2*sr)*.45:Math.max(0,.26-(sd-sr)/420);
   if(t>m)col=[201,72,29];
   LAYERS.forEach((L,k)=>{if(Y>R[k]){const e=Y-R[k];const q=.98-e/(120-k*8)+(fbm(X/60+k*9,Y/26)-.5)*.6;col=q>m?L:[38,17,3]}});
   d[o]=col[0];d[o+1]=col[1];d[o+2]=col[2];d[o+3]=255}}
 c.putImageData(im,0,0)}
"""

JS = r"""
const hero=(()=>{
const el=document.getElementById('hero'),land=document.getElementById('land'),cv=document.getElementById('graph'),box=document.getElementById('gbox'),tip=document.getElementById('gtip'),g=cv.getContext('2d');
document.getElementById('eras').innerHTML=Object.entries(ERA).map(([k,c])=>`<span><i style="background:${c}"></i>${k}</span>`).join('')+'<span class=key>Bigger dot = better fit. Lines link similar designs.</span>';
const N=Object.keys(ROWS).map((id,i)=>({id,r:ROWS[id],v:Object.values(ROWS[id].coords),x:hash(i,1)-.5,y:hash(i,2)-.5,ph:hash(i,3)*6.28,s:0,to:0}));
const edges=similarEdges(N);
for(let k=0;k<420;k++){const c=.02*(1-k/420)+.001;
 N.forEach(n=>{n.fx=-n.x*1.6;n.fy=-n.y*1.6});
 for(let i=0;i<N.length;i++)for(let j=i+1;j<N.length;j++){const a=N[i],b=N[j],dx=a.x-b.x,dy=a.y-b.y,q=.05/(dx*dx+dy*dy+.002);a.fx+=dx*q;a.fy+=dy*q;b.fx-=dx*q;b.fy-=dy*q}
 edges.forEach(([i,j,d])=>{const a=N[i],b=N[j],dx=b.x-a.x,dy=b.y-a.y,l=Math.hypot(dx,dy)+1e-6,f=(l-(.1+d*.12))*5/l;a.fx+=dx*f;a.fy+=dy*f;b.fx-=dx*f;b.fy-=dy*f});
 N.forEach(n=>{const l=Math.hypot(n.fx,n.fy)+1e-6,m=Math.min(l*c,.06)/l;n.x+=n.fx*m;n.y+=n.fy*m})}
for(const a of ['x','y']){const v=N.map(n=>n[a]),lo=Math.min(...v),hi=Math.max(...v);N.forEach(n=>n[a]=(n[a]-lo)/(hi-lo))}
let W,H,B0;
const scenery=()=>drawLand(land,W,H,W*(W>800?.6:.5),H-190,W>800?105:70);
const still=matchMedia('(prefers-reduced-motion:reduce)').matches;
let hot=null;
function size(){const r=el.getBoundingClientRect(),b=box.getBoundingClientRect(),q=devicePixelRatio||1;
 const nw=Math.round(r.width),nh=Math.round(r.height);B0={x:b.left-r.left+14,y:b.top-r.top+14,w:b.width-28,h:b.height-28};
 if(nw!==W||nh!==H){W=nw;H=nh;cv.width=W*q;cv.height=H*q;g.setTransform(q,0,0,q,0,0);scenery()}draw(0)}
function draw(t){if(!W)return;g.clearRect(0,0,W,H);
 N.forEach(n=>{n.s+=still||!t?n.to-n.s:(n.to-n.s)*.12;n.X=B0.x+n.x*B0.w+(still?0:Math.sin(t/1700+n.ph)*3);n.Y=B0.y+n.y*B0.h+(still?0:Math.cos(t/2100+n.ph*2)*3)});
 const near=new Set(hot?[hot]:[]);
 edges.forEach(([i,j])=>{const a=N[i],b=N[j],on=hot&&(a===hot||b===hot);if(on){near.add(a);near.add(b)}
  g.strokeStyle=on?'#FAF1DB':'rgba(250,241,219,'+(hot?.14:.38)+')';g.lineWidth=on?2:1;g.beginPath();g.moveTo(a.X,a.Y);g.lineTo(b.X,b.Y);g.stroke()});
 N.forEach(n=>{const r=3+n.s*9;g.globalAlpha=hot&&!near.has(n)?.35:1;g.beginPath();g.arc(n.X,n.Y,r+2.5,0,7);g.fillStyle='#261103';g.fill();
  g.beginPath();g.arc(n.X,n.Y,r,0,7);g.fillStyle=ERA[n.r.era]||'#FAF1DB';g.fill();if(n===hot){g.strokeStyle='#FAF1DB';g.lineWidth=2;g.stroke()}});g.globalAlpha=1;
 if(!hot){g.font='500 14px Sebenta, Besley, Georgia, serif';g.textBaseline='middle';const used=N.map(n=>{const R=3+n.to*9;return{x:B0.x+n.x*B0.w-R,y:B0.y+n.y*B0.h-R,w:2*R,h:2*R}});let k=0;
  for(const n of [...N].sort((a,b)=>b.to-a.to).slice(0,20)){if(k>=5)break;const tw=g.measureText(n.r.name).width+10,R=3+n.to*9+5,ax=B0.x+n.x*B0.w,ay=B0.y+n.y*B0.h,left=ax+R+tw>B0.x+B0.w+14;
   const q={x:left?ax-R-tw:ax+R,y:ay-10,w:tw,h:20};if(used.some(u=>q.x<u.x+u.w&&q.x+q.w>u.x&&q.y<u.y+u.h&&q.y+q.h>u.y))continue;used.push(q);k++;
   const X=q.x+n.X-ax,Y=q.y+n.Y-ay;g.fillStyle='rgba(38,17,3,.85)';g.fillRect(X,Y,q.w,q.h);g.fillStyle='#FAF1DB';g.fillText(n.r.name,X+5,Y+11)}}}
const pick=e=>{const r=el.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;let b=null,d=22;N.forEach(n=>{const q=Math.hypot(n.X-x,n.Y-y);if(q<d){d=q;b=n}});return b};
cv.addEventListener('pointermove',e=>{const n=pick(e);if(n!==hot){hot=n;cv.style.cursor=n?'pointer':'';tip.style.display=n?'block':'none';
  if(n){tip.innerHTML=`${n.r.name} <b>${n.fit.toFixed(1)}</b>`;const w=tip.offsetWidth;tip.style.left=Math.max(8,Math.min(W-w-8,n.X-w/2))+'px';tip.style.top=(n.Y-tip.offsetHeight-18)+'px'}if(still)draw(0)}});
cv.addEventListener('pointerleave',()=>{hot=null;tip.style.display='none';if(still)draw(0)});
cv.addEventListener('click',e=>{const n=pick(e);if(n)openRow(n.r,n.r.scores)});
new ResizeObserver(size).observe(el);document.fonts.ready.then(size);
if(!still)(function loop(t){if(scrollY<H)draw(t||1);requestAnimationFrame(loop)})();
return{update(sc){const hi=sc[0].fit,lo=sc[sc.length-1].fit,by=Object.fromEntries(sc.map(o=>[o.id,o.fit]));N.forEach(n=>{n.fit=by[n.id];n.to=Math.pow((n.fit-lo)/((hi-lo)||1),1.2)});if(still)draw(0)}};
})();
"""
