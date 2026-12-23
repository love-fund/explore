#!/usr/bin/env python3
"""3D/4D/5D WebGL viz: map any of 10 dims to X,Y,Z,Color,Size. Orbit + hover."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import assembly_space as A

HERE=os.path.dirname(os.path.abspath(__file__))
AXMAPS=json.load(open(os.path.join(HERE,"axmaps.json")))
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
TOP5={"Stokvels","Gift Circles","Community Currencies","Mutual Aid Networks","Zakat"}
maxd=max(m["scores"]["drill"] for m in ms)
pts=[]
for m in ms:
    c=coords(m["g"],m["era"]); c["drill"]=round(m["scores"]["drill"]/maxd,3)
    pts.append({"name":m["name"],"era":m["era"],"drill":m["scores"]["drill"],
                "top":m["name"] in TOP5,"c":c,
                "genome":m["g"],"scores":m["scores"]})

html=f"""<!doctype html><html><head><meta charset=utf-8><title>Compare dimensions</title>
<meta name=viewport content="width=device-width, initial-scale=1">
<style>
body{{margin:0;background:#07090d;color:#e7ecf2;font:14px/1.5 -apple-system,Segoe UI,Roboto,sans-serif;overflow:hidden}}
#ui{{position:fixed;top:0;left:0;right:0;z-index:10;display:flex;gap:10px;align-items:center;flex-wrap:wrap;padding:10px 14px;background:linear-gradient(#07090dee,#07090d99);backdrop-filter:blur(4px)}}
#ui .grp{{display:flex;align-items:center;gap:5px}}
#ui label{{color:#8b97a6;font-size:11px;text-transform:uppercase;letter-spacing:.04em}}
select{{background:#11161d;color:#e7ecf2;border:1px solid #1b212b;border-radius:7px;padding:5px 7px;font-size:12.5px;cursor:pointer}}
.ax-x label{{color:#ff6b6b}} .ax-y label{{color:#51cf66}} .ax-z label{{color:#5c9bff}}
.ax-c label{{color:#ffd43b}} .ax-s label{{color:#cc5de8}}
a.nav{{color:#2fc493;font-size:12px;text-decoration:none}}
#tip{{position:fixed;pointer-events:none;background:#11161dee;border:1px solid #2fc493;border-radius:8px;padding:8px 11px;font-size:12px;display:none;z-index:20;max-width:240px}}
#tip b{{color:#2fc493}} #tip .d{{color:#8fe3bd;font-weight:700}}
#hint{{position:fixed;bottom:10px;left:14px;color:#5c6672;font-size:11px;z-index:10}}
#legend{{position:fixed;bottom:10px;right:14px;color:#8b97a6;font-size:11px;z-index:10;text-align:right}}
canvas{{display:block}}
</style></head><body>
<div id=ui>
 <a class=nav href="paths.html">\u2190 list</a>
 <div class="grp ax-x"><label>X</label><select id=selx></select></div>
 <div class="grp ax-y"><label>Y</label><select id=sely></select></div>
 <div class="grp ax-z"><label>Z</label><select id=selz></select></div>
 <div class="grp ax-c"><label>Color (4th)</label><select id=selc></select></div>
 <div class="grp ax-s"><label>Size (5th)</label><select id=sels></select></div>
 <label style="color:#8b97a6"><input type=checkbox id=onlytop> only top-5</label>
</div>
<div id=tip></div>
<div id=hint>drag = orbit \u00b7 scroll = zoom \u00b7 right-drag = pan \u00b7 hover a point for detail</div>
<div id=legend><span id=dimtag style="color:#2fc493">pick a dimension to begin</span><br>assign X→Y→Z builds line→plane→cube; +color=4D, +size=5D. White ring = top-5.</div>
<script type="importmap">{{"imports":{{"three":"https://unpkg.com/three@0.160.0/build/three.module.js","three/addons/":"https://unpkg.com/three@0.160.0/examples/jsm/"}}}}</script>
<script type="module">
import * as THREE from 'three';
import {{OrbitControls}} from 'three/addons/controls/OrbitControls.js';
const PTS={json.dumps(pts)};
const AXES={json.dumps(AXES)};
// START EMPTY. As you assign dimensions, the viz builds up: 1 dim=line, 2=plane, 3=cube, 4=color, 5=size.
const SEL={{x:'',y:'',z:'',c:'',s:''}};
['x','y','z','c','s'].forEach(d=>{{const el=document.getElementById('sel'+d);
  el.innerHTML='<option value="">\u2014 none \u2014</option>';
  AXES.forEach(([k,lo,hi])=>el.innerHTML+=`<option value=${{k}}>${{lo}} \u2192 ${{hi}}</option>`);
  el.value='';el.onchange=()=>{{SEL[d]=el.value;rebuild();}};}});
function dimCount(){{return ['x','y','z','c','s'].filter(d=>SEL[d]).length;}}
document.getElementById('onlytop').onchange=rebuild;

const scene=new THREE.Scene();scene.background=new THREE.Color(0x07090d);
const cam=new THREE.PerspectiveCamera(55,innerWidth/innerHeight,0.1,100);
cam.position.set(2.4,2.1,2.8);
const rnd=new THREE.WebGLRenderer({{antialias:true}});rnd.setPixelRatio(devicePixelRatio);rnd.setSize(innerWidth,innerHeight);document.body.appendChild(rnd.domElement);
const ctr=new OrbitControls(cam,rnd.domElement);ctr.enableDamping=true;ctr.target.set(0.5,0.5,0.5);
scene.add(new THREE.AmbientLight(0xffffff,0.8));const dl=new THREE.DirectionalLight(0xffffff,0.6);dl.position.set(3,5,2);scene.add(dl);

// bounding cube + axis lines colored
const S=1;
function axisLine(a,b,col){{const g=new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(...a),new THREE.Vector3(...b)]);return new THREE.Line(g,new THREE.LineBasicMaterial({{color:col}}));}}
let frame=[];
function setFrame(){{
  frame.forEach(o=>scene.remove(o));frame=[];
  // only draw the axis for an assigned spatial dim; 1->line, 2->plane(L shape), 3->cube
  if(SEL.x){{const l=axisLine([0,0,0],[S,0,0],0xff6b6b);scene.add(l);frame.push(l);}}
  if(SEL.y){{const l=axisLine([0,0,0],[0,S,0],0x51cf66);scene.add(l);frame.push(l);}}
  if(SEL.z){{const l=axisLine([0,0,0],[0,0,S],0x5c9bff);scene.add(l);frame.push(l);}}
  if(SEL.x&&SEL.y&&SEL.z){{const c=new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(S,S,S).translate(.5,.5,.5)),new THREE.LineBasicMaterial({{color:0x1b212b}}));scene.add(c);frame.push(c);}}
}}

// axis end labels as sprites
function label(text,pos,col){{const cv=document.createElement('canvas');cv.width=256;cv.height=64;const x=cv.getContext('2d');x.fillStyle=col;x.font='bold 30px sans-serif';x.fillText(text,6,40);const tx=new THREE.CanvasTexture(cv);const sp=new THREE.Sprite(new THREE.SpriteMaterial({{map:tx,transparent:true}}));sp.position.set(...pos);sp.scale.set(0.5,0.125,1);sp.userData.islabel=true;scene.add(sp);return sp;}}
let labels=[];
function setLabels(){{labels.forEach(l=>scene.remove(l));labels=[];
  const ax=k=>AXES.find(a=>a[0]===k);
  if(SEL.x){{labels.push(label(ax(SEL.x)[2],[S+.05,0,0],'#ff6b6b'));labels.push(label(ax(SEL.x)[1],[-.35,0,0],'#ff6b6b'));}}
  if(SEL.y){{labels.push(label(ax(SEL.y)[2],[0,S+.05,0],'#51cf66'));labels.push(label(ax(SEL.y)[1],[0,-.1,0],'#51cf66'));}}
  if(SEL.z){{labels.push(label(ax(SEL.z)[2],[0,0,S+.05],'#5c9bff'));labels.push(label(ax(SEL.z)[1],[0,0,-.35],'#5c9bff'));}}
}}

// color ramp for 4th dim (dim low -> bright)
function ramp(t){{const r=Math.round(40+t*(80-40)),g=Math.round(60+t*(230-60)),b=Math.round(90+t*(150-90));return new THREE.Color(`rgb(${{r}},${{g}},${{b}})`);}}
let dots=[];
function rebuild(){{
  dots.forEach(d=>scene.remove(d.mesh));dots=[];
  setFrame(); setLabels();
  const nd=dimCount();
  document.getElementById('dimtag').textContent = nd===0 ? 'pick a dimension to begin' : (nd+'D \u2014 '+['x','y','z','c','s'].filter(d=>SEL[d]).map(d=>({{x:'X',y:'Y',z:'Z',c:'color',s:'size'}}[d]+'='+(AXES.find(a=>a[0]===SEL[d])[1]+'\u2194'+AXES.find(a=>a[0]===SEL[d])[2]))).join(', '));
  if(nd===0){{ctr.target.set(0.5,0,0.5);return;}} // empty
  const onlytop=document.getElementById('onlytop').checked;
  PTS.forEach(p=>{{
    if(onlytop && !p.top) return;
    // unassigned position dims collapse to center-line so lower-D reads cleanly
    const cx=SEL.x?p.c[SEL.x]:0.5, cy=SEL.y?p.c[SEL.y]:0, cz=SEL.z?p.c[SEL.z]:0.5;
    const sizeV=SEL.s?p.c[SEL.s]:0.5, r=0.018+sizeV*0.055;
    const geo=new THREE.SphereGeometry(r,20,20);
    const col=SEL.c?ramp(p.c[SEL.c]):new THREE.Color(0x2fc493);
    const mat=new THREE.MeshStandardMaterial({{color:col,emissive:col.clone().multiplyScalar(0.25),roughness:.5}});
    const mesh=new THREE.Mesh(geo,mat);mesh.position.set(cx,cy,cz);mesh.userData.p=p;scene.add(mesh);
    if(p.top){{const ring=new THREE.Mesh(new THREE.SphereGeometry(r*1.35,16,16),new THREE.MeshBasicMaterial({{color:0xffffff,wireframe:true,transparent:true,opacity:.5}}));mesh.add(ring);}}
    dots.push({{mesh,p}});
  }});
}}
rebuild();

// hover
const ray=new THREE.Raycaster();const mouse=new THREE.Vector2();const tip=document.getElementById('tip');
addEventListener('pointermove',e=>{{mouse.x=(e.clientX/innerWidth)*2-1;mouse.y=-(e.clientY/innerHeight)*2+1;
  ray.setFromCamera(mouse,cam);const hits=ray.intersectObjects(dots.map(d=>d.mesh));
  if(hits.length){{const p=hits[0].object.userData.p;tip.style.display='block';tip.style.left=(e.clientX+14)+'px';tip.style.top=(e.clientY+14)+'px';
    tip.innerHTML=`<b>${{p.top?'\u2605 ':''}}${{p.name}}</b> <span class=d>${{p.drill.toFixed(1)}}</span><br><span style=color:#8b97a6>${{p.era}}</span><br>`+
      ['x','y','z','c','s'].filter(d=>SEL[d]).map(d=>{{const a=AXES.find(z=>z[0]===SEL[d]);return `${{a[1]}}↔${{a[2]}}: ${{p.c[SEL[d]]<0.5?a[1]:a[2]}}`;}}).join('<br>');
  }}else tip.style.display='none';}});
addEventListener('resize',()=>{{cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();rnd.setSize(innerWidth,innerHeight);}});
(function loop(){{requestAnimationFrame(loop);ctr.update();labels.forEach(l=>l.quaternion.copy(cam.quaternion));rnd.render(scene,cam);}})();
</script>
</body></html>"""
open(os.path.join(HERE,"space3d.html"),"w").write(html)
print("wrote space3d.html")
