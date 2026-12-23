#!/usr/bin/env python3
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import assembly_space as A
import brand as B

HERE=os.path.dirname(os.path.abspath(__file__))
paths=json.load(open(os.path.join(os.path.dirname(HERE),"data","top5_paths.json")))
ms=A.ranked()

NARR={
 "Stokvels":("Agentic Stokvel",
   "A rotating savings circle where payout order / match is set by an autonomous agent reading impact-attestations instead of a human treasurer. Trust comes from the existing circle; the agent removes coordination overhead and bias.",
   "Highest drill in the space. Warmest base (membership savings circle) + the most modern allocator. The agent IS the differentiator vs European solidarity hipsters.",
   ["One RegenHub savings pod (8-15 members) runs a full cycle agent-managed, zero treasurer disputes.",
    "Members earn attestations from event participation; agent uses them to order payouts \u2014 and members accept the ordering as fair.",
    "\u2265$5k circulates through one cycle; \u226570% of members opt into a second cycle (retention).",
    "A member can explain in one sentence why they trust the agent. If they can't, it failed."]),
 "Gift Circles":("Money Gift Circle",
   "A gift circle that circulates real money (not just in-kind) with impact-attestation as the give/receive signal. Keeps relational gift logic but makes it liquid and legible.",
   "Highest SYNTROPY of the five (0.94) \u2014 most regenerative. Simplest to explain to a normie (gift + money). Lowest crypto surface, so love.fund brand can front it cleanly.",
   ["A single gift round at an EthBoulder/RegenHub event moves real money between \u226520 people.",
    "No one games it into a payout farm \u2014 recipient spread stays wide (not one whale).",
    "A skeptic-normie participates and describes it as 'generous,' not 'crypto.'",
    "\u22651 recipient publicly says the money mattered \u2014 the story the brand needs."]),
 "Community Currencies":("Agent-Issued Local Credit",
   "A local circulating currency whose issuance is agent-run against impact-attestations \u2014 credit flows to those creating verified local value.",
   "Highest design QUALITY (74). The 'library-card' love.fund brand fits a local currency perfectly. Closest thing to a flywheel (credit recirculates = GMV compounds).",
   ["Credit is accepted at \u22653 Boulder vendors/events and actually gets spent, not hoarded.",
    "Velocity > 1: the average credit changes hands more than once in the pilot window (the flywheel signal).",
    "Agent issues credit against attestations with no obvious inflation / gaming blowup.",
    "GMV measured as total credit-denominated value transacted grows week over week."]),
 "Mutual Aid Networks":("Attested Mutual Aid Fund",
   "A mutual-aid network that moves money (not just goods) with attestation-based need/contribution signals.",
   "Perfect distribution (1.0) \u2014 rides existing mutual-aid membership, zero cold outreach. Benjamin's solidarity-squad thesis made concrete. Most directly 'solidarity economics mainstream.'",
   ["Reaches \u226530 real people entirely through existing mutual-aid membership \u2014 no cold outreach.",
    "\u22651 Boulder cause/org receives AND uses funds (off-platform validation = the thing pilots must prove).",
    "Sybil filter holds: contributions are from verified-unique humans, not farmed headcount.",
    "Organizers want to run round 2 without being asked."]),
 "Zakat":("Agentic Tithe",
   "An obligatory-giving pool (zakat-shaped) where an agent allocates to verified need via attestations.",
   "Strong syntropy + a culturally legible 'obligatory giving' frame that drives retention. Agent removes the committee bottleneck that historically kills these.",
   ["\u226510 RegenHub members commit to a recurring tithe and the agent allocates it without a committee meeting.",
    "Allocations to attested local causes are seen as fair by both givers and recipients.",
    "Retention is the win: the tithe recurs \u2265twice (the hardest run-time metric).",
    "Total tithed grows as members invite others \u2014 the obligatory frame spreads."]),
}

COLDOC={
 "qual":("QUALITY (0\u2013100)","Original design-quality score from owocki's 2026-07 capital-allocation genome. Cheap now \u2014 agents build anything \u2014 so it's weighted low in DRILL."),
 "synt":("SYNTROPY (0\u20131)","Does it build up the communities/institutions it depends on (regenerative), vs extract from them? Higher = more syntropic."),
 "pmf":("PMF-REACHABILITY (0\u20131)","Can a real Boulder human feel this solves a felt problem, soon? Rewards tangible/local/legible mechanisms; penalizes abstraction."),
 "dist":("DISTRIBUTION-FEASIBILITY (0\u20131)","Can it reach users WITHOUT cold outreach? Rides warm/membership networks = high. The binding constraint owocki flagged 3x."),
 "drill":("DRILL (0\u2013100)","Composite = quality^.6 \u00d7 syntropy^1.0 \u00d7 pmf^1.2 \u00d7 distribution^1.5. Distribution is the top-exponent multiplier: no distribution path \u21d2 ~0. 'Where to drill for oil' = +EV \u00d7 tractability."),
}

