#!/usr/bin/env python3
"""3D explorer: a constellation of similar designs that re-forms when dims are mapped to X,Y,Z,Color,Size."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import assembly_space as A
import brand as B
import hero

HERE=os.path.dirname(os.path.abspath(__file__))
AXMAPS=json.load(open(os.path.join(HERE,"axmaps.json")))
DESC=json.load(open(os.path.join(HERE,"descriptions.json")))
ms=A.ranked()
AXES=[("era","Old","New"),
 ("local","Global","Local"),("gift","Commodified","Gift"),("relational","Algorithmic","Relational"),
 ("agent","Human-run","Agent-run"),("perpetual","One-shot","Perpetual"),("retroactive","Proactive","Retroactive"),
 ("attestation","No attest.","Attestation"),("democratic","Technocratic","Democratic"),
 ("returns","No return","Return-seek"),("permissionless","Gated","Permissionless"),
 ("profit","Non-profit","For-profit"),("complex","Simple","Complex"),("drill","low DRILL","high DRILL")]
def axcoord(ax,g,era=None):
    m=AXMAPS[ax]
    if m.get("eraKey"): return m["vals"].get(era,0.5)
    if m.get("composite"):
        xs=[s["vals"].get(g[s["key"]],0.5) for s in m["subs"]]; return sum(xs)/len(xs)
    return m["vals"].get(g[m["key"]],0.5)
def coords(g,era=None):
    return {ax:axcoord(ax,g,era) for ax in AXMAPS}
maxd=max(m["scores"]["drill"] for m in ms)
pts=[]
for m in ms:
    c=coords(m["g"],m["era"]); c["drill"]=round(m["scores"]["drill"]/maxd,3)
    pts.append({"name":m["name"],"era":m["era"],"drill":m["scores"]["drill"],
                "c":c,
                "scores":m["scores"],"desc":DESC[m["name"]]})


# (id, title, blurb, {slot: axis}); an unset colour means era, an unset size means DRILL score
VIEWS=[
 ("stars","Constellation","Every dot is a way to fund things. Lines link similar designs.",{}),
 ("time","Through time","Do old ideas still score best? Older sits left, higher scores sit up top.",{"x":"era","y":"drill","z":"relational"}),
 ("warm","Warm or cold","Local, gift-like and relational designs gather in one corner.",{"x":"local","y":"gift","z":"relational"}),
 ("money","Follow the money","Who expects a return, who runs for profit, and what stays a gift.",{"x":"returns","y":"profit","z":"gift"}),
 ("decides","Who decides","People or agents, crowds or experts, open or gated.",{"x":"agent","y":"democratic","z":"permissionless"}),
]

CSS="""
body{overflow:hidden;background:var(--brown);color:var(--beige);font-size:16px;line-height:1.4;--x:#E8663A;--y:#8FBF3A;--z:#4FA9D0}
#land{position:fixed;left:-15vw;top:0;width:130vw;image-rendering:pixelated;will-change:transform}
#gl,#lab{position:fixed;inset:0}#gl canvas{display:block}#lab{width:100%;height:100%;pointer-events:none}
#gl{cursor:grab;touch-action:none}#gl.drag{cursor:grabbing}#gl.hit{cursor:pointer}
header{position:fixed;left:0;right:0;top:0;padding:24px 28px;display:flex;justify-content:space-between;align-items:flex-start;gap:24px;pointer-events:none;z-index:5}
header .btn{pointer-events:auto;border-color:var(--beige);box-shadow:3px 3px 0 var(--beige)}header .btn:hover{background:var(--beige);color:var(--brown)}
#title{position:fixed;left:28px;top:84px;max-width:340px;pointer-events:none;z-index:4}
h1{font-size:clamp(32px,4vw,52px);line-height:1.05;letter-spacing:-.03em;font-weight:500;margin:0 0 10px}
#title p{margin:0;font-size:17px}
#bar{position:fixed;left:0;right:0;bottom:0;background:var(--brown);border-top:4px double var(--beige);padding:14px 28px;z-index:6}
#views,#dims,#key{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center}
#views button{font-size:16px;padding:7px 14px;background:transparent;color:var(--beige);border:1px solid var(--beige)}
#views button:hover{background:rgba(250,241,219,.14)}
#views button[aria-pressed=true]{background:var(--blush);color:var(--brown);border-color:var(--blush)}
#dims{margin-top:12px;gap:8px 16px}
#dims label{display:flex;align-items:center;gap:7px;font-family:var(--display);font-weight:900;font-size:11px;text-transform:uppercase}
#dims label i{width:10px;height:10px;background:var(--k)}
#dims select{font-size:14px;padding:5px 6px;background:var(--brown);color:var(--beige);border:1px solid var(--beige);max-width:205px}
#key{font-size:14px;margin-left:auto;gap:4px 14px}
#key i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px}
#key .ramp{width:90px;height:10px;border-radius:0;margin:0 7px;background:linear-gradient(90deg,#5A61A8,#E8663A,#FAF1DB)}
#toggle{display:none}
#tip{position:fixed;display:none;pointer-events:none;z-index:7;background:var(--beige);color:var(--brown);border:3px double var(--brown);padding:10px 14px;font-size:14px;width:270px}
#tip b{font-size:17px;font-weight:600}#tip em{font-style:normal;font-weight:700;color:var(--orange);font-size:17px}
.mt{display:grid;grid-template-columns:1fr 60px 1fr;gap:8px;align-items:center;margin-top:5px;font-size:12.5px;line-height:1.15}.mt span:last-child{text-align:right;order:3}
.mt u{display:block;position:relative;height:1px;background:var(--brown)}.mt u::after{content:"";position:absolute;left:var(--p);top:-4px;width:9px;height:9px;margin-left:-4px;border-radius:50%;background:var(--orange)}
#card{position:fixed;right:0;top:0;bottom:0;width:min(400px,100vw);background:var(--beige);color:var(--brown);border-left:4px double var(--brown);padding:30px 26px 40px;overflow-y:auto;transform:translateX(102%);visibility:hidden;transition:transform .25s,visibility .25s;z-index:9}
#card.open{transform:none;visibility:visible}
#card h2{font-size:32px;line-height:1.15;letter-spacing:-.03em;font-weight:500;margin:0 34px 4px 0}#card h2 em{font-style:normal;color:var(--orange)}
#card h3{font-family:var(--display);font-weight:900;font-size:13px;text-transform:uppercase;margin:26px 0 8px}
#card p{margin:0}#card ul{margin:0;padding-left:20px}#card li{margin-bottom:6px}#card li::marker{color:var(--orange)}
#card .sc{display:flex;justify-content:space-between;border-bottom:2px dotted var(--brown);padding:6px 0 2px}
#card .rel{display:flex;flex-wrap:wrap;gap:8px}#card .rel button{font-size:15px;padding:6px 11px;text-align:left}#card .rel button:hover{background:var(--blush)}
#close{position:absolute;right:16px;top:14px;border:0;font-size:30px;line-height:1;padding:4px 8px}#close:hover{color:var(--orange)}
#nogl{display:none;position:fixed;inset:0;place-content:center;text-align:center;padding:24px;font-size:20px}
@media(max-width:900px){header{padding:16px}.lockup{height:22px}.btn{font-size:14px;padding:7px 10px}#title{left:16px;top:66px;right:16px;max-width:none}#title p{font-size:15px;max-width:330px}
#bar{padding:10px 16px}#views{flex-wrap:nowrap;overflow-x:auto;margin-right:-16px;padding-bottom:4px}#views button{white-space:nowrap;font-size:15px;padding:6px 11px;flex:none}
#toggle{display:block;margin-top:8px;font-size:14px;background:none;color:var(--beige);border:0;padding:4px 0;text-decoration:underline;text-underline-offset:4px}
body.picking #title{display:none}#dims{display:none}#bar.more #dims{display:grid;grid-template-columns:1fr;gap:6px}#dims label{justify-content:space-between}#dims select{max-width:230px;width:230px}#key{margin:6px 0 0;font-size:12.5px;gap:2px 10px}}
@media(prefers-reduced-motion:reduce){#card{transition:none}}
"""

JS=r"""
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
const $=id=>document.getElementById(id),still=matchMedia('(prefers-reduced-motion:reduce)').matches,D3=['x','y','z'],SLOTS=['x','y','z','c','s'];
const axis=k=>AXES.find(a=>a[0]===k),rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255);
const N=PTS.map((p,i)=>({...p,i,v:Object.entries(p.c).filter(e=>e[0]!=='drill').map(e=>e[1]),home:new THREE.Vector3(hash(i,1)-.5,hash(i,2)-.5,hash(i,3)-.5),goal:new THREE.Vector3(),pos:new THREE.Vector3(),col:[1,1,1],r:0,rTo:.05,dim:0,delay:0}));
const edges=similarEdges(N),rel=N.map(()=>[]);edges.forEach(([i,j,d])=>{rel[i].push([d,j]);rel[j].push([d,i])});rel.forEach(r=>r.sort((a,b)=>a[0]-b[0]));
// 3D force layout for the constellation
{const f=N.map(()=>new THREE.Vector3()),t=new THREE.Vector3();
for(let k=0;k<360;k++){const c=.025*(1-k/360)+.001;N.forEach((n,i)=>f[i].copy(n.home).multiplyScalar(-1.5));
 for(let i=0;i<N.length;i++)for(let j=i+1;j<N.length;j++){t.subVectors(N[i].home,N[j].home);t.multiplyScalar(.06/(t.lengthSq()+.003));f[i].add(t);f[j].sub(t)}
 edges.forEach(([i,j,d])=>{t.subVectors(N[j].home,N[i].home);const l=t.length()+1e-6;t.multiplyScalar((l-(.12+d*.15))*5/l);f[i].add(t);f[j].sub(t)});
 N.forEach((n,i)=>{const l=f[i].length()+1e-6;n.home.addScaledVector(f[i],Math.min(l*c,.06)/l)})}
const box=new THREE.Box3().setFromPoints(N.map(n=>n.home)),mid=box.getCenter(new THREE.Vector3()),sz=box.getSize(new THREE.Vector3());
N.forEach(n=>{n.home.sub(mid);n.home.set(n.home.x/sz.x*2.9,n.home.y/sz.y*2,n.home.z/sz.z*2.6);n.pos.copy(n.home).multiplyScalar(still?1:.05)})}

let rnd;try{rnd=new THREE.WebGLRenderer({antialias:true,alpha:true})}catch(e){$('nogl').style.display='grid';throw e}
rnd.setPixelRatio(Math.min(devicePixelRatio,2));$('gl').appendChild(rnd.domElement);
const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(42,1,.1,60),ctr=new OrbitControls(cam,rnd.domElement);
ctr.enableDamping=true;ctr.enablePan=false;ctr.minDistance=2;ctr.maxDistance=12;ctr.maxPolarAngle=1.75;ctr.autoRotateSpeed=.55;
// planets: ordered-dithered shading, lit from the upper left
const sphere=new THREE.SphereGeometry(1,40,28);
const mat=()=>new THREE.ShaderMaterial({uniforms:{c:{value:[1,1,1]},dim:{value:0},px:{value:2*rnd.getPixelRatio()}},
 vertexShader:'varying vec3 n;void main(){n=normalize(normalMatrix*normal);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`uniform vec3 c;uniform float dim,px;varying vec3 n;
 float b2(vec2 a){a=floor(a);return fract(a.x/2.+a.y*a.y*.75);}float b4(vec2 a){return b2(.5*a)*.25+b2(a);}
 void main(){float m=b4(gl_FragCoord.xy/px)+.03;vec3 k=normalize(n),l=normalize(vec3(-.5,.65,.6)),bg=vec3(.149,.067,.012);
 float d=dot(k,l)*.75+.42;vec3 o=d>m?c:mix(bg,c,.3);if(pow(max(dot(k,l),0.),14.)*.9>m)o=mix(c,vec3(1.,.97,.9),.75);
 gl_FragColor=vec4(mix(o,bg,dim*.72),1.);}`});
N.forEach(n=>{n.mesh=new THREE.Mesh(sphere,mat());scene.add(n.mesh)});
const lg=new THREE.BufferGeometry(),lp=new Float32Array(edges.length*6),lc=new Float32Array(edges.length*8);
lg.setAttribute('position',new THREE.BufferAttribute(lp,3));lg.setAttribute('color',new THREE.BufferAttribute(lc,4));
const web=new THREE.LineSegments(lg,new THREE.LineBasicMaterial({vertexColors:true,transparent:true,depthWrite:false}));web.frustumCulled=false;scene.add(web);
let frame=new THREE.Group();scene.add(frame);
const line=(pts,color,opacity)=>frame.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts),new THREE.LineBasicMaterial({color,transparent:true,opacity,depthWrite:false})));
const AX={x:'#E8663A',y:'#8FBF3A',z:'#4FA9D0'},V=(x,y,z)=>new THREE.Vector3(x,y,z);

const SEL={x:'',y:'',z:'',c:'',s:''};let axisLabels=[],hot=null,sel=null,camGoal=null,mode='stars',W,H,barH=0,idle=0;
SLOTS.forEach(d=>{const el=$('sel'+d);el.innerHTML=`<option value="">${d==='c'?'era':d==='s'?'overall score':'\u2014 none \u2014'}</option>`+AXES.map(([k,lo,hi])=>`<option value=${k}>${lo} \u2192 ${hi}</option>`).join('');
 el.onchange=()=>{SEL[d]=el.value;mode=D3.some(k=>SEL[k])?'custom':'stars';apply()}});
$('views').innerHTML=VIEWS.map(v=>`<button data-v=${v[0]}>${v[1]}</button>`).join('');
$('views').onclick=e=>{const b=e.target.closest('button');if(!b)return;const v=VIEWS.find(v=>v[0]===b.dataset.v);SLOTS.forEach(d=>{SEL[d]=v[3][d]||'';$('sel'+d).value=SEL[d]});mode=v[0];apply()};
$('toggle').onclick=()=>{const o=$('bar').classList.toggle('more');$('toggle').textContent=o?'Hide dimensions':'Choose dimensions';$('toggle').setAttribute('aria-expanded',o);document.body.classList.toggle('picking',o);apply()};
const RAMP=['#5A61A8','#E8663A','#FAF1DB'].map(rgb),ramp=t=>{const i=t<.5?0:1,f=t*2-i;return RAMP[i].map((v,k)=>v+(RAMP[i+1][k]-v)*f)};

function apply(){const on=D3.filter(d=>SEL[d]),star=!on.length;
 N.forEach(n=>{if(star)n.goal.copy(n.home);else D3.forEach(d=>n.goal[d]=SEL[d]?n.c[SEL[d]]*2-1:0);
  n.rTo=.032+.075*(SEL.s?n.c[SEL.s]:n.c.drill);n.col=SEL.c?ramp(n.c[SEL.c]):rgb(ERA[n.era]);n.delay=still?0:hash(n.i,9)*.45});
 // many mechanisms share exact coordinates: fan each pile out so every dot stays visible
 if(!star){const g={};N.forEach(n=>(g[n.goal.toArray().map(v=>v.toFixed(2))]??=[]).push(n));
  Object.values(g).forEach(a=>{if(a.length<2)return;a.sort((p,q)=>q.rTo-p.rTo);const R=.085*Math.cbrt(a.length)+.02;a.forEach((n,k)=>{const y=1-2*(k+.5)/a.length,q=Math.sqrt(1-y*y),t=k*2.39996;n.goal.add(V(q*Math.cos(t)*R,y*R,q*Math.sin(t)*R))})})}
 // frame
 frame.traverse(o=>{o.geometry?.dispose();o.material?.dispose()});frame.clear();axisLabels=[];
 const lo=d=>SEL[d]?-1:0,hi=d=>SEL[d]?1:0;
 if(!star){const [x0,x1,y0,y1,z0,z1]=[lo('x'),hi('x'),lo('y'),hi('y'),lo('z'),hi('z')],e=[],b=0xFAF1DB;
  if(SEL.x&&SEL.z)for(let i=0;i<=8;i++){const q=-1+i/4;e.push(V(q,y0,-1),V(q,y0,1),V(-1,y0,q),V(1,y0,q))}
  if(e.length)line(e,b,.13);
  if(on.length===3){const c=[];for(const x of[-1,1])for(const z of[-1,1])c.push(V(x,-1,z),V(x,1,z));for(const x of[-1,1])c.push(V(x,1,-1),V(x,1,1),V(-1,1,x),V(1,1,x));line(c,b,.2);line(N.flatMap(n=>[n.goal.clone(),V(n.goal.x,-1,n.goal.z)]),b,.12)}
  else if(SEL.x&&SEL.y||SEL.z&&SEL.y){const c=[];for(let i=0;i<=8;i++){const q=-1+i/4;if(SEL.x)c.push(V(q,-1,0),V(q,1,0),V(-1,q,0),V(1,q,0));else c.push(V(0,-1,q),V(0,1,q),V(0,q,-1),V(0,q,1))}line(c,b,.13)}
  const put=(d,a,z,p,q)=>{line([a,z],AX[d],1);const A=axis(SEL[d]);axisLabels.push([A[1],p,AX[d]],[A[2],q,AX[d]])};
  if(SEL.x)put('x',V(x0,y0,z1),V(x1,y0,z1),V(-.85,y0-.1,z1+.22),V(.85,y0-.1,z1+.22));
  if(SEL.y)put('y',V(x0,y0,z0),V(x0,y1,z0),V(x0-.12,-.86,z0),V(x0-.12,1.12,z0));
  if(SEL.z)put('z',V(x1,y0,z0),V(x1,y0,z1),V(x1+.24,y0-.08,-.85),V(x1+.24,y0-.08,.7))}
 camGoal=star?V(0,.7,5):on.length===3?V(2.6,1.7,4.1):SEL.x&&SEL.y?V(.5,.35,5):SEL.x&&SEL.z?V(1.6,3,3.8):SEL.z&&SEL.y?V(5,.35,.5):SEL.z?V(4.6,1.6,1.4):V(.6,.9,5);
 camGoal.multiplyScalar(zoomFor(star));if(still){N.forEach(n=>n.pos.copy(n.goal))}
 // copy + legend
 const vw=VIEWS.find(v=>v[0]===mode);$('h').textContent=vw?vw[1]:'Your view';
 $('blurb').textContent=vw?vw[2]:SLOTS.filter(d=>SEL[d]).map(d=>({x:'Across',y:'Up',z:'Depth',c:'Colour',s:'Size'})[d]+': '+axis(SEL[d])[1]+' to '+axis(SEL[d])[2]).join('. ')+'.';
 document.querySelectorAll('#views button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===mode));
 const sz=SEL.s?axis(SEL.s):null;
 $('key').innerHTML=(SEL.c?`<span>${axis(SEL.c)[1]}<i class=ramp></i>${axis(SEL.c)[2]}</span>`:Object.entries(ERA).map(([k,c])=>`<span><i style="background:${c}"></i>${k}</span>`).join(''))+`<span>Bigger = ${sz?sz[2]:'better score'}</span>`;
 size()}
// pull back so the scene fits the space above the control bar
const zoomFor=star=>{const L=Math.max(300,innerHeight-$('bar').offsetHeight),f=innerHeight/L*(star?.9:1.1);return Math.max(1,f,Math.min(2.1,f*(star?1.05:1.2)/(innerWidth/L)))};
function size(){const w=innerWidth,h=innerHeight,b=$('bar').offsetHeight;if(w===W&&h===H&&b===barH)return;W=w;H=h;barH=b;const L=H-barH;
 rnd.setSize(W,H);cam.aspect=W/H;cam.setViewOffset(W,H,W>900?-W*.05:0,barH/2+(W>900?0:-40),W,H);cam.updateProjectionMatrix();
 const q=devicePixelRatio||1;$('lab').width=W*q;$('lab').height=H*q;$('lab').getContext('2d').setTransform(q,0,0,q,0,0);
 $('land').style.height=L+'px';const k=Math.min(1,L/760)*(W>900?.8:.6);drawLand($('land'),W*1.3,L,W*.72,L-150*k,120*k,k,.0011)}

// pointer: nearest dot on screen, so small dots are easy to hit and touch works
const el=rnd.domElement,pick=e=>{let b=null,d=26;N.forEach(n=>{const q=Math.hypot(n.X-e.clientX,n.Y-e.clientY)-n.R*.6;if(q<d&&(q<8||e.pointerType==='touch'||q<14)){d=q;b=n}});return b};
const meter=(k,p)=>{const a=axis(k);return`<div class=mt><span>${a[1]}</span><u style="--p:${p*100}%"></u><span>${a[2]}</span></div>`};
let down=null;
el.addEventListener('pointerdown',e=>{down=[e.clientX,e.clientY];camGoal=null;idle=performance.now();$('gl').classList.add('drag')});
addEventListener('pointerup',()=>$('gl').classList.remove('drag'));
el.addEventListener('wheel',()=>{camGoal=null;idle=performance.now()},{passive:true});
el.addEventListener('pointermove',e=>{if(e.pointerType==='touch'||e.buttons)return tipFor(null);tipFor(pick(e))});
el.addEventListener('pointerleave',()=>tipFor(null));
el.addEventListener('click',e=>{if(down&&Math.hypot(e.clientX-down[0],e.clientY-down[1])>6)return;const n=pick(e);n?open(n):close()});
function tipFor(n){if(n===hot)return;hot=n;$('gl').classList.toggle('hit',!!n);$('tip').style.display=n?'block':'none';if(!n)return;
 const ds=SLOTS.filter(d=>SEL[d]&&SEL[d]!=='drill');$('tip').innerHTML=`<b>${n.name}</b> <em>${n.drill.toFixed(1)}</em><br>${n.era}`+ds.map(d=>meter(SEL[d],n.c[SEL[d]])).join('')}
function open(n){sel=n;tipFor(null);const s=n.scores;
 $('body').innerHTML=`<h2>${n.name} <em>${n.drill.toFixed(1)}</em></h2><p>${n.era}</p><h3>What it is</h3><p>${n.desc.what}</p><h3>Most similar</h3><div class=rel>${rel[n.i].slice(0,5).map(r=>`<button data-i=${r[1]}>${N[r[1]].name}</button>`).join('')}</div><h3>Design</h3>${AXES.filter(a=>a[0]!=='drill').map(a=>meter(a[0],n.c[a[0]])).join('')}<h3>What a pilot would look like</h3><ul>${n.desc.pilot.map(p=>`<li>${p}</li>`).join('')}</ul><h3>Scores</h3>${[['Quality',s.potential],['Syntropy',s.syntropy.toFixed(2)],['PMF reach',s.pmf_reach.toFixed(2)],['Distribution',s.distribution.toFixed(2)],['Drill',s.drill.toFixed(1)]].map(a=>`<div class=sc><span>${a[0]}</span><b>${a[1]}</b></div>`).join('')}`;
 $('card').classList.add('open');$('card').scrollTop=0}
function close(){sel=null;$('card').classList.remove('open')}
$('close').onclick=close;addEventListener('keydown',e=>e.key==='Escape'&&close());
$('body').onclick=e=>{const b=e.target.closest('button[data-i]');if(b)open(N[b.dataset.i])};

const ctx=$('lab').getContext('2d'),tmp=V(0,0,0),proj=p=>{tmp.copy(p).project(cam);return[(tmp.x+1)*W/2,(1-tmp.y)*H/2,tmp.z]};
let last=performance.now();
function tick(now){const dt=Math.min(.05,(now-last)/1000);last=now;const f=hot||sel,ease=still?1:1-Math.exp(-dt*4.2);
 if(camGoal){if(still){cam.position.copy(camGoal);camGoal=null}else{const r=cam.position.length()+(camGoal.length()-cam.position.length())*ease*.7;cam.position.lerp(camGoal,ease*.7).setLength(r);if(cam.position.distanceTo(camGoal)<.03)camGoal=null}}
 ctr.autoRotate=!still&&!camGoal&&!hot&&!sel&&now-idle>5000;ctr.update();cam.updateMatrixWorld();
 const near=f?new Set([f,...rel[f.i].map(r=>N[r[1]])]):null,scale=H/(2*Math.tan(cam.fov*Math.PI/360));
 N.forEach(n=>{if(n.delay>0)n.delay-=dt;else n.pos.lerp(n.goal,ease);n.r+=(n.rTo*(n===f?1.35:1)-n.r)*ease;n.dim+=((near&&!near.has(n)?1:0)-n.dim)*(still?1:Math.min(1,dt*10));
  n.mesh.position.copy(n.pos);if(!still)n.mesh.position.y+=Math.sin(now/1500+n.i*1.7)*.012;n.mesh.scale.setScalar(n.r);const u=n.mesh.material.uniforms;u.c.value=n.col;u.dim.value=n.dim;
  [n.X,n.Y]=proj(n.mesh.position);n.R=n.r*scale/cam.position.distanceTo(n.pos)});
 const base=D3.some(d=>SEL[d])?.1:.42;
 edges.forEach(([i,j],k)=>{const a=N[i],b=N[j],on=f&&(a===f||b===f),o=on?1:f?base*.35:base;a.mesh.position.toArray(lp,k*6);b.mesh.position.toArray(lp,k*6+3);for(let q=0;q<2;q++)lc.set([.98,.945,.86,o],k*8+q*4)});
 lg.attributes.position.needsUpdate=lg.attributes.color.needsUpdate=true;
 rnd.render(scene,cam);if(!still)$('land').style.transform=`translateX(${(-Math.sin(ctr.getAzimuthalAngle())*12).toFixed(2)}vw)`;
 // labels
 ctx.clearRect(0,0,W,H);ctx.textBaseline='middle';const used=[],free=(x,y,w,h)=>!used.some(u=>x<u[0]+u[2]&&x+w>u[0]&&y<u[1]+u[3]&&y+h>u[1]);
 const T=$('title').getBoundingClientRect();used.push([T.left,T.top,T.width,T.height],[0,H-barH-4,W,barH+4]);
 const text=(s,x,y,c,bg)=>{const w=ctx.measureText(s).width+12;if(bg){ctx.fillStyle=bg;ctx.fillRect(x,y-11,w,22)}ctx.fillStyle=c;ctx.fillText(s,x+6,y+1)};
 ctx.font='600 17px Sebenta, Besley, Georgia, serif';axisLabels.forEach(([s,p,c])=>{const [X,Y,z]=proj(p),w=ctx.measureText(s).width+12;if(z>1)return;const L=Math.max(6,Math.min(W-w-6,X-w/2));used.push([L,Y-11,w,22]);text(s,L,Y,c,'rgba(38,17,3,.8)')});
 ctx.font='500 14px Sebenta, Besley, Georgia, serif';
 const want=near?[...near]:W>900?N.slice(0,14):N.slice(0,6);let shown=0;
 for(const n of want){if(!near&&shown>=6)break;if(n===hot)continue;const w=ctx.measureText(n.name).width+12;let x=n.X+n.R+3;if(x+w>W-6)x=n.X-n.R-3-w;if(!free(x,n.Y-11,w,22))continue;used.push([x,n.Y-11,w,22]);shown++;text(n.name,x,n.Y,n===sel?'#261103':'#FAF1DB',n===sel?'#F5D6C2':'rgba(38,17,3,.72)')}
 if(hot){const t=$('tip'),w=t.offsetWidth,h=t.offsetHeight;let x=hot.X+hot.R+14,y=hot.Y-h/2;if(x+w>W-8)x=hot.X-hot.R-14-w;t.style.left=Math.max(8,x)+'px';t.style.top=Math.max(8,Math.min(H-h-8,y))+'px'}
 requestAnimationFrame(tick)}
apply();cam.position.copy(camGoal).multiplyScalar(still?1:1.5);addEventListener('resize',size);document.fonts.ready.then(()=>{barH=-1;size()});
requestAnimationFrame(tick);
"""

SOCIAL=B.social("/compare","Compare 50 ways to fund what matters","Plot 50 funding mechanisms in up to five dimensions: local or global, gift or commodified, human or agent-run, and more.")
html=f"""<!doctype html><html lang=en><head><meta charset=utf-8><title>Compare dimensions \u2014 Love.fund design space explorer</title>
<meta name=viewport content="width=device-width, initial-scale=1">
{B.HEAD}
{SOCIAL}
<style>{B.CSS}{CSS}</style></head><body>
<canvas id=land aria-hidden=true></canvas><div id=gl role=img aria-label="3D map of 50 funding mechanisms. The ranked list page has the same data as a table."></div><canvas id=lab aria-hidden=true></canvas>
<header>{B.LOCKUP}<a class=btn href="paths.html">\u2190 Ranked list</a></header>
<div id=title><h1 id=h></h1><p id=blurb></p></div>
<div id=bar><div id=views></div><button id=toggle aria-expanded=false>Choose dimensions</button>
<div id=dims><label style="--k:var(--x)"><span><i style="display:inline-block"></i> Across</span><select id=selx></select></label><label style="--k:var(--y)"><span><i style="display:inline-block"></i> Up</span><select id=sely></select></label><label style="--k:var(--z)"><span><i style="display:inline-block"></i> Depth</span><select id=selz></select></label><label>Colour<select id=selc></select></label><label>Size<select id=sels></select></label></div>
<div id=key style="margin:10px 0 0"></div></div>
<div id=tip></div><aside id=card><button id=close aria-label="Close details">\u00d7</button><div id=body></div></aside>
<div id=nogl>This view needs WebGL, which your browser has turned off. The ranked list has the same data.</div>
<script type="importmap">{{"imports":{{"three":"https://unpkg.com/three@0.160.0/build/three.module.js","three/addons/":"https://unpkg.com/three@0.160.0/examples/jsm/"}}}}</script>
<script type="module">
const PTS={json.dumps(pts)};
const AXES={json.dumps(AXES)};
const VIEWS={json.dumps(VIEWS)};
{hero.SHARED_JS}{JS}</script>
</body></html>"""
open(os.path.join(HERE,"space3d.html"),"w").write(html)
print("wrote space3d.html")
