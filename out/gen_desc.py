#!/usr/bin/env python3
"""Generate per-mechanism what/why/pilot text from genome, for all 50."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import assembly_space as A
HERE=os.path.dirname(os.path.abspath(__file__))
PHR={
 "purpose":{"transformation":"drive change","frontier":"fund the frontier","resilience":"build resilience","systemic-solidarity":"redistribute to those in need"},
 "source":{"matched pool":"a matched pool","treasury":"a treasury","protocol emissions":"protocol emissions","external donor":"outside donors","commons surplus":"shared surplus","member dues":"member dues"},
 "eligibility":{"open-permissionless":"open to anyone","stake-gated":"gated by stake","reputation-gated":"gated by reputation","membership-gated":"limited to members","need-qualified":"based on need"},
 "scale":{"global-network":"globally","nation":"nationally","city":"city-wide","community":"within a community","band":"in a small band"},
 "enforcement":{"smart-contract code":"smart contracts","platform-ToS":"platform rules","law+contract":"law & contracts","ritual+custom":"ritual & custom","kinship+peer":"kinship & peer pressure"},
 "medium":{"token":"a token","matching-pool":"matched funds","money":"money","attention/reputation":"attention/reputation","land & use-rights":"land/use-rights","labor-time":"labor-time","in-kind goods":"in-kind goods"},
 "allocator":{"solo steward":"a single steward","committee/institution":"a committee","crowd-vote":"a crowd vote","fixed algorithm":"a fixed algorithm","hybrid":"a human+algorithm hybrid","market":"a market","autonomous agent/swarm":"an autonomous agent"},
 "signal":{"need":"need","kinship/membership":"membership","reputation":"reputation","vote":"votes","price":"price","impact-attestation":"impact attestations","external-condition":"external triggers","seasonal":"the seasons"},
 "timing":{"preemptive":"up front","ongoing":"on an ongoing basis","retroactive":"retroactively"},
 "flow":{"lump-sum":"as lump sums","streaming":"as a stream","circular-reinvestment":"recirculated","redistribution":"redistributed"},
}
def p(ax,v): return PHR[ax].get(v,v)
def what(g):
    return (f"Allocates {p('medium',g['medium'])} {p('scale',g['scale'])}, decided by {p('allocator',g['allocator'])} "
            f"reading {p('signal',g['signal'])}. Eligibility is {p('eligibility',g['eligibility'])}; funded from {p('source',g['source'])}, "
            f"enforced by {p('enforcement',g['enforcement'])}. Flows {p('timing',g['timing'])} {p('flow',g['flow'])}.")
def why(m):
    s=m["scores"]; bits=[]
    if s["distribution"]>=0.85: bits.append("very high distribution (rides warm/membership networks, no cold outreach)")
    elif s["distribution"]<0.5: bits.append("low distribution (hard to reach users without cold outreach)")
    if s["syntropy"]>=0.9: bits.append("very regenerative (builds up the community it depends on)")
    elif s["syntropy"]<0.55: bits.append("extractive-leaning (low syntropy)")
    if s["pmf_reach"]>=0.9: bits.append("easy for a real person to grasp (high PMF-reach)")
    elif s["pmf_reach"]<0.5: bits.append("abstract / hard to feel (low PMF-reach)")
    if s["potential"]>=78: bits.append("high design quality")
    if not bits: bits.append("middle of the pack on every axis")
    return "Scores this way because it's "+"; ".join(bits)+f". DRILL {s['drill']}."
def pilot(m):
    g=m["g"]; s=m["scores"]; out=[]
    out.append("Reaches real people entirely through existing membership/community \u2014 no cold outreach." if s["distribution"]>=0.8
               else "Would need a warm-surface wrapper (membership/brand) to acquire users without cold outreach.")
    out.append("Moves real value; \u22651 Boulder recipient receives AND uses funds (off-platform validation)." if g["medium"] in ("money","matching-pool","token")
               else "Circulates "+p('medium',g['medium'])+"; success = visible reciprocity, not $ volume.")
    out.append("Recurs/recirculates \u2014 win is velocity>1 or repeat participation (retention)." if g["flow"] in ("streaming","circular-reinvestment")
               else "One-shot \u2014 win is clean execution + enough signal to decide on a round 2.")
    out.append("Sybil filter holds: value comes from verified-unique humans, not farmed headcount.")
    return out
DESC={}
for m in A.ranked():
    DESC[m["name"]]={"what":what(m["g"]),"why":why(m),"pilot":pilot(m)}
json.dump(DESC, open(os.path.join(HERE,"descriptions.json"),"w"), indent=1)
print("wrote descriptions for", len(DESC), "mechanisms")
