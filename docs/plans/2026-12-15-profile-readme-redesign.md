# Profile README redesign (jafranonline/jafranonline)

## Goal
Replace the old text-heavy profile README with a minimal, typographic, lightly animated one. Build and preview offline; push only after Jafran approves.

## Decisions
- README only (no jafran.dev rebuild).
- GitHub strips CSS/JS, so visuals are self-made SVGs in `assets/`, with CSS animations inside the SVG and fonts embedded as subset woff2 data URIs. Light/dark variants are served via `<picture>` + `prefers-color-scheme`.
- Type: Instrument Serif (display), Geist (text), Geist Mono (labels). All OFL.
- Palette: warm neutrals and one terracotta accent. Light bg #F6F4EF, dark bg #151618.
- Voice: short and casual. Positioning: architect-minded AI engineer, no language boundaries; hero "I build agents that do the boring parts." Sections: AI work, Beyond the code (design, requirements, algorithms, leadership, testing, DevOps). No language icon row. Nothing related to HypeMill.
- Stats: self-generated (`scripts/build.py --stats`) via GitHub GraphQL, rebuilt daily by a GitHub Action. No third-party widget.
- Links use `jafranonline` (the `imjafran` account no longer exists).

## Steps
1. [x] Clone the repo, fetch fonts
2. [x] `scripts/build.py`: subset fonts, generate hero, project cards, timeline, stats SVGs (light + dark)
3. [x] New `README.md` (replaces `readme.md`)
4. [x] `scripts/preview.py`: offline preview page; check in browser, light + dark
5. [ ] Jafran reviews
6. [ ] Commit, push (workflow `.github/workflows/stats.yml` written)

## Status
Pushed to branch `redesign-preview`; verified rendering on github.com (all 24 images load, dark theme switches, fonts and animations work). Hero now "I build agents that do the boring parts." with an AI section. Next: Jafran approves, then merge to master (goes live).
