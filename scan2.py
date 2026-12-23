import assembly_space as A, itertools, json
bases=["Stokvels","ROSCA","Community Currencies","Mutual Aid Networks","Gift Circles","Susu and Tontines","Fraternal Societies","Zakat"]
modern={"signal":["impact-attestation","price","reputation"],
        "allocator":["hybrid","autonomous agent/swarm","market","fixed algorithm"],
        "medium":["matching-pool","token","money"],
        "timing":["retroactive","ongoing"],
        "flow":["streaming","circular-reinvestment"],
        "enforcement":["smart-contract code","platform-ToS"]}
seen={}
for b in bases:
    base=next(m for m in A.load() if m["name"]==b)
    base_drill=A.score(base["g"])["drill"]
    axes=list(modern.keys())
    for a1,a2 in itertools.combinations(axes,2):
        for v1 in modern[a1]:
            for v2 in modern[a2]:
                g=dict(base["g"]); g[a1]=v1; g[a2]=v2
                s=A.score(g)
                if s["distribution"]<0.4: continue
                seen[(b,a1,v1,a2,v2)]={"base":b,"grafts":{a1:v1,a2:v2},"scores":s,"lift":round(s["drill"]-base_drill,1)}
ranked=sorted(seen.values(), key=lambda x:-x["scores"]["drill"])
print("total viable 2-graft hybrids:", len(ranked))
for r in ranked[:12]:
    s=r["scores"]
    print(f"  {r['base']:20s} + {str(r['grafts']):62s} drill={s['drill']:>5} (lift {r['lift']:+}) q={s['potential']} dist={s['distribution']}")
json.dump(ranked, open("data/hybrids_2axis.json","w"), indent=1)
print("wrote", len(ranked),"-> data/hybrids_2axis.json")