DESC=json.load(open(os.path.join(HERE,"descriptions.json")))
AXMAPS=json.load(open(os.path.join(HERE,"axmaps.json")))
def axcoord(ax,g,era=None):
    m=AXMAPS[ax]
    if m.get("eraKey"): return m["vals"].get(era,0.5)
    if m.get("composite"):
        xs=[s["vals"].get(g[s["key"]],0.5) for s in m["subs"]]; return sum(xs)/len(xs)
    return m["vals"].get(g[m["key"]],0.5)
SLIDERS=[("era","Old","New"),("local","Global","Local"),("gift","Commodified","Gift / non-monetary"),("relational","Algorithmic","Relational trust"),("agent","Human-run","Agent-run"),("perpetual","One-shot","Perpetual flow"),("retroactive","Proactive","Retroactive"),("attestation","No attestations","Impact-attestation"),("democratic","Technocratic","Democratic"),("returns","No return","Return-seeking"),("permissionless","Gated","Permissionless"),("profit","Non-profit","For-profit"),("complex","Simple","Complex")]

path_by_base={h["base"]:(i,h) for i,h in enumerate(paths,1)}

rowdata={}
for i,m in enumerate(ms,1):
    s=m["scores"]; rid=f"r{i}"
    entry={"name":m['name'],"era":m['era'],"scores":s,"genome":m['g'],"path":None,"desc":DESC.get(m['name'])}
    entry["coords"]={ax:axcoord(ax,m['g'],m['era']) for ax in AXMAPS}
    if m['name'] in path_by_base:
        pr,ph=path_by_base[m['name']]
        pname,pwhat,pwhy,pilot=NARR[m['name']]
        entry["path"]={"rank":pr,"name":pname,"what":pwhat,"why":pwhy,"grafts":ph['grafts'],"pilot":pilot}
    rowdata[rid]=entry

def th(key,label): return f"<th class=coldoc data-col='{key}'>{label}</th>"

