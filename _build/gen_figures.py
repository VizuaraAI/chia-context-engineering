#!/usr/bin/env python3
# Bulk parallel concept-illustration generator for the Chia Context-Engineering tutorial.
# Direct gemini-3-pro-image-preview calls fanned out over threads (the real bulk pipeline).
# pip install google-genai ; export GEMINI_API_KEY=...
import os, time, concurrent.futures
from pathlib import Path
from google import genai
from google.genai import types

KEY = os.environ["GEMINI_API_KEY"]
OUT = Path(__file__).resolve().parent.parent / "figures"
OUT.mkdir(exist_ok=True)

STYLE = (
    "Minimalist dark-mode technical concept illustration for a high-end engineering design "
    "document. Deep near-black charcoal background (hex 0a0a0a), uniform and calm. Precise thin "
    "luminous vector linework with soft bloom. Restrained palette: phosphor lime-green for "
    "deterministic / machine / rule-bound elements, soft violet for AI / LLM / reasoning elements, "
    "muted cool slate for neutral structure, a single warm amber accent used sparingly. Isometric "
    "or clean schematic abstract forms, blueprint-meets-terminal aesthetic, subtle fine film grain, "
    "generous negative space, cinematic shallow depth of field, premium and quiet. Absolutely NO "
    "text, NO words, NO numbers, NO letters, NO captions, NO labels, NO UI chrome anywhere."
)

JOBS = [
    ("fig_hero.png",
     "A single luminous knowledge-graph rendered as a constellation of glowing violet nodes and thin "
     "light threads, shaped loosely like a brain, floating in vast dark space; from it one calm clean "
     "thread reaches toward a small softly glowing conversational orb in the foreground. Sense of a "
     "vast intelligence feeding a small calm interface."),
    ("fig_problem_bloat.png",
     "Two glass vessels in the dark side by side: the left one violently overstuffed and overflowing "
     "with tangled glowing wires and crammed shapes, straining and over-bright; the right one lean and "
     "almost empty holding just three neatly glowing essential tokens. A study in too-much versus just-"
     "enough."),
    ("fig_state_machine.png",
     "A vertical lifecycle ring of five glowing document tiles connected by directional luminous arcs, "
     "each tile lit at a different brightness to suggest a different state; small green padlock glyphs "
     "sit on the arcs between tiles as gate-conditions. Clean isometric, like a state diagram made of light."),
    ("fig_p2p_graph.png",
     "Four distinct glowing document-node cards arranged left to right in the dark, joined by bright "
     "directional edges into a pipeline; isometric, each node a thin-outlined floating tile, the edges "
     "thin beams of light. A procurement pipeline as a graph of light."),
    ("fig_two_agents.png",
     "Two abstract minimalist agent figures made of thin glowing outlines facing each other across a "
     "dark gap; the left figure (violet aura) hands a single folded glowing file across to the right "
     "figure (green aura), the file mid-air emitting light at the handoff point."),
    ("fig_finder_locate.png",
     "A vast dark grid wall of thousands of faint identical filing cards receding into depth; one thin "
     "precise spotlight beam picks out exactly ONE card and makes it glow bright green, all the others "
     "stay dim. Locating one file without disturbing the rest."),
    ("fig_resolver_prism.png",
     "A single bright beam of violet light entering a clean triangular glass prism floating in the dark "
     "and splitting into three distinct separated luminous rays fanning out — three resolutions. Elegant, "
     "scientific, high contrast."),
    ("fig_slot_view.png",
     "A huge dark dense monolith block of faint data rows; a single thin translucent panel of only a few "
     "brightly glowing rows is being lifted cleanly out of it, while the giant monolith stays dark and "
     "untouched. Extracting a thin slice from a massive whole."),
    ("fig_determinism_vs_llm.png",
     "A split composition on black: the left half precise green clockwork gears meshing in perfect "
     "mechanical order; the right half a soft probabilistic violet nebula cloud, diffuse and glowing. "
     "Determinism versus reasoning, side by side, equal billing."),
    ("fig_executioner.png",
     "A precise green automaton-machine running a token along a straight illuminated track past a row of "
     "evenly spaced mechanical step-gates, gears turning, everything crisp and rule-bound, no clouds, no "
     "softness. Deterministic execution as clockwork."),
    ("fig_composite_chain.png",
     "A horizontal chain of three glowing gateway arches linked in sequence across the dark, each arch a "
     "guarded threshold; a single bright token passes through them left to right, leaving a light trail. "
     "Sequenced journeys with guards."),
    ("fig_context_window.png",
     "A single softly illuminated minimalist workbench surface in a dark room holding only a few neatly "
     "arranged glowing essential tools; in the shadowy background a giant blueprint scroll stays rolled "
     "up and dark, deliberately unused. Only the essentials are on the bench."),
    ("fig_memory_strata.png",
     "Three stacked horizontal layers of glowing translucent strata in the dark — a thin volatile bright "
     "top layer, a steady middle layer, a deep durable base layer — like illuminated geological tiers of "
     "memory, faint particles drifting between them."),
    ("fig_authorization.png",
     "A figure of thin glowing outline presenting a single bright credential card at a tall narrow access "
     "gate in the dark; the gate threshold glows amber, deciding whether to open. Quiet, consequential."),
    ("fig_audit_loop.png",
     "A large glowing magnifier lens sweeping across a grid of faint document tiles in the dark; a few "
     "tiles under and behind the lens flag with a soft amber-red glow while the rest stay neutral. An "
     "audit sweep flagging exceptions."),
    ("fig_ranking_top5.png",
     "A cluster of many faint supplier tokens in the dark, out of which exactly five rise and lift "
     "upward glowing bright green on thin light pillars, ranked by height, the rest staying low and dim. "
     "A top-five selection emerging from the crowd."),
    ("fig_brain_chia_contract.png",
     "A clean vertical division of a dark frame: on the left a precise violet graph-and-rulebook lattice "
     "(the source of truth); on the right a glowing green running engine of gears; a single thin bright "
     "line crosses the divide handing one glowing file from left to right."),
    ("fig_journeys_branching.png",
     "Many thin glowing light-tracks emerging from a single bright origin point and branching outward "
     "into the dark like a fan of diverging rails, a few of the tracks brighter than the others. The "
     "space of possible journeys."),
]


def gen(name, prompt, retries=3):
    out = OUT / name
    if out.exists() and out.stat().st_size > 9000:
        return f"skip {name}"
    full = f"{STYLE}\n\nSCENE: {prompt}"
    for attempt in range(retries):
        try:
            client = genai.Client(api_key=KEY)
            r = client.models.generate_content(
                model="gemini-3-pro-image-preview",
                contents=[full],
                config=types.GenerateContentConfig(response_modalities=["IMAGE", "TEXT"]),
            )
            for part in r.candidates[0].content.parts:
                if part.inline_data and part.inline_data.mime_type.startswith("image"):
                    out.write_bytes(part.inline_data.data)
                    return f"ok {name}"
        except Exception as e:
            if attempt == retries - 1:
                return f"ERR {name}: {str(e)[:90]}"
            time.sleep(2 * (attempt + 1))
    return f"FAIL {name}"


done = fails = 0
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
    futures = [ex.submit(gen, n, p) for n, p in JOBS]
    for fut in concurrent.futures.as_completed(futures):
        r = fut.result(); done += 1
        if r.startswith(("ERR", "FAIL")): fails += 1
        print(f"[{done}/{len(JOBS)}] {r}  (fails={fails})", flush=True)
print(f"DONE. {done} processed, {fails} failed.")
