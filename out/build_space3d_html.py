#!/usr/bin/env python3
"""3D/4D/5D WebGL viz: map any of 10 dims to X,Y,Z,Color,Size. Orbit + hover."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import assembly_space as A
import brand as B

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
{B.HEAD}
<style>{B.CSS}
body{{font-size:15px;line-height:1.4;overflow:hidden}}
#ui{{position:fixed;top:0;left:0;right:0;z-index:10;display:flex;gap:10px 16px;align-items:center;flex-wrap:wrap;padding:12px 18px;background:var(--beige);border-bottom:4px double var(--brown)}}
#ui .grp{{display:flex;align-items:center;gap:7px}}
#ui .grp label{{font-family:var(--display);font-weight:900;font-size:11px;text-transform:uppercase}}
#ui .grp label::before{{content:"";display:inline-block;width:10px;height:10px;margin-right:5px;background:var(--k)}}
select{{padding:5px 7px;font-size:14px;max-width:230px}}
input[type=checkbox]{{accent-color:var(--orange)}}
.ax-x{{--k:var(--orange)}} .ax-y{{--k:var(--moss)}} .ax-z{{--k:var(--ballpoint)}}
.ax-c{{--k:var(--brass)}} .ax-s{{--k:var(--carbon)}}
a.nav{{font-size:15px;text-underline-offset:4px}} a.nav:hover{{color:var(--orange)}}
#tip{{position:fixed;pointer-events:none;background:var(--beige);border:3px double var(--brown);padding:10px 14px;font-size:14px;display:none;z-index:20;max-width:270px}}
#tip b{{font-weight:600;font-size:16px}} #tip .d{{color:var(--orange);font-weight:700;font-size:16px}}
#hint,#legend{{position:fixed;bottom:14px;font-size:13px;z-index:10}}
#hint{{left:18px}} #legend{{right:18px;text-align:right;max-width:560px}}
#dimtag{{font-size:16px;font-weight:500}}
canvas{{display:block}}
@media(max-width:900px){{#hint{{display:none}}#legend{{left:18px;text-align:left}}}}
</style></head><body>
<div id=ui>
 {B.LOGOMARK}
 <a class=nav href="paths.html">\u2190 list</a>
 <div class="grp ax-x"><label>X</label><select id=selx></select></div>
 <div class="grp ax-y"><label>Y</label><select id=sely></select></div>
 <div class="grp ax-z"><label>Z</label><select id=selz></select></div>
 <div class="grp ax-c"><label>Color (4th)</label><select id=selc></select></div>
 <div class="grp ax-s"><label>Size (5th)</label><select id=sels></select></div>
 <label><input type=checkbox id=onlytop> only top-5</label>
</div>
<div id=tip></div>
<div id=hint>drag = orbit \u00b7 scroll = zoom \u00b7 right-drag = pan \u00b7 hover a point for detail</div>
<div id=legend><span id=dimtag>pick a dimension to begin</span><br>assign X→Y→Z builds line→plane→cube; +color=4D, +size=5D. Brown cage = top-5.</div>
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

const scene=new THREE.Scene();scene.background=new THREE.Color(0xfaf1db);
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
  if(SEL.x){{const l=axisLine([0,0,0],[S,0,0],0xc9481d);scene.add(l);frame.push(l);}}
  if(SEL.y){{const l=axisLine([0,0,0],[0,S,0],0x6a9318);scene.add(l);frame.push(l);}}
  if(SEL.z){{const l=axisLine([0,0,0],[0,0,S],0x227498);scene.add(l);frame.push(l);}}
  if(SEL.x&&SEL.y&&SEL.z){{const c=new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(S,S,S).translate(.5,.5,.5)),new THREE.LineBasicMaterial({{color:0xb8a88f}}));scene.add(c);frame.push(c);}}
}}

// axis end labels as sprites
function label(text,pos,col){{const cv=document.createElement('canvas');cv.width=384;cv.height=64;const x=cv.getContext('2d');x.fillStyle=col;x.font='600 28px Sebenta, Besley, Georgia, serif';x.fillText(text,6,40);const tx=new THREE.CanvasTexture(cv);tx.colorSpace=THREE.SRGBColorSpace;const sp=new THREE.Sprite(new THREE.SpriteMaterial({{map:tx,transparent:true}}));sp.position.set(...pos);sp.scale.set(0.75,0.125,1);sp.center.set(1/3,0.5);sp.userData.islabel=true;scene.add(sp);return sp;}}
let labels=[];
function setLabels(){{labels.forEach(l=>scene.remove(l));labels=[];
  const ax=k=>AXES.find(a=>a[0]===k);
  if(SEL.x){{labels.push(label(ax(SEL.x)[2],[S+.05,0,0],'#c9481d'));labels.push(label(ax(SEL.x)[1],[-.35,0,0],'#c9481d'));}}
  if(SEL.y){{labels.push(label(ax(SEL.y)[2],[0,S+.05,0],'#6a9318'));labels.push(label(ax(SEL.y)[1],[0,-.1,0],'#6a9318'));}}
  if(SEL.z){{labels.push(label(ax(SEL.z)[2],[0,0,S+.05],'#227498'));labels.push(label(ax(SEL.z)[1],[0,0,-.35],'#227498'));}}
}}

// color ramp for 4th dim: light orange (low) -> Stamp Orange -> Cassette Brown (high)
const RAMP=[0xf0b496,0xc9481d,0x261103].map(h=>new THREE.Color(h));
function ramp(t){{return t<.5?RAMP[0].clone().lerp(RAMP[1],t*2):RAMP[1].clone().lerp(RAMP[2],t*2-1);}}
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
    const col=SEL.c?ramp(p.c[SEL.c]):new THREE.Color(0xc9481d);
    const mat=new THREE.MeshStandardMaterial({{color:col,emissive:col.clone().multiplyScalar(0.25),roughness:.5}});
    const mesh=new THREE.Mesh(geo,mat);mesh.position.set(cx,cy,cz);mesh.userData.p=p;scene.add(mesh);
    if(p.top){{const ring=new THREE.Mesh(new THREE.SphereGeometry(r*1.35,16,16),new THREE.MeshBasicMaterial({{color:0x261103,wireframe:true,transparent:true,opacity:.5}}));mesh.add(ring);}}
    dots.push({{mesh,p}});
  }});
}}
rebuild();
// axis labels are drawn to canvas, so redraw once the web font is in
document.fonts.load("600 28px Besley").then(setLabels);

// hover
const ray=new THREE.Raycaster();const mouse=new THREE.Vector2();const tip=document.getElementById('tip');
addEventListener('pointermove',e=>{{mouse.x=(e.clientX/innerWidth)*2-1;mouse.y=-(e.clientY/innerHeight)*2+1;
  ray.setFromCamera(mouse,cam);const hits=ray.intersectObjects(dots.map(d=>d.mesh));
  if(hits.length){{const p=hits[0].object.userData.p;tip.style.display='block';tip.style.left=(e.clientX+14)+'px';tip.style.top=(e.clientY+14)+'px';
    tip.innerHTML=`<b>${{p.top?'\u2605 ':''}}${{p.name}}</b> <span class=d>${{p.drill.toFixed(1)}}</span><br><span>${{p.era}}</span><br>`+
      ['x','y','z','c','s'].filter(d=>SEL[d]).map(d=>{{const a=AXES.find(z=>z[0]===SEL[d]);return `${{a[1]}}↔${{a[2]}}: ${{p.c[SEL[d]]<0.5?a[1]:a[2]}}`;}}).join('<br>');
  }}else tip.style.display='none';}});
addEventListener('resize',()=>{{cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();rnd.setSize(innerWidth,innerHeight);}});
(function loop(){{requestAnimationFrame(loop);ctr.update();labels.forEach(l=>l.quaternion.copy(cam.quaternion));rnd.render(scene,cam);}})();
</script>
</body></html>"""
open(os.path.join(HERE,"space3d.html"),"w").write(html)
print("wrote space3d.html")
