# The Harness — solidarity/regen economics design-space engine

Built for owocki from the 12/20–12/23 Benjamin thread. Scores the n-dimensional
design space of solidarity/regen funding mechanisms and ranks "where to drill."

## Run it

```bash
# 1. regenerate all generated artifacts (html, descriptions)
bash out/rebuild.sh

# 2. serve locally (no-cache headers)
python3 out/serve.py          # -> http://127.0.0.1:8899/paths.html
```

Open `out/paths.html` (ranked list + sliders) or `out/space3d.html`
("compare dimensions" — the 3D/4D/5D WebGL viz).

## Deploy to Vercel

Two options:

**A. Easiest — deploy the `out/` folder as the project root.** In Vercel project
settings set the Root Directory to `out`, no build command, output = `.`. Then
`paths.html` and `space3d.html` sit at the deployment root and all relative
links work. Visit `/paths.html` (or set a redirect `/` → `/paths.html`).

**B. Deploy the whole folder** using the included `vercel.json`. It rewrites
`/` → `/out/paths.html`, `/compare` → `/out/space3d.html`, and disables caching.
Direct URLs like `/out/paths.html` and `/out/space3d.html` also work.

```bash
npm i -g vercel      # once
vercel               # from the harness/ folder, follow prompts
vercel --prod        # production deploy
```

No build step — it's static HTML (Three.js loads from CDN).

## Core engine

- `assembly_space.py` — the scoring engine. 10-axis genome ported from owocki's
  2026-07 capital-allocation work, extended with syntropy / PMF-reachability /
  distribution-feasibility lenses and a composite DRILL score
  (`quality^.6 · syntropy^1.0 · pmf^1.2 · distribution^1.5`).
  CLI: `python3 assembly_space.py [--heatmap|--explain NAME|--hybrid NAME|--axes]`
- `scan2.py` — generates the 840 two-axis hybrid mechanisms + top-5 paths.

## Data (`data/`)

- `mechanisms.json` — 50 base mechanisms (Hunter-Gatherer → Onchain), each a
  10-field genome.
- `hybrids_2axis.json` — 840 scored 2-graft hybrids.
- `top5_paths.json` — the 5 distinct wettest paths.

## Pages (`out/`)

- `build_paths_html.py` → `paths.html` — ranked FIT list; "What matters most?"
  presets (both ends of every spectrum) + advanced sliders; click rows for detail.
- `build_space3d_html.py` → `space3d.html` — "compare dimensions". Starts empty;
  assign dims to X/Y/Z/Color/Size and it builds up 1D→5D. Three.js/WebGL.
- `gen_desc.py` → `descriptions.json` — per-mechanism what/why/pilot text.
- `axmaps.json` — the dimension definitions (incl. composites: profit, complex;
  and the era "old↔new" axis).
- `serve.py` / `rebuild.sh` — local server + one-command rebuild.

## Dimensions

era (old↔new), local↔global, gift↔commodified, relational↔algorithmic,
human↔agent-run, perpetual↔one-shot, retroactive↔proactive, attestation,
democratic↔technocratic, return-seeking, permissionless↔gated,
non-profit↔for-profit (composite), simple↔complex (composite).

## Key finding

Wettest region = warm membership base (Stokvel/ROSCA/community currency) +
impact-attestation signal + agent/hybrid allocator. The elegant onchain
mechanisms (QF, Retro Funding, DAOs) are the driest. This re-derives the
love.fund thesis and explains why QF rounds struggle to scale.
