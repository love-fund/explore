#!/usr/bin/env python3
"""Render og.png, the 1200x630 social card. Needs Chrome (set CHROME to override the path).

The bottom strip is the live ranking: one cell per mechanism, coloured with the same
heat ramp as the table. The collage is procedural terrain, ordered-dithered in brand colours.
"""
import json, os, subprocess, sys, tempfile
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import assembly_space as A
import brand as B

CHROME=os.environ.get("CHROME","/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
drill=[m["scores"]["drill"] for m in A.ranked()]

html="""<!doctype html><meta charset=utf-8>"""+B.HEAD+"<style>"+B.CSS+"""
body{width:1200px;height:630px;overflow:hidden;position:relative}
#left{position:absolute;left:0;top:0;width:650px;height:540px;padding:44px 0 0 52px}
.lockup{height:42px}
h1{font-size:82px;line-height:1.02;letter-spacing:-.035em;font-weight:500;margin:54px 0 0;isolation:isolate}
.hl{position:relative;white-space:nowrap;color:var(--orange)}
.hl::before{content:"";position:absolute;z-index:-1;inset:.16em -.12em .04em;background:var(--blush);clip-path:polygon(1% 6%,99% 0,100% 88%,96% 100%,2% 95%,0 40%)}
.hand{position:absolute;left:58px;top:462px;font:34px/1 var(--hand);color:var(--ballpoint);transform:rotate(-3deg)}
canvas{position:absolute;display:block}
#pen{position:absolute;left:650px;top:0}
#strip{position:absolute;left:0;right:0;bottom:0;height:90px;display:flex;border-top:5px double var(--brown);background:var(--beige)}
#strip i{flex:1;border-left:1px solid var(--brown)} #strip i:first-child{border:0}
</style><body>
<div id=left>"""+B.LOCKUP+"""<h1>50 ways to<br>fund what<br><span class=hl>matters.</span></h1></div>
<div class=hand>ranked by what you care about</div>
<canvas id=a></canvas><canvas id=b></canvas><canvas id=c></canvas>
<svg id=pen width=550 height=540 fill=none stroke="#E2F0DB" stroke-width=9 stroke-linecap=round><path d="M-6 300C90 190 210 180 214 262S70 372 96 268 300 130 372 214 268 372 262 270 420 120 560 176"/></svg>
<div id=strip></div>
<script>
const D="""+json.dumps(drill)+""";
"""+B.HEAT_JS+"""
const lo=Math.min(...D),hi=Math.max(...D);
strip.innerHTML=D.map(d=>`<i style="background:${heat((d-lo)/(hi-lo)).bg}"></i>`).join('');
const M=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5];
function hash(x,y){const s=Math.sin(x*127.1+y*311.7)*43758.5453;return s-Math.floor(s)}
function noise(x,y){const i=Math.floor(x),j=Math.floor(y),f=x-i,g=y-j,u=f*f*(3-2*f),v=g*g*(3-2*g);
 return (hash(i,j)*(1-u)+hash(i+1,j)*u)*(1-v)+(hash(i,j+1)*(1-u)+hash(i+1,j+1)*u)*v}
const fbm=(x,y)=>noise(x,y)*.55+noise(x*2.1,y*2.1)*.28+noise(x*4.3,y*4.3)*.17;
function tile(id,x,y,w,h,ink,paper,tone){const c=document.getElementById(id),p=3;c.width=w/p;c.height=h/p;
 c.style.cssText=`left:${x}px;top:${y}px;width:${w}px;height:${h}px;image-rendering:pixelated`;
 const g=c.getContext('2d');for(let j=0;j<c.height;j++)for(let i=0;i<c.width;i++){
 g.fillStyle=tone(i/c.width,j/c.height)>(M[(j%4)*4+i%4]+.5)/16?paper:ink;g.fillRect(i,j,1,1)}}
// rolling hills under a low sun
function hills(u,v){let t=.92-v*.35;const d=Math.hypot((u-.7)*1.525,v-.27);if(d<.2)t=.04+d*1.1;
 for(let k=0;k<5;k++){const r=.36+k*.13+(fbm(u*(2.2+k*.5)+k*9,k*3.7)-.5)*.34;if(v>r)t=.78-k*.13-(v-r)*1.5+(fbm(u*14,v*22+k)-.5)*.35}return t}
// contour map: the design space as a landscape
function contour(u,v){const f=fbm(u*3+4,v*2+8)*9;const e=Math.abs(f-Math.round(f));return e<.09?0:.62+(f/9-.5)*.9}
// stacked coins, after the logomark
function coins(u,v){const x=u*3%1,y=v*2%1,d=Math.hypot(x-.5,y-.5);return d<.4?.95-x*.55-y*.35+(d>.33?-.25:0):.12}
tile('a',650,0,549,360,'#C9481D','#FAF1DB',hills);
tile('b',650,360,339,180,'#227498','#E2F0DB',contour);
tile('c',989,360,213,180,'#6A9318','#FAF1DB',coins);
</script>"""
with tempfile.TemporaryDirectory() as t:
    f=os.path.join(t,"og.html"); open(f,"w").write(html)
    subprocess.run([CHROME,"--headless=new","--disable-gpu","--hide-scrollbars","--user-data-dir="+os.path.join(t,"p"),
        "--window-size=1200,630","--virtual-time-budget=8000","--screenshot="+os.path.join(HERE,"og.png"),"file://"+f],
        check=True,timeout=45,stderr=subprocess.DEVNULL)
print("wrote og.png")