html=f"""<!doctype html><html><head><meta charset=utf-8><title>Design space \u2014 top 5 paths</title>
<meta name=viewport content="width=device-width, initial-scale=1">
{B.HEAD}
<style>{B.CSS}
body{{font-size:18px;line-height:1.4;letter-spacing:-.01em;padding:0 24px 80px;max-width:1148px;margin:0 auto}}
nav{{display:flex;align-items:center;justify-content:space-between;gap:24px;padding:24px 0}}
h1{{font-size:clamp(38px,6.4vw,72px);line-height:1.05;letter-spacing:-.03em;font-weight:500;text-align:center;max-width:900px;margin:56px auto 28px;text-wrap:balance;isolation:isolate}}
.hl{{position:relative;white-space:nowrap}}
.hl::before{{content:"";position:absolute;z-index:-1;inset:.18em -.1em .08em;background:var(--blush);clip-path:polygon(1% 6%,99% 0,100% 88%,96% 100%,2% 95%,0 40%)}}
h2{{font-size:32px;line-height:1.3;letter-spacing:-.03em;font-weight:500;margin:56px 0 16px}}
b{{font-weight:600}}
.sub{{max-width:720px;margin:0 auto 48px;text-align:center}}
.note{{background:var(--green);border:3px double var(--brown);padding:20px 24px;margin:0 0 32px}}
.tablewrap{{overflow-x:auto;border:1px solid var(--brown);border-top:4px double var(--brown);border-bottom:4px double var(--brown)}}
table{{border-collapse:collapse;width:100%;font-size:16px}}
th{{font-family:var(--display);font-weight:900;font-size:12px;letter-spacing:0;text-transform:uppercase;text-align:left;border-bottom:1px solid var(--brown);padding:12px}}
th.coldoc{{cursor:pointer;text-decoration:underline dotted;text-underline-offset:4px}}
th.coldoc:hover{{color:var(--orange)}}
th+th,td+td{{border-left:1px solid var(--brown)}}
td{{padding:9px 12px;border-bottom:1px solid var(--brown);font-variant-numeric:tabular-nums}}
tbody tr:last-child td{{border-bottom:0}}
td.d{{font-weight:600}}
td.fit{{font-size:19px;font-weight:700;color:var(--orange)}}
tr.row{{cursor:pointer}}
tr.row:hover{{background:var(--green) !important}}
tr.pathrow td:nth-child(2){{font-weight:600}}
.star{{color:var(--orange)}}
tr.pathrow em{{display:inline-block;font:400 19px/1.1 var(--hand);color:var(--ballpoint);margin-left:6px;transform:rotate(-2deg)}}
#panel{{position:fixed;right:0;top:0;height:100%;width:min(480px,94vw);background:var(--beige);border-left:4px double var(--brown);padding:32px 28px 48px;overflow-y:auto;transform:translateX(100%);visibility:hidden;transition:transform .22s ease,visibility .22s;z-index:50}}
#panel.open{{transform:none;visibility:visible}}
#panel .x{{position:absolute;right:20px;top:14px;cursor:pointer;font-size:30px;line-height:1}}
#panel .x:hover{{color:var(--orange)}}
#panel h3{{margin:0 32px 4px 0;font-size:32px;line-height:1.2;letter-spacing:-.03em;font-weight:500}}
#panel .drill{{color:var(--orange)}}
#panel .base{{font-size:16px;margin:4px 0 12px}}
#panel .pathname{{font-size:20px;font-weight:600;background:var(--blush);padding:8px 12px}}
#panel .sec{{font-family:var(--display);font-weight:900;font-size:13px;text-transform:uppercase;margin:28px 0 8px}}
#panel p{{margin:0 0 8px;font-size:17px}}
#panel ul{{margin:4px 0 8px;padding-left:20px}}
#panel li{{margin-bottom:8px;font-size:16px}}
#panel li::marker{{color:var(--orange)}}
#panel .scrow{{display:flex;justify-content:space-between;font-size:16px;border-bottom:2px dotted var(--brown);padding:7px 0 3px}}
#overlay{{position:fixed;inset:0;background:rgba(38,17,3,.55);opacity:0;pointer-events:none;transition:opacity .2s;z-index:40}}
#overlay.open{{opacity:1;pointer-events:auto}}
.ctl-row{{display:flex;align-items:center;gap:14px;border:1px solid var(--brown);padding:14px 18px;flex-wrap:wrap}}
.ctl-row label{{font-weight:500}}
#preset{{padding:8px 10px;font-size:16px;max-width:100%}}
#advToggle{{font-size:16px;margin-left:auto;text-underline-offset:4px}}
#advToggle:hover{{color:var(--orange)}}
.hidden{{display:none !important}}
.sld-wrap{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:18px 28px;border:1px solid var(--brown);border-top:0;padding:20px 18px;align-items:end}}
.sld-lab{{display:flex;justify-content:space-between;gap:8px;font-size:14px;margin-bottom:4px}}
.sld input{{width:100%;accent-color:var(--orange)}}
#resetS{{border:3px double var(--brown);padding:6px 16px;font-size:16px;justify-self:start}}
#resetS:hover{{background:var(--blush)}}
@media(max-width:600px){{body{{padding:0 16px 56px}}h1{{margin-top:28px}}.lockup{{height:22px}}.btn{{font-size:14px;padding:7px 10px}}}}
@media(prefers-reduced-motion:reduce){{#panel,#overlay{{transition:none}}}}
</style></head><body>
<nav>{B.LOCKUP}<a class=btn href="space3d.html">Compare dimensions \u2192</a></nav>
<h1>Design space \u2014 50 mechanisms + <span class=hl>top 5 paths</span></h1>
<p class=sub>840 novel 2-axis hybrids scored. Pattern is stable: <b>warm membership base + impact-attestation + agent/hybrid allocator</b>. <b>Click any column header</b> for what it means. <b>Click any row</b> for detail; \u2605 rows (top-5 paths) include what a successful pilot looks like.</p>
<div class=note><b>Common recipe across all 5 paths:</b> take a historically-trusted warm mechanism, add <b>impact-attestation</b> as signal, let an <b>autonomous agent</b> allocate. That's the Techne/love.fund tripod \u2014 trusted social surface, crypto/agent rails underneath.</div>
<div id=controls>
  <div class=ctl-row>
    <label>What matters most?</label>
    <select id=preset>
      <option value=default>\u2014 default (best overall) \u2014</option>
      <option value=local_hi>Local</option>
      <option value=local_lo>Global</option>
      <option value=gift_hi>Gift / non-monetary</option>
      <option value=gift_lo>Commodified</option>
      <option value=relational_hi>Relational trust</option>
      <option value=relational_lo>Algorithmic</option>
      <option value=agent_hi>Agent-run</option>
      <option value=agent_lo>Human-run</option>
      <option value=perpetual_hi>Perpetual flow</option>
      <option value=perpetual_lo>One-shot</option>
      <option value=retroactive_hi>Retroactive</option>
      <option value=retroactive_lo>Proactive</option>
      <option value=attestation_hi>Impact-attestation</option>
      <option value=attestation_lo>No attestations</option>
      <option value=democratic_hi>Democratic</option>
      <option value=democratic_lo>Technocratic</option>
      <option value=returns_hi>Return-seeking</option>
      <option value=returns_lo>No return expected</option>
      <option value=permissionless_hi>Permissionless</option>
      <option value=permissionless_lo>Gated</option>
      <option value=profit_hi>For-profit</option>
      <option value=profit_lo>Non-profit</option>
      <option value=era_hi>New (onchain-era)</option>
      <option value=era_lo>Old (ancient)</option>
      <option value=complex_hi>Complex</option>
      <option value=complex_lo>Simple</option>
    </select>
    <a id=advToggle href="javascript:void 0">advanced \u25be</a>
  </div>
  <div id=sliders class=hidden></div>
</div>
<h2>Ranked by FIT</h2>
<div class=tablewrap><table><thead><tr>{th('fit','FIT')}<th>mechanism</th><th>era</th>{th('qual','qual')}{th('synt','synt')}{th('pmf','pmf')}{th('dist','dist')}{th('drill','DRILL')}</tr></thead><tbody id=tbody></tbody></table></div>
<div id=overlay></div>
<div id=panel><span class=x id=closeb>\u00d7</span><div id=pbody></div></div>
<script>
const ROWS={json.dumps(rowdata)};
const COLDOC={json.dumps(COLDOC)};
const SLIDERS={json.dumps([list(x) for x in SLIDERS])};
COLDOC['fit']=['FIT (0\u2013100)','One blended score: base DRILL (quality \u00d7 syntropy \u00d7 pmf \u00d7 distribution) multiplied by how well the mechanism matches the sliders / preset you picked. A mechanism rises only if it is both a strong mechanism AND matches what you care about.'];
const S={{}}; SLIDERS.forEach(([k])=>S[k]=0.5);
const PRESETS={{default:{{}}}};
SLIDERS.forEach(([k])=>{{PRESETS[k+'_hi']={{[k]:1}};PRESETS[k+'_lo']={{[k]:0}};}});
const panel=document.getElementById('panel'),overlay=document.getElementById('overlay'),pbody=document.getElementById('pbody');
function applyPreset(name){{SLIDERS.forEach(([k])=>S[k]=0.5);const p=PRESETS[name]||{{}};for(const k in p)S[k]=p[k];document.querySelectorAll('#sliders input').forEach(i=>i.value=(S[i.dataset.k]*100));render();}}
function buildSliders(){{const el=document.getElementById('sliders');el.innerHTML='<div class=sld-wrap>'+SLIDERS.map(([k,lo,hi])=>`<div class=sld><div class=sld-lab><span>${{lo}}</span><span>${{hi}}</span></div><input type=range min=0 max=100 value=50 data-k='${{k}}'></div>`).join('')+`<button id=resetS>reset</button></div>`;el.querySelectorAll('input').forEach(inp=>inp.oninput=()=>{{S[inp.dataset.k]=inp.value/100;render();}});document.getElementById('resetS').onclick=()=>{{el.querySelectorAll('input').forEach(i=>i.value=50);SLIDERS.forEach(([k])=>S[k]=0.5);document.getElementById('preset').value='default';render();}};}}
function fitScore(r){{let ws=0,fs=0;for(const [k] of SLIDERS){{const imp=Math.abs(S[k]-0.5)*2;if(imp<0.01)continue;ws+=imp;fs+=imp*(1-Math.abs(r.coords[k]-S[k]));}}const pref=ws>0?fs/ws:1.0;
  // one blended score: base DRILL x a match MULTIPLIER that TILTS ranking (0.5..1.3) but never
  // zeroes a strong mechanism just because one axis is opposite. pref=1 (nothing picked) -> x1.
  const mult = ws>0 ? (0.5 + pref*0.8) : 1.0;
  return +(r.scores.drill*mult).toFixed(1);}}
function render(){{const scored=Object.keys(ROWS).map(id=>({{id,r:ROWS[id],fit:fitScore(ROWS[id])}}));scored.sort((a,b)=>b.fit-a.fit);const max=scored[0].fit||1;const tb=document.getElementById('tbody');tb.innerHTML='';scored.forEach(o=>{{const r=o.r,s=r.scores,t=o.fit/max;const tr=document.createElement('tr');tr.className='row'+(r.path?' pathrow':'');tr.dataset.id=o.id;tr.style.background=`rgba(245,214,194,${{(t*0.9).toFixed(2)}})`;const nm=r.path?`<span class=star>\u2605</span> ${{r.name}} <em>\u2192 ${{r.path.name}} (#${{r.path.rank}})</em>`:r.name;tr.innerHTML=`<td class=fit>${{o.fit.toFixed(1)}}</td><td>${{nm}}</td><td>${{r.era}}</td><td>${{s.potential}}</td><td>${{s.syntropy.toFixed(2)}}</td><td>${{s.pmf_reach.toFixed(2)}}</td><td>${{s.distribution.toFixed(2)}}</td><td class=d>${{s.drill.toFixed(1)}}</td>`;tr.onclick=()=>openRow(r,s);tb.appendChild(tr);}});}}
function openP(html){{pbody.innerHTML=html;panel.classList.add('open');overlay.classList.add('open');}}
function closeP(){{panel.classList.remove('open');overlay.classList.remove('open');}}
document.getElementById('closeb').onclick=closeP;overlay.onclick=closeP;
document.querySelectorAll('th.coldoc').forEach(th=>th.onclick=()=>{{const d=COLDOC[th.dataset.col];openP(`<h3>${{d[0]}}</h3><p style="margin-top:10px">${{d[1]}}</p>`);}});
function openRow(r,s){{
  let h=`<h3>${{r.name}} <span class=drill>${{s.drill.toFixed(1)}}</span></h3><div class=base>${{r.era}}</div>`;
  if(r.path){{const p=r.path;const g=Object.entries(p.grafts).map(([k,v])=>`${{k}}\u2192<b>${{v}}</b>`).join(', ');
    h+=`<div class="base pathname">\u2605 PATH #${{p.rank}}: ${{p.name}}</div>`;
    h+=`<div class=sec>what it is</div><p>${{p.what}}</p>`;
    h+=`<div class=base>grafts onto base: ${{g}}</div>`;
    h+=`<div class=sec>why it ranks</div><p>${{p.why}}</p>`;
    h+=`<div class=sec>what a successful pilot looks like</div><ul>`+p.pilot.map(x=>`<li>${{x}}</li>`).join('')+`</ul>`;}}
  else if(r.desc){{
    h+=`<div class=sec>what it is</div><p>${{r.desc.what}}</p>`;
    h+=`<div class=sec>why it scores this way</div><p>${{r.desc.why}}</p>`;
    h+=`<div class=sec>what a pilot would look like</div><ul>`+r.desc.pilot.map(x=>`<li>${{x}}</li>`).join('')+`</ul>`;}}
  h+=`<div class=sec>scores</div>`;
  h+=`<div class=scrow><span>quality</span><b>${{s.potential}}</b></div>`;
  h+=`<div class=scrow><span>syntropy</span><b>${{s.syntropy.toFixed(2)}}</b></div>`;
  h+=`<div class=scrow><span>pmf-reach</span><b>${{s.pmf_reach.toFixed(2)}}</b></div>`;
  h+=`<div class=scrow><span>distribution</span><b>${{s.distribution.toFixed(2)}}</b></div>`;
  h+=`<div class=scrow><span>DRILL</span><b>${{s.drill.toFixed(1)}}</b></div>`;
  openP(h);
}}
buildSliders(); render();
document.getElementById('preset').onchange=e=>applyPreset(e.target.value);
document.getElementById('advToggle').onclick=()=>{{const sl=document.getElementById('sliders');sl.classList.toggle('hidden');document.getElementById('advToggle').textContent=sl.classList.contains('hidden')?'advanced \u25be':'advanced \u25b4';}};
</script>
</body></html>"""
open(os.path.join(HERE,"paths.html"),"w").write(html)
print("wrote paths.html")
