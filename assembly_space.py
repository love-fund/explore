#!/usr/bin/env python3
"""
assembly_space.py — the n-dimensional design space of solidarity / regen economics.

Extends owocki's 2026-07 capital-allocation genome (10 axes, 50 mechanisms, a
`potential()` quality score) with the axes that actually bind in 2027:
SYNTROPY, PMF-REACHABILITY, DISTRIBUTION-FEASIBILITY. Distribution is a
multiplier with the top exponent (owocki flagged PMF/distribution as the hard
part 3x) — no distribution path => drill ~0 no matter how elegant.

CLI:
    python3 assembly_space.py                 # ranked table (wettest on top)
    python3 assembly_space.py --heatmap       # emit heatmap data
    python3 assembly_space.py --explain NAME
    python3 assembly_space.py --hybrid NAME   # single-axis graft finder
    python3 assembly_space.py --axes
"""
import json, os, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "mechanisms.json")
OUT  = os.path.join(HERE, "out")

PARAMS = [
 {"key":"purpose",     "w":0.05, "vals":{"transformation":.75,"frontier":.70,"resilience":.60,"systemic-solidarity":.65}},
 {"key":"source",      "w":0.05, "vals":{"matched pool":.80,"treasury":.70,"protocol emissions":.75,"external donor":.60,"commons surplus":.50,"member dues":.45}},
 {"key":"eligibility", "w":0.06, "vals":{"open-permissionless":.75,"stake-gated":.70,"reputation-gated":.65,"membership-gated":.55,"need-qualified":.50}},
 {"key":"scale",       "w":0.10, "vals":{"global-network":.95,"nation":.80,"city":.65,"community":.50,"band":.35}},
 {"key":"enforcement", "w":0.10, "vals":{"smart-contract code":.95,"platform-ToS":.70,"law+contract":.60,"ritual+custom":.40,"kinship+peer":.35}},
 {"key":"medium",      "w":0.10, "vals":{"token":.85,"matching-pool":.80,"money":.70,"attention/reputation":.60,"land & use-rights":.45,"labor-time":.40,"in-kind goods":.30}},
 {"key":"allocator",   "w":0.16, "vals":{"solo steward":.30,"committee/institution":.45,"crowd-vote":.60,"fixed algorithm":.70,"hybrid":.80,"market":.85,"autonomous agent/swarm":.95}},
 {"key":"signal",      "w":0.16, "vals":{"need":.40,"kinship/membership":.30,"reputation":.60,"vote":.55,"price":.85,"impact-attestation":.90,"external-condition":.70,"seasonal":.35}},
 {"key":"timing",      "w":0.12, "vals":{"preemptive":.50,"ongoing":.80,"retroactive":.90}},
 {"key":"flow",        "w":0.10, "vals":{"lump-sum":.45,"streaming":.80,"circular-reinvestment":.85,"redistribution":.55}},
]
P = {p["key"]: p for p in PARAMS}
ORDER = [p["key"] for p in PARAMS]
def sv(k, name): return P[k]["vals"].get(name, 0.0)

def coherence(g):
    m = 1.0
    if g["allocator"]=="market" and g["signal"]!="price": m*=0.7
    if g["allocator"] in ("fixed algorithm","autonomous agent/swarm") and g["signal"] not in ("price","impact-attestation","external-condition","reputation"): m*=0.8
    if g["enforcement"]=="smart-contract code" and g["scale"] in ("band","community"): m*=0.7
    if g["enforcement"]=="kinship+peer" and g["scale"] in ("nation","global-network"): m*=0.6
    if g["medium"]=="token" and g["enforcement"] not in ("smart-contract code","platform-ToS"): m*=0.8
    if g["timing"]=="retroactive" and g["signal"] not in ("impact-attestation","reputation","external-condition"): m*=0.8
    return m
def raw_sum(g): return sum(p["w"]*sv(p["key"], g[p["key"]]) for p in PARAMS)
def potential(g): return round(100*raw_sum(g)*coherence(g))

SYNTROPY = {
 "purpose":    {"systemic-solidarity":1.0,"resilience":.8,"transformation":.6,"frontier":.4},
 "flow":       {"circular-reinvestment":1.0,"redistribution":.9,"streaming":.7,"lump-sum":.4},
 "signal":     {"need":.9,"impact-attestation":.85,"kinship/membership":.8,"reputation":.6,"vote":.6,"external-condition":.5,"price":.35,"seasonal":.7},
 "source":     {"commons surplus":1.0,"member dues":.8,"matched pool":.7,"treasury":.6,"external donor":.5,"protocol emissions":.4},
}
PMF = {
 "scale":      {"community":1.0,"city":.9,"band":.7,"nation":.4,"global-network":.3},
 "medium":     {"money":1.0,"in-kind goods":.85,"matching-pool":.8,"labor-time":.7,"land & use-rights":.6,"attention/reputation":.5,"token":.35},
 "eligibility":{"open-permissionless":.9,"need-qualified":.85,"membership-gated":.8,"reputation-gated":.6,"stake-gated":.4},
 "enforcement":{"law+contract":.9,"platform-ToS":.85,"ritual+custom":.8,"kinship+peer":.75,"smart-contract code":.5},
}
DIST = {
 "scale":      {"community":1.0,"city":.9,"band":.85,"nation":.4,"global-network":.25},
 "eligibility":{"membership-gated":1.0,"need-qualified":.85,"reputation-gated":.8,"open-permissionless":.6,"stake-gated":.35},
 "source":     {"member dues":1.0,"commons surplus":.9,"matched pool":.7,"treasury":.6,"external donor":.5,"protocol emissions":.3},
 "enforcement":{"kinship+peer":1.0,"ritual+custom":.9,"law+contract":.7,"platform-ToS":.65,"smart-contract code":.4},
}
def _lens(g, t):
    xs=[t[k].get(g[k],0.5) for k in t]; return sum(xs)/len(xs) if xs else 0.5
