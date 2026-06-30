# Context Engineering of the Chia Chatbot

A card-based teaching site for the Chia engineering team. Explains how a
natural-language request becomes a deterministic Ramco transaction under the
**two-agent / three-tool** architecture, with the LLM placed at exactly two points
and the heavy journey definitions kept out of the context window.

Open **`index.html`** (self-contained; only external dependency is Google Fonts).
**Light + dark mode** — toggle in the top-right; light is the default.

## How it's organised
- **Hub (landing):** the hero, then **the master end-to-end diagram up top** (the most
  important picture), the LLM-touchpoint map, the colour legend, and a grid of **10 topic
  cards**. Pick a card to dive in.
- **Topic cards:** Why context engineering · The Brain as a state machine · Agent 1 &
  the Brain SDK · Tool 1 the Finder · Tool 2 the Resolver · Tool 3 the Executioner ·
  Composite journeys · The context window · A memory design · Dynamic journeys.
- **Tool cards (1·2·3) include reference code** — a Python sketch of each tool so the
  shape is concrete: the Finder and Executioner are deterministic (no model call); the
  Resolver is deterministic control-flow with an LLM scoped to fuzzy slots / the
  bulk-vs-detail choice / authorization.
- **Dynamic journeys** (8 of them) each lead with a **flow schematic** — a colour-coded
  actor timeline with an LLM/deterministic pill on every step, so you can scan where the
  LLM fires. The full step-by-step text sits behind a **“show the walkthrough” toggle**.

## Figures
All schematics are **hand-built, theme-aware SVG** (architecture diagrams + the 8 journey
flows). They use labels, so they're SVG rather than text-to-image rasters (which garble
labels). Colour legend: **green = deterministic · violet = LLM · amber = user · blue =
Ramco service · red = kept out of context.**

## Rebuild
```bash
python3 _build/build_page.py      # re-assemble index.html from _build/content.json
```
`_build/` holds the source of truth:
- `content.json` — section prose + journey walkthroughs (structured).
- `build_page.py` — page template, CSS (shadowlm dark + light · Inter Tight + JetBrains
  Mono), the SVG-schematic DSL, the journey-flow schematic, the tool reference code, and
  the card router.
- `content_workflow.js` — the workflow that authored the content.
- `gen_figures.py` — the bulk parallel raster generator (kept for reference; not used by
  the current page).

## Preview
Served by `_serve.cjs` (config `chia-ctx` in `../.claude/launch.json`, port 8131).
Open `http://localhost:8131`. If you already have the tab open, **refresh** to pick up rebuilds.