def syntropy(g): return round(_lens(g,SYNTROPY),3)
def pmf_reach(g): return round(_lens(g,PMF),3)
def distribution(g): return round(_lens(g,DIST),3)

WEIGHTS = {"quality":0.6, "syntropy":1.0, "pmf":1.2, "distribution":1.5}
def drill_score(g):
    q=potential(g)/100.0; sy=syntropy(g); pm=pmf_reach(g); di=distribution(g)
    return round(100*(q**WEIGHTS["quality"])*(sy**WEIGHTS["syntropy"])*(pm**WEIGHTS["pmf"])*(di**WEIGHTS["distribution"]),1)
def score(g):
    return {"potential":potential(g),"syntropy":syntropy(g),"pmf_reach":pmf_reach(g),
            "distribution":distribution(g),"drill":drill_score(g),"gate_ok":distribution(g)>=0.4}

def load(): return json.load(open(DATA))
def ranked():
    ms=load()
    for m in ms: m["scores"]=score(m["g"])
    ms.sort(key=lambda m:m["scores"]["drill"],reverse=True); return ms
def hybridize(base_name, grafts):
    base=next(m for m in load() if m["name"].lower()==base_name.lower())
    g=dict(base["g"]); g.update(grafts); return g
def scan_hybrids(base_name, graft_axes=("medium","enforcement","allocator","signal","timing","flow")):
    base=next(m for m in load() if m["name"].lower()==base_name.lower())
    bd=drill_score(base["g"]); res=[]
    for ax in graft_axes:
        for val in P[ax]["vals"]:
            if val==base["g"][ax]: continue
            g=dict(base["g"]); g[ax]=val; res.append((ax,val,drill_score(g),potential(g)))
    res.sort(key=lambda r:r[2],reverse=True); return bd,res
def explain(name):
    for m in load():
        if m["name"].lower()==name.lower():
            s=score(m["g"]); g=m["g"]
            print(f"\n{m['name']}  [{m['era']}]\n  genome:")
            for k in ORDER: print(f"    {k:12s} {g[k]}")
            print("  scores:")
            for k in ["potential","syntropy","pmf_reach","distribution","drill"]: print(f"    {k:12s} {s[k]}")
            return
    print("not found:",name)
def heatmap_payload():
    ms=ranked()
    return {"mechanisms":[{"name":m["name"],"era":m["era"],"g":m["g"],"scores":m["scores"]} for m in ms],"weights":WEIGHTS}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--heatmap",action="store_true"); ap.add_argument("--explain")
    ap.add_argument("--axes",action="store_true"); ap.add_argument("--hybrid")
    a=ap.parse_args()
    if a.axes:
        for p in PARAMS: print(f"{p['key']:12s} w={p['w']:.2f}  {', '.join(p['vals'].keys())}")
        print("lenses: syntropy, pmf_reach, distribution; weights:",WEIGHTS); return
    if a.explain: explain(a.explain); return
    if a.hybrid:
        bd,res=scan_hybrids(a.hybrid); print(f"\nBASE {a.hybrid} drill={bd}")
        for ax,val,d,q in res[:12]: print(f"  {ax:12s} {val[:26]:26s} drill={d:>6.1f} q={q:>3} {'UP' if d>bd else 'dn'}")
        return
    if a.heatmap:
        os.makedirs(OUT,exist_ok=True); p=heatmap_payload()
        json.dump(p,open(os.path.join(OUT,"heatmap.json"),"w"),indent=1)
        print("wrote",os.path.join(OUT,"heatmap.json"),f"({len(p['mechanisms'])} mechs)"); return
    ms=ranked()
    print(f"\n{'#':>2} {'mechanism':30s} {'era':16s} {'qual':>4} {'synt':>5} {'pmf':>5} {'dist':>5} {'DRILL':>6}")
    print("-"*80)
    for i,m in enumerate(ms,1):
        s=m["scores"]
        print(f"{i:>2} {m['name'][:30]:30s} {m['era'][:16]:16s} {s['potential']:>4} {s['syntropy']:>5.2f} {s['pmf_reach']:>5.2f} {s['distribution']:>5.2f} {s['drill']:>6.1f}")

if __name__=="__main__": main()
