#!/usr/bin/env python3
"""Assemble the Context Engineering of the Chia Chatbot tutorial — a card-hub SPA with
light/dark themes. The master workflow diagram leads; each topic is a navigable card.
SVG schematics are theme-aware (CSS vars). Journeys render as HTML (no truncation).
Reads _build/content.json. Re-runnable."""
import json, html, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "_build" / "content.json"
OUT = ROOT / "index.html"

def esc(s): return html.escape(str(s if s is not None else ""))

# ---- pedagogical colour roles (resolved per-theme via CSS vars) ----
V = {k: f"var(--{k})" for k in
     ["bg","panel","panel2","border","text","muted","faint","green","violet","amber","blue","red"]}
TONE = {"llm": V["violet"], "deterministic": V["green"], "user": V["amber"],
        "service": V["blue"], "key": V["green"], "neutral": V["muted"]}
ACTOR = {"User": V["amber"], "Agent 1": V["violet"], "Brain SDK": V["violet"],
         "Finder": V["blue"], "Resolver": V["violet"], "Executioner": V["green"], "Ramco API": V["blue"],
         "Handoff": V["violet"]}

# ============================= tiny SVG DSL (theme-aware) =============================
DEFS = ('<defs><marker id="ar" markerWidth="9" markerHeight="9" refX="7.5" refY="3" '
        'orient="auto"><path d="M0,0 L8,3 L0,6 Z" fill="context-stroke"/></marker></defs>')

def svg_open(w, h):
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" '
            f'class="schematic" style="font-family:\'JetBrains Mono\',monospace">{DEFS}')

def panel(x, y, w, h, color=None, dash=False, fill=None, sw=1.4, rx=12):
    color = color or V["border"]; fill = fill or V["panel"]
    d = ";stroke-dasharray:4 4" if dash else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
            f'style="fill:{fill};stroke:{color};stroke-width:{sw}{d}"/>')

def box(x, y, w, h, title, sub="", color=None, rx=9, fs=13):
    color = color or V["border"]; cx = x + w/2
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
         f'style="fill:{V["panel2"]};stroke:{color};stroke-width:1.4"/>')
    if sub:
        s += (f'<text x="{cx}" y="{y+h/2-4}" text-anchor="middle" '
              f'style="fill:{V["text"]};font-size:{fs}px;font-weight:600">{esc(title)}</text>')
        s += (f'<text x="{cx}" y="{y+h/2+13}" text-anchor="middle" '
              f'style="fill:{V["muted"]};font-size:10.5px">{esc(sub)}</text>')
    else:
        s += (f'<text x="{cx}" y="{y+h/2+1}" text-anchor="middle" dominant-baseline="middle" '
              f'style="fill:{V["text"]};font-size:{fs}px;font-weight:600">{esc(title)}</text>')
    return s

def chip(x, y, label, color, w=None, h=22, fs=10.5):
    w = w or (len(label)*7.0 + 20)
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{h}" rx="{h/2}" '
            f'style="fill:none;stroke:{color};stroke-width:1.2"/>'
            f'<text x="{x+w/2:.0f}" y="{y+h/2+1}" text-anchor="middle" dominant-baseline="middle" '
            f'style="fill:{color};font-size:{fs}px">{esc(label)}</text>')

def txt(x, y, s, color=None, fs=11, anchor="start", weight="400", italic=False):
    color = color or V["muted"]
    st = f"fill:{color};font-size:{fs}px;font-weight:{weight}"
    if italic: st += ";font-style:italic"
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" style="{st}">{esc(s)}</text>'

def line(x1, y1, x2, y2, color=None, marker=True, w=1.4, dash=False):
    color = color or V["faint"]
    d = ";stroke-dasharray:5 4" if dash else ""
    m = ' marker-end="url(#ar)"' if marker else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" style="stroke:{color};stroke-width:{w}{d}"{m}/>'

def vlabel(x, y, s, color=None, fs=9.5):
    return txt(x, y, s, color or V["muted"], fs, anchor="middle", italic=True)

def dot(cx, cy, r, color): return f'<circle cx="{cx}" cy="{cy}" r="{r}" style="fill:{color}"/>'

# ============================= signature schematics =============================
def s_master():
    W, H = 960, 600
    s = svg_open(W, H)
    # legend — binary: deterministic vs non-deterministic (the LLM)
    s += dot(24, 22, 4, V["green"]) + txt(34, 26, "deterministic", V["green"], 11)
    s += dot(200, 22, 4, V["violet"]) + txt(210, 26, "non-deterministic (the LLM)", V["violet"], 11)
    # row 1
    s += '<g class="node-hot" data-node="user">' + box(40, 64, 180, 64, "USER QUERY", "natural language", V["green"]) + '</g>'
    s += txt(40, 150, '“Raise a PO on supplier', V["faint"], 10.5)
    s += txt(40, 165, '  S001 for 100 of ITEM-100”', V["faint"], 10.5)
    s += '<g class="node-hot" data-node="agent1">' + box(320, 66, 190, 60, "AGENT 1 · intent", "calls Brain SDK", V["green"]) + '</g>'
    s += line(220, 96, 318, 96, V["faint"])
    s += line(510, 96, 588, 96, V["faint"]); s += vlabel(549, 88, "journey?", V["muted"])
    # brain sdk — NON-DETERMINISTIC
    s += ('<g class="node-hot" data-node="brain">'
          + panel(590, 56, 330, 96, V["violet"], rx=10)
          + txt(608, 82, "BRAIN SDK", V["violet"], 13, weight="700")
          + txt(608, 104, "knowledge graph · state machine", V["violet"], 10)
          + txt(608, 122, "selects journey + attaches guards", V["muted"], 10)
          + txt(608, 140, "single → one file · composite → files + order + map", V["muted"], 9)
          + '</g>')
    s += ('<g class="jr-hotspot" role="button" tabindex="0">'
          '<rect x="760" y="158" width="182" height="60" rx="6" style="fill:transparent;cursor:pointer"/>'
          + line(755, 152, 755, 226, V["faint"])
          + f'<text x="770" y="186" style="fill:{V["violet"]};font-size:9.5px;font-style:italic;text-decoration:underline;cursor:pointer">returns journey id(s)</text>'
          + f'<text x="770" y="201" style="fill:{V["violet"]};font-size:8px;cursor:pointer">▸ click: format + handoff</text>'
          + '</g>')
    # agent 2 container
    s += panel(300, 232, 620, 252, V["border"], rx=14, fill=V["panel"])
    s += txt(320, 256, "AGENT 2", V["text"], 12, weight="700")
    s += txt(386, 256, "· three tools, in order", V["muted"], 10.5)
    # finder — DETERMINISTIC
    s += '<g class="node-hot" data-node="finder">' + box(322, 274, 170, 66, "1 · FINDER", "locate JSON in DB", V["green"]) + '</g>'
    s += txt(330, 358, "returns a handle —", V["faint"], 9.5)
    s += txt(330, 371, "does NOT load the file", V["faint"], 9.5)
    # resolver — NON-DETERMINISTIC
    s += ('<g class="node-hot" data-node="resolver">'
          + panel(516, 274, 182, 134, V["violet"], rx=9, fill=V["panel2"])
          + txt(534, 296, "2 · RESOLVER", V["violet"], 13, weight="700")
          + txt(534, 320, "a) slots → values", V["text"], 10.5)
          + txt(534, 340, "b) which algorithm", V["text"], 10.5)
          + txt(534, 360, "c) authorization", V["text"], 10.5)
          + txt(534, 388, "may ask the user · LLM inside", V["violet"], 9)
          + '</g>')
    # executioner — DETERMINISTIC
    s += '<g class="node-hot" data-node="exec">' + box(722, 274, 178, 66, "3 · EXECUTIONER", "deterministic", V["green"]) + '</g>'
    s += txt(730, 358, "runs the algorithm as a tool", V["faint"], 9.5)
    s += txt(730, 371, "· NO LLM", V["green"], 9.5)
    s += line(492, 307, 514, 307, V["faint"]); s += txt(503, 301, "handle", V["faint"], 8.5, anchor="middle")
    s += line(698, 307, 720, 307, V["faint"])
    # thin slot view — deterministic data the Resolver reads via the handle
    s += '<g class="node-hot" data-node="slotview">' + box(470, 420, 270, 40, "thin slot view", "slots + descriptions + lookup svc only", V["green"], fs=11) + '</g>'
    s += line(607, 408, 607, 418, V["faint"], dash=True)
    s += txt(605, 478, "Resolver reads only this — the 197-slot JSON stays in the DB", V["faint"], 9, anchor="middle")
    # executioner -> apis
    s += line(811, 340, 811, 502, V["green"])
    s += '<g class="node-hot" data-node="api">' + box(716, 502, 204, 60, "RAMCO APIs", "CreatePO · ApprovePO …", V["green"]) + '</g>'
    s += txt(716, 586, "journey output → field map → next journey", V["green"], 10)
    # context window — a thin mirror (the ledger/algorithm body do NOT live here)
    s += ('<g class="node-hot" data-node="ctx">'
          + panel(40, 498, 600, 86, V["border"], dash=True, fill=V["panel2"], rx=10)
          + txt(56, 520, "CONTEXT WINDOW", V["text"], 10.5, weight="700")
          + txt(186, 520, "· a thin mirror, not the home", V["muted"], 9.5)
          + txt(56, 540, "recent turns · memory · Brain return (ids + map + order)", V["muted"], 10)
          + txt(56, 556, "slot SNAPSHOT (mirror of the ledger) · algorithm NAME · auth", V["muted"], 10)
          + txt(56, 574, "OUT: full journey JSON · algorithm body · the live ledger → session state", V["red"], 10)
          + '</g>')
    return s + "</svg>"

def s_llm_map():
    W, H = 960, 210
    s = svg_open(W, H)
    s += txt(30, 30, "WHERE THE LLM LIVES — exactly two touchpoints", V["text"], 12, weight="700")
    items = [("Agent 1", "Brain-SDK journey selection", V["violet"], True, 30, 290),
             ("Resolver", "slot reasoning · algorithm · converse", V["violet"], True, 350, 290),
             ("Finder", "locate only", V["blue"], False, 670, 120),
             ("Executioner", "run the algorithm", V["green"], False, 802, 120)]
    for name, sub, col, isllm, x, w in items:
        s += box(x, 62, w, 64, name, sub, col)
        s += txt(x+w/2, 148, "LLM" if isllm else "deterministic", col, 10, anchor="middle")
    s += txt(30, 192, "Everything else — locating files, branching, defaults, commits, looping — is deterministic code.", V["faint"], 10.5)
    return s + "</svg>"

def s_state_machine():
    W, H = 960, 256
    s = svg_open(W, H)
    states = [("Draft", "saved, incomplete"), ("Fresh", "ready to approve"),
              ("Open", "approved · receive"), ("Amended", "reopened"), ("Closed", "received/invoiced")]
    cols = [V["muted"], V["green"], V["amber"], V["blue"], V["faint"]]
    edges = ["complete", "approve", "amend", "receive / invoice"]
    x, y, bw, gap = 24, 96, 158, 30
    for i, (st, sub) in enumerate(states):
        s += box(x, y, bw, 58, st, sub, cols[i])
        if i < len(states)-1:
            s += line(x+bw, y+29, x+bw+gap, y+29, V["faint"])
            s += vlabel(x+bw+gap/2, y+20, edges[i], V["muted"])
            s += txt(x+bw+gap/2, y+48, "⛓ guard", V["green"], 8, anchor="middle")
        x += bw + gap
    s += txt(24, 40, "THE PO LIFECYCLE", V["text"], 12, weight="700")
    s += txt(24, 58, "the state — not the screen — decides which transition is legal next", V["muted"], 10.5)
    s += txt(24, 206, "approve_po  guard:  PO.state == Fresh", V["green"], 11)
    s += txt(24, 226, "create_po_from_pr  guard:  PR.state == Approved  AND  uncovered_qty > 0", V["green"], 11)
    return s + "</svg>"

def s_p2p_graph():
    W, H = 960, 230
    s = svg_open(W, H)
    nodes = [("PR", "Draft·Fresh·Approved", 40), ("PO", "Draft·Fresh·Open·Amended", 290),
             ("GR", "Draft·Fresh·Received", 580), ("Invoice", "Posted·Matched", 820)]
    y = 82
    for name, st, x in nodes:
        s += box(x, y, 120, 64, name, "", V["violet"], fs=15)
        s += txt(x+60, y+82, st, V["faint"], 9, anchor="middle")
    for x1, x2, lab in [(160, 290, "create_po_from_pr"), (410, 580, "goods_receipt"), (700, 820, "supplier_invoice")]:
        s += line(x1, y+32, x2-2, y+32, V["green"])
        s += vlabel((x1+x2)/2, y+22, lab, V["green"])
        s += vlabel((x1+x2)/2, y+50, "⛓ guard", V["muted"], 8)
    s += txt(40, 36, "THE PROCURE-TO-PAY GRAPH", V["text"], 12, weight="700")
    s += txt(40, 54, "a handful of document nodes; each edge is a journey carrying a state guard", V["muted"], 10.5)
    s += txt(40, 208, "intra-node edge = a transition inside one document    ·    inter-node edge = consume one document to produce another", V["faint"], 10)
    return s + "</svg>"

def s_brain_return():
    W, H = 960, 250
    s = svg_open(W, H)
    s += txt(30, 32, "WHAT THE BRAIN SDK HANDS BACK", V["text"], 12, weight="700")
    s += box(30, 58, 250, 60, "SINGLE journey", "one file · po_create_direct", V["violet"])
    s += txt(30, 142, "“create a PO for S001”", V["faint"], 10)
    s += panel(360, 52, 560, 184, V["violet"], rx=12, fill=V["panel"])
    s += txt(378, 74, "COMPOSITE — the Brain writes the chain + order", V["violet"], 11, weight="700")
    s += box(378, 88, 124, 44, "approve_pr", "", V["violet"], fs=11)
    s += box(566, 88, 124, 44, "create_po", "", V["violet"], fs=11)
    s += box(754, 88, 124, 44, "approve_po", "", V["violet"], fs=11)
    s += line(502, 110, 564, 110, V["violet"]); s += txt(533, 104, "field", V["green"], 8.5, anchor="middle"); s += txt(533, 113, "map", V["green"], 8.5, anchor="middle")
    s += line(690, 110, 752, 110, V["violet"])
    s += txt(378, 160, "+ connections (edges)   + field mapping   + execution order", V["green"], 10.5)
    s += txt(378, 182, "ordered by state transitions — PR must be Approved", V["muted"], 10)
    s += txt(378, 198, "before the PR→PO link's guard passes", V["muted"], 10)
    s += txt(378, 222, "“approve PR 4685 and create a PO …”", V["faint"], 10)
    return s + "</svg>"

def s_resolver():
    W, H = 960, 330
    s = svg_open(W, H)
    s += txt(30, 30, "THE RESOLVER — three resolutions over one thin slot view", V["text"], 12, weight="700")
    s += box(30, 60, 150, 50, "user query", "", V["amber"])
    s += box(30, 122, 150, 50, "thin slot view", "from Finder", V["blue"])
    lanes = [("a · SLOTS → VALUES", "map slot_id → value · validate", "surface in-journey gates · keyword+LLM", 64),
             ("b · WHICH ALGORITHM", "one file, ≥1 algorithm", "bulk vs full-detail · user intent picks", 146),
             ("c · AUTHORIZATION", "call user-access service", "may this user approve? · surface verdict", 228)]
    for title, r1, r2, y in lanes:
        s += panel(250, y, 380, 68, V["violet"], rx=9, fill=V["panel2"], sw=1.3)
        s += txt(266, y+22, title, V["violet"], 11, weight="700")
        s += txt(266, y+40, r1, V["muted"], 9.5)
        s += txt(266, y+56, r2, V["muted"], 9.5)
        s += line(182, 135, 248, y+34, V["faint"])
    s += panel(690, 92, 230, 150, V["green"], rx=11, fill=V["panel"], sw=1.5)
    s += txt(706, 116, "RESOLVER OUTPUT", V["green"], 11, weight="700")
    s += txt(706, 140, "• slot ledger", V["text"], 10.5)
    s += txt(706, 160, "• chosen algorithm", V["text"], 10.5)
    s += txt(706, 180, "• authorization verdict", V["text"], 10.5)
    s += txt(706, 208, "ready for the Executioner", V["faint"], 9.5)
    for y in (106, 186, 266): s += line(632, y, 688, 167, V["violet"])
    s += txt(30, 302, "The only deep-reasoning surface besides Agent 1. Gemini 3 Pro lives here; it may converse with the user.", V["faint"], 10)
    return s + "</svg>"

def s_slot_view():
    W, H = 960, 300
    s = svg_open(W, H)
    s += txt(30, 30, "THE CENTRAL TRICK — extract a thin slot view, never load the file", V["text"], 12, weight="700")
    s += panel(30, 56, 250, 210, V["border"], rx=10, fill=V["panel2"])
    s += txt(155, 80, "po_create_direct.json", V["muted"], 10.5, anchor="middle")
    for i, t in enumerate(["197 slots", "146 tools", "493 rules", "variants · flow", "termination …"]):
        s += txt(50, 110+i*26, t, V["faint"], 11)
    s += txt(155, 252, "stays in the database", V["red"], 10, anchor="middle")
    s += box(330, 130, 150, 60, "extract_slots()", "python", V["green"])
    s += line(280, 160, 328, 160, V["faint"])
    s += panel(540, 56, 370, 210, V["blue"], rx=10, fill=V["panel2"], sw=1.4)
    s += txt(558, 80, "thin slot view  →  into context", V["blue"], 10.5)
    for i, r in enumerate(["supplier_code  · lookup: supplier_svc", "item_code      · lookup: item_svc",
                           "quantity       · user_entry", "need_date      · user_entry", "po_type        · 1=General (default)"]):
        s += txt(558, 110+i*26, r, V["text"], 10.5)
    s += line(480, 160, 538, 160, V["blue"])
    s += txt(558, 250, "only slot_id + description + lookup service", V["muted"], 10)
    return s + "</svg>"

def s_two_algorithms():
    W, H = 960, 250
    s = svg_open(W, H)
    s += txt(30, 30, "DISAMBIGUATION 1 — two algorithms inside one file", V["text"], 12, weight="700")
    s += box(30, 58, 156, 50, "user: “approve PO”", "", V["amber"], fs=11)
    s += box(226, 52, 230, 62, "approve.json", "ONE file · TWO algorithms", V["violet"])
    s += line(186, 83, 224, 83, V["amber"])
    s += txt(226, 136, "① handoff first (both inside)", V["violet"], 10)
    s += box(506, 42, 210, 40, "A · Bulk approve", "", V["green"], fs=11)
    s += box(506, 94, 210, 40, "B · Approve, full detail", "", V["green"], fs=11)
    s += line(456, 73, 504, 62, V["violet"]); s += line(456, 93, 504, 114, V["violet"])
    s += box(752, 68, 178, 50, "Resolver asks user", "② intent picks one", V["amber"])
    s += line(716, 62, 750, 66, V["amber"]); s += line(716, 114, 750, 108, V["amber"])
    s += txt(30, 210, "The handoff (Brain → Chia) happens FIRST, with both algorithms already in the file.", V["muted"], 10.5)
    s += txt(30, 230, "Only AFTER the file is in hand does Chia ask which the user means. User intent selects the algorithm.", V["muted"], 10.5)
    return s + "</svg>"

def s_create_approve():
    W, H = 960, 250
    s = svg_open(W, H)
    s += txt(30, 30, "DISAMBIGUATION 2 — one algorithm + a termination criterion", V["text"], 12, weight="700")
    s += box(30, 60, 220, 56, "create_po", "collect → fire → save", V["green"])
    s += line(250, 88, 300, 88, V["green"])
    s += box(300, 56, 210, 64, "termination criterion", "approve now / separately?", V["amber"])
    s += box(300, 152, 210, 48, "Resolver · authorization", "user-access service", V["violet"])
    s += line(405, 152, 405, 122, V["violet"])
    s += box(560, 36, 360, 44, "“approve now” + authorized → create-and-approve INLINE", "", V["green"], fs=10.5)
    s += box(560, 92, 360, 44, "“approve separately” → load the approve journey", "", V["blue"], fs=10.5)
    s += line(510, 78, 558, 58, V["green"]); s += line(510, 100, 558, 114, V["blue"])
    s += txt(560, 158, "The second (approve) journey is loaded ONLY if the user defers —", V["muted"], 10)
    s += txt(560, 174, "nothing extra is loaded when “approve now” is chosen.", V["muted"], 10)
    s += txt(30, 218, "Whether the user MAY approve here is a user-level decision — the Brain does not make it; the Resolver does.", V["amber"], 10.5)
    return s + "</svg>"

def s_executioner():
    W, H = 960, 230
    s = svg_open(W, H)
    s += txt(30, 30, "THE EXECUTIONER — the algorithm is the tool (it never enters context)", V["text"], 12, weight="700")
    s += box(30, 64, 150, 56, "slot ledger", "from Resolver", V["violet"])
    steps = ["validate header", "stage each line", "apply defaults", "commit", "read back PO"]
    x = 232
    for i, st in enumerate(steps):
        s += box(x, 64, 120, 56, f"step {i+1}", st, V["green"], fs=11)
        if i < len(steps)-1: s += line(x+120, 92, x+140, 92, V["green"])
        x += 140
    s += line(180, 92, 230, 92, V["faint"])
    s += txt(30, 160, "deterministic · NO LLM · the rule list runs as code outside the window — the model never reads it", V["green"], 10.5)
    s += txt(30, 186, "each step writes updated slots back into context; the final step fires the Ramco APIs", V["muted"], 10.5)
    s += txt(30, 212, "journey output  →  field map  →  next journey (the same two-agent framework runs again)", V["blue"], 10.5)
    return s + "</svg>"

def s_composite():
    W, H = 960, 300
    s = svg_open(W, H)
    s += txt(30, 30, "COMPOSITE — each journey runs the full two-agent loop; the field map carries state forward", V["text"], 12, weight="700")
    for name, x in [("approve_pr", 30), ("create_po", 360), ("approve_po", 690)]:
        s += panel(x, 70, 240, 120, V["violet"], rx=11, fill=V["panel"])
        s += txt(x+16, 94, name, V["violet"], 12, weight="700")
        s += chip(x+16, 108, "Agent 1", V["violet"], 66, 18, 9)
        s += chip(x+88, 108, "Finder", V["blue"], 58, 18, 9)
        s += chip(x+16, 134, "Resolver", V["violet"], 72, 18, 9)
        s += chip(x+94, 134, "Executioner", V["green"], 88, 18, 9)
        s += txt(x+16, 176, "guard checked before run", V["faint"], 8.5)
    s += box(360, 214, 240, 44, "Select Standard Supplier", "mid-journey service · surfaced by Resolver", V["blue"], fs=11)
    s += line(480, 214, 480, 192, V["blue"])
    s += line(270, 120, 358, 120, V["green"]); s += txt(314, 112, "pr_no → prcov_pr_no", V["green"], 8, anchor="middle"); s += txt(314, 132, "supplier · lines", V["green"], 8, anchor="middle")
    s += line(600, 120, 688, 120, V["green"]); s += txt(644, 112, "po_no", V["green"], 8, anchor="middle")
    s += txt(30, 285, "PR must reach Approved before the PR→PO link's guard passes. The user re-enters nothing.", V["muted"], 10.5)
    return s + "</svg>"

def s_context_window():
    W, H = 960, 336
    s = svg_open(W, H)
    s += txt(30, 30, "WHAT LIVES IN THE CHIA CONTEXT WINDOW", V["text"], 12, weight="700")
    s += panel(30, 56, 560, 256, V["green"], rx=12, fill=V["panel"], sw=1.5)
    s += txt(48, 80, "IN CONTEXT", V["green"], 11, weight="700")
    ins = [("system frame", V["text"]), ("conversation / user turns", V["amber"]),
           ("memory (profile · prefs · skill cache)", V["text"]),
           ("Brain return: journey ids + connections", V["violet"]),
           ("            + field map + order  (not the JSON)", V["muted"]),
           ("Resolver: slot ledger", V["violet"]),
           ("        + chosen algorithm + authorization", V["muted"]),
           ("Executioner: running slot updates", V["green"]),
           ("field-mapped journey output", V["green"])]
    for i, (t, col) in enumerate(ins):
        s += dot(56, 104+i*22, 2.5, col)
        s += txt(68, 108+i*22, t, col, 10.5)
    s += panel(620, 56, 310, 160, V["red"], rx=12, fill=V["panel2"], dash=True, sw=1.4)
    s += txt(638, 80, "KEPT OUT", V["red"], 11, weight="700")
    for i, t in enumerate(["the full journey JSON", "(197 slots · 146 tools · 493 rules)", "the algorithm body / rule list"]):
        s += txt(638, 110+i*26, "✕ " + t, V["muted"], 10.5)
    s += txt(638, 196, "they run as tools, not as text", V["faint"], 9.5)
    s += box(620, 244, 310, 60, "the result", "small, predictable, auditable context", V["green"])
    return s + "</svg>"

def s_memory():
    W, H = 960, 330
    s = svg_open(W, H)
    s += txt(30, 30, "A TIERED MEMORY FOR CHIA", V["text"], 12, weight="700")
    tiers = [
        ("SHORT-TERM · working memory", "slot ledger · conversation turns (this session)", V["amber"], "ephemeral — cleared when the journey ends", 56),
        ("LONG-TERM · per-user profile", "cached access level · supplier/item prefs (“our usual vendor” → S001)", V["blue"], "durable — persists across sessions", 148),
        ("SKILL CACHE", "resolved composite chains, keyed by intent", V["green"], "shared — re-validated when the Brain version changes", 240),
    ]
    for title, sub, col, ret, y in tiers:
        s += panel(30, y, 640, 78, col, rx=11, fill=V["panel2"], sw=1.5)
        s += txt(48, y+26, title, col, 11.5, weight="700")
        s += txt(48, y+48, sub, V["text"], 10.5)
        s += txt(48, y+67, ret, V["faint"], 9.5)
    s += panel(700, 56, 230, 262, V["border"], rx=11, fill=V["panel"])
    s += txt(718, 82, "EACH TURN", V["text"], 10.5, weight="700")
    s += txt(718, 104, "the context window", V["muted"], 10)
    s += txt(718, 119, "pulls from all three:", V["muted"], 10)
    s += txt(718, 150, "• working → live ledger", V["amber"], 10)
    s += txt(718, 180, "• profile → who + access", V["blue"], 10)
    s += txt(718, 210, "• cache → skip re-asking", V["green"], 10)
    s += txt(718, 224, "  the graph", V["green"], 10)
    s += txt(718, 286, "semantic (durable) vs", V["faint"], 9)
    s += txt(718, 300, "episodic (this session)", V["faint"], 9)
    return s + "</svg>"

def s_why():
    W, H = 960, 296
    s = svg_open(W, H)
    s += txt(30, 30, "TWO WAYS TO BUILD CHIA", V["text"], 12, weight="700")
    s += panel(30, 56, 430, 200, V["red"], rx=12, fill=V["panel2"], sw=1.4)
    s += txt(48, 82, "NAIVE — an LLM in every node", V["red"], 11.5, weight="700")
    for i, t in enumerate(["an LLM decides every step", "the whole journey JSON in the prompt",
                           "  (197 slots · 146 tools · 493 rules)", "re-read on every turn",
                           "→ bloated · costly · slow · non-deterministic"]):
        s += txt(48, 112+i*27, t, V["red"] if i == 4 else V["muted"], 10.5)
    s += panel(500, 56, 430, 200, V["green"], rx=12, fill=V["panel2"], sw=1.5)
    s += txt(518, 82, "ENGINEERED — LLM at two points", V["green"], 11.5, weight="700")
    for i, t in enumerate(["only Brain-select + Resolver reason", "Finder locates · Executioner runs code",
                           "the Resolver reads a thin slot view", "the algorithm runs as a tool, outside context",
                           "→ small · cheap · fast · auditable"]):
        s += txt(518, 112+i*27, t, V["green"] if i == 4 else V["muted"], 10.5)
    s += txt(30, 284, "Context engineering = decide exactly what enters the window. This whole document is that decision, made explicit.", V["faint"], 10)
    return s + "</svg>"

def s_state_storage():
    W, H = 980, 672
    s = svg_open(W, H)
    s += txt(30, 30, "WHERE STATE LIVES — the LLM context vs the session store vs the journey-file DB", V["text"], 12.5, weight="700")
    # ① CONTEXT (ephemeral)
    s += panel(40, 50, 900, 122, V["violet"], dash=True, fill=V["panel2"])
    s += txt(58, 74, "① LLM CONTEXT / PROMPT", V["violet"], 12, weight="700")
    s += txt(248, 74, "ephemeral · rebuilt on every model call · discarded after", V["muted"], 10)
    s += chip(58, 92, "system frame", V["muted"], 100, 22, 10)
    s += chip(166, 92, "recent turns", V["amber"], 100, 22, 10)
    s += chip(274, 92, "slot snapshot — a mirror of the ledger", V["violet"], 256, 22, 10)
    s += chip(538, 92, "Brain return: ids + map + order", V["violet"], 212, 22, 10)
    s += txt(58, 140, "kept OUT of context:  the full journey JSON  ·  the algorithm body  ·  the full ledger history", V["red"], 10)
    # projection arrow ② -> ①
    s += line(150, 250, 150, 174, V["green"])
    s += txt(166, 206, "projected each turn", V["green"], 9.5, italic=True)
    s += txt(166, 219, "① is a thin render of ② — not the home", V["faint"], 9)
    # ② SESSION / THREAD STATE (durable)
    s += panel(40, 250, 900, 192, V["green"], fill=V["panel"], sw=1.6)
    s += txt(58, 274, "② SESSION / THREAD STATE", V["green"], 12, weight="700")
    s += txt(300, 274, "keyed by conv_id · Redis between turns · a DB for durability & audit", V["muted"], 10)
    s += panel(58, 290, 386, 62, V["green"], fill=V["panel2"], sw=1.5, rx=9)
    s += txt(74, 314, "▣ SLOT LEDGER", V["green"], 11.5, weight="700")
    s += txt(74, 336, "{ slot_id → value · source · status }", V["text"], 10.5)
    s += txt(458, 314, "← the slot ledger LIVES here", V["green"], 10.5)
    s += txt(458, 332, "every writer converges here:", V["faint"], 9)
    s += txt(458, 345, "user · lookup · default · computed · field-map", V["faint"], 9)
    s += chip(58, 372, "conversation history", V["amber"], 158, 22, 10)
    s += chip(224, 372, "memory · profile · prefs · skill cache", V["muted"], 250, 22, 10)
    s += chip(482, 372, "chosen algorithm", V["violet"], 138, 22, 10)
    s += chip(628, 372, "auth verdict", V["violet"], 104, 22, 10)
    s += chip(740, 372, "journey cursor", V["muted"], 128, 22, 10)
    s += txt(58, 420, "survives turns · prompt truncation / summarization · process restarts", V["faint"], 9.5)
    # ③ -> ② thin slot view
    s += line(330, 470, 330, 444, V["blue"], dash=True)
    s += txt(344, 462, "only a thin slot view crosses up — the full file stays put", V["blue"], 9)
    # ③ JOURNEY-FILE DB (static)
    s += panel(40, 472, 560, 158, V["blue"], fill=V["panel"], sw=1.5)
    s += txt(58, 496, "③ JOURNEY-FILE DB", V["blue"], 12, weight="700")
    s += txt(232, 496, "static · the Brain's file store", V["muted"], 10)
    s += panel(58, 510, 524, 42, V["border"], fill=V["panel2"], rx=8)
    s += txt(74, 536, "po_create_direct.json — 197 slots · 146 tools · 493 rules", V["text"], 10.5)
    s += txt(58, 574, "+ approve_po.json · gr_create.json · fetch_invoice.json · …", V["muted"], 10)
    s += txt(58, 600, "the FULL JSON lives here — it NEVER enters the context window", V["red"], 10)
    s += txt(58, 620, "(Finder returns only a handle; Resolver reads only the thin slot view)", V["faint"], 9)
    # orchestrator / actors
    s += panel(620, 472, 320, 158, V["border"], fill=V["panel"])
    s += txt(638, 496, "THE ORCHESTRATOR", V["text"], 11.5, weight="700")
    s += txt(638, 512, "Chia runtime · holds ② in RAM during a turn", V["muted"], 9.5)
    s += dot(648, 532, 3, V["blue"]); s += txt(660, 535, "Finder → ③  locate handle (no load)", V["blue"], 9.5)
    s += dot(648, 554, 3, V["violet"]); s += txt(660, 557, "Resolver → ③ slot view · → ② write slots", V["violet"], 9.5)
    s += dot(648, 576, 3, V["green"]); s += txt(660, 579, "Executioner → ② read ledger · → Ramco API", V["green"], 9.5)
    s += txt(638, 606, "the model reads ① only — never ② or ③ directly", V["faint"], 9.5)
    s += txt(30, 656, "PER TURN:  load ② → mutate the ledger in RAM → project a thin view into ① → call the model → save ② back.", V["text"], 10, weight="600")
    return s + "</svg>"

def s_composite_hero():
    W, H = 960, 586
    s = svg_open(W, H)
    def diamond(cx, cy, rx, ry, color):
        return f'<polygon points="{cx},{cy-ry} {cx+rx},{cy} {cx},{cy+ry} {cx-rx},{cy}" style="fill:{V["panel2"]};stroke:{color};stroke-width:1.5"/>'
    s += txt(30, 28, "THE COMPOSITE JOURNEY — and the three kinds of handoff between journeys", V["text"], 12.5, weight="700")
    # mini chain
    def jblk(x, n, name):
        return ('<g class="node-hot" data-node="comp-j%d">' % n
                + panel(x, 54, 188, 64, V["violet"], rx=10, fill=V["panel"])
                + txt(x+94, 78, "Journey %d" % n, V["violet"], 11, anchor="middle", weight="700")
                + txt(x+94, 95, name, V["text"], 10.5, anchor="middle")
                + txt(x+94, 110, "Agent 2 · F→R→E", V["faint"], 8.5, anchor="middle") + '</g>')
    s += jblk(30, 1, "approve_pr") + jblk(330, 2, "create_po") + jblk(630, 3, "approve_po")
    def hmark(x, label, key):
        return ('<g class="node-hot" data-node="%s">' % key
                + f'<rect x="{x}" y="71" width="70" height="30" rx="15" style="fill:{V["panel2"]};stroke:{V["amber"]};stroke-width:1.3;cursor:pointer"/>'
                + txt(x+35, 90, label, V["amber"], 9, anchor="middle") + '</g>')
    s += line(218, 86, 240, 86, V["faint"]) + hmark(242, "handoff ①", "comp-h1") + line(312, 86, 330, 86, V["faint"])
    s += line(518, 86, 540, 86, V["faint"]) + hmark(542, "handoff ②", "comp-h2") + line(612, 86, 630, 86, V["faint"])
    s += txt(30, 146, "Each handoff carries state across the boundary — and it can be one of three kinds:", V["muted"], 10.5)
    y0 = 166
    # ① FIELD-MAP
    x0 = 30
    s += panel(x0, y0, 290, 398, V["green"], rx=12, fill=V["panel"])
    s += txt(x0+16, y0+26, "① FIELD-MAP", V["green"], 12.5, weight="700")
    s += txt(x0+16, y0+44, "deterministic copy · no LLM", V["muted"], 9.5)
    s += txt(x0+16, y0+74, "approve_pr.out", V["faint"], 9) + txt(x0+166, y0+74, "create_po.in", V["faint"], 9)
    for i, (a, b) in enumerate([("pr_no", "prcov_pr_no"), ("supplier", "supplier_code"), ("item_lines", "lines")]):
        yy = y0+96+i*22
        s += txt(x0+16, yy, a, V["text"], 10) + line(x0+108, yy-4, x0+160, yy-4, V["green"]) + txt(x0+166, yy, b, V["green"], 10)
    s += txt(x0+16, y0+188, "Copy output fields straight into the", V["muted"], 10)
    s += txt(x0+16, y0+204, "next journey's slots. The Brain declares", V["muted"], 10)
    s += txt(x0+16, y0+220, "the map; Chia just executes it — no", V["muted"], 10)
    s += txt(x0+16, y0+236, "reasoning, no branch.", V["muted"], 10)
    s += panel(x0+14, y0+258, 262, 116, V["border"], fill=V["panel2"], rx=8)
    s += txt(x0+28, y0+282, "WHEN", V["green"], 9, weight="700")
    s += txt(x0+28, y0+302, "the next input is a 1:1 function", V["text"], 10)
    s += txt(x0+28, y0+318, "of the previous output.", V["text"], 10)
    s += txt(x0+28, y0+344, "e.g. approve_pr → create_po", V["faint"], 9.5)
    s += txt(x0+28, y0+360, "(carries the PR into the PO).", V["faint"], 9.5)
    # ② DECISION NODE
    x0 = 336
    s += panel(x0, y0, 290, 398, V["green"], rx=12, fill=V["panel"])
    s += txt(x0+16, y0+26, "② DECISION NODE", V["green"], 12.5, weight="700")
    s += txt(x0+16, y0+44, "deterministic rule / gate · no LLM", V["muted"], 9.5)
    cx = x0+92; cyd = y0+116
    s += txt(x0+16, y0+78, "approve_pr.out", V["faint"], 9)
    s += line(x0+16, cyd, cx-34, cyd, V["faint"]) + diamond(cx, cyd, 34, 26, V["green"])
    s += txt(cx, cyd-1, "guard", V["green"], 9, anchor="middle") + txt(cx, cyd+12, "/ rule", V["green"], 8.5, anchor="middle")
    s += line(cx+34, cyd-6, cx+72, cyd-18, V["green"]) + txt(cx+78, cyd-16, "✓ proceed", V["green"], 9)
    s += line(cx+34, cyd+6, cx+72, cyd+18, V["red"]) + txt(cx+78, cyd+22, "✕ stop / re-ask", V["red"], 9)
    s += txt(x0+16, y0+188, "A FIXED rule in the transition decides", V["muted"], 10)
    s += txt(x0+16, y0+204, "what passes or which branch to take —", V["muted"], 10)
    s += txt(x0+16, y0+220, "a guard or condition. A real decision,", V["muted"], 10)
    s += txt(x0+16, y0+236, "but still deterministic.", V["muted"], 10)
    s += panel(x0+14, y0+258, 262, 116, V["border"], fill=V["panel2"], rx=8)
    s += txt(x0+28, y0+282, "WHEN", V["green"], 9, weight="700")
    s += txt(x0+28, y0+302, "the branch follows a known rule.", V["text"], 10)
    s += txt(x0+28, y0+328, "e.g. if PR Approved AND", V["faint"], 9.5)
    s += txt(x0+28, y0+344, "uncovered_qty > 0 → proceed,", V["faint"], 9.5)
    s += txt(x0+28, y0+360, "else stop.", V["faint"], 9.5)
    # ③ DECISION AGENT
    x0 = 642
    s += panel(x0, y0, 290, 398, V["violet"], rx=12, fill=V["panel"])
    s += txt(x0+16, y0+26, "③ DECISION AGENT", V["violet"], 12.5, weight="700")
    s += txt(x0+16, y0+44, "an LLM reasons · NON-deterministic", V["muted"], 9.5)
    s += txt(x0+16, y0+78, "po_search.out", V["faint"], 9) + txt(x0+16, y0+95, "240 active POs", V["text"], 10)
    s += line(x0+16, y0+116, x0+78, y0+116, V["violet"]) + panel(x0+80, y0+98, 112, 38, V["violet"], rx=10, fill=V["panel2"])
    s += txt(x0+136, y0+114, "agent · LLM", V["violet"], 10, anchor="middle") + txt(x0+136, y0+127, "dedupe · reframe", V["faint"], 7.5, anchor="middle")
    s += line(x0+192, y0+116, x0+232, y0+116, V["violet"])
    s += txt(x0+200, y0+112, "57 distinct", V["green"], 10) + txt(x0+200, y0+126, "suppliers", V["green"], 10)
    s += txt(x0+16, y0+188, "An LLM agent REASONS over journey-1's", V["muted"], 10)
    s += txt(x0+16, y0+204, "output to produce journey-2's input —", V["muted"], 10)
    s += txt(x0+16, y0+220, "dedupe, rank, reframe, judge. The Brain", V["muted"], 10)
    s += txt(x0+16, y0+236, "never bakes this in.", V["muted"], 10)
    s += panel(x0+14, y0+258, 262, 116, V["violet"], fill=V["panel2"], rx=8, sw=1.3)
    s += txt(x0+28, y0+282, "WHEN", V["violet"], 9, weight="700")
    s += txt(x0+28, y0+302, "the next input needs reasoning", V["text"], 10)
    s += txt(x0+28, y0+318, "over the results (no fixed rule).", V["text"], 10)
    s += txt(x0+28, y0+344, "e.g. “suppliers on hold”:", V["faint"], 9.5)
    s += txt(x0+28, y0+360, "240 POs → 57 suppliers → reframe.", V["faint"], 9.5)
    s += txt(30, 580, "① and ② are deterministic (green) — the Brain declares the field-map and the guards. Only ③ uses the LLM (violet), where the boundary genuinely needs reasoning.", V["faint"], 9.5)
    return s + "</svg>"

def s_state_tool():
    W, H = 980, 656
    s = svg_open(W, H)
    def diamond(cx, cy, rx, ry, color):
        return f'<polygon points="{cx},{cy-ry} {cx+rx},{cy} {cx},{cy+ry} {cx-rx},{cy}" style="fill:{V["panel2"]};stroke:{color};stroke-width:1.5"/>'
    s += txt(30, 30, "SESSION STATE AS A TOOL — the handoff between two journeys", V["text"], 12.5, weight="700")
    # Journey 1
    s += panel(30, 62, 156, 86, V["violet"], fill=V["panel"])
    s += txt(44, 90, "fetch_po", V["violet"], 12.5, weight="700")
    s += txt(44, 110, "Agent 2 · F→R→E", V["faint"], 9)
    s += txt(44, 128, "calls FetchPO API", V["muted"], 9.5)
    s += line(186, 105, 212, 105, V["faint"]); s += vlabel(199, 98, "writes")
    # ② ledger
    s += panel(214, 62, 324, 214, V["green"], sw=1.6)
    s += txt(230, 86, "② SESSION STATE", V["green"], 12, weight="700")
    s += txt(230, 104, "the slot ledger · keyed by conv_id", V["muted"], 9.5)
    s += txt(230, 130, "slot", V["faint"], 8.5)
    s += txt(372, 130, "value", V["faint"], 8.5)
    s += txt(470, 130, "source", V["faint"], 8.5)
    rows = [("supplier_type", "STRATEGIC", "field-map", V["green"]),
            ("po_id", "PO-000457", "field-map", V["green"]),
            ("order_status", "FR", "field-map", V["green"]),
            ("po_raw", "{…full resp…}", "blob", V["blue"]),
            ("…", "+ 194 slots", "", V["faint"])]
    for i, (a, b, c, col) in enumerate(rows):
        y = 150 + i*21
        s += txt(230, y, a, V["text"] if i < 4 else V["faint"], 9.5)
        s += txt(372, y, b, col, 9.5)
        if c: s += txt(470, y, c, V["faint"], 8.5)
    s += txt(230, 268, "the FULL ledger lives here — it never crosses up", V["red"], 8.5)
    # get_slots read window
    s += line(538, 150, 600, 150, V["green"], w=1.7)
    s += txt(542, 142, "get_slots(needs)", V["green"], 9.5, weight="700")
    s += txt(542, 165, "reads only the needed slots", V["faint"], 8)
    # thin view
    s += panel(600, 92, 350, 118, V["violet"], dash=True, fill=V["panel2"])
    s += txt(616, 116, "THIN VIEW → projected into context ①", V["violet"], 10, weight="700")
    s += txt(616, 142, "supplier_type = STRATEGIC", V["text"], 10)
    s += txt(616, 162, "po_id = PO-000457", V["text"], 10)
    s += txt(616, 188, "✕ never the 197-slot ledger · the journey JSON · the blob", V["faint"], 8)
    # ---- contract + gate ----
    s += panel(30, 300, 330, 172, V["amber"], fill=V["panel2"])
    s += txt(46, 324, "THE HANDOFF — an edge, not a return value", V["amber"], 10.5, weight="700")
    s += txt(46, 348, "from: fetch_po → approve_po", V["muted"], 9.5)
    s += txt(46, 368, 'kind: "map"  (deterministic field-map)', V["muted"], 9.5)
    s += txt(46, 390, 'needs: ["supplier_type", "po_id"]', V["green"], 9.5)
    s += txt(46, 414, "entry_guard  (code evaluates — not the model):", V["text"], 9.5)
    s += txt(46, 432, "  supplier_type in {STRATEGIC, PREFERRED,", V["muted"], 9.5)
    s += txt(46, 448, "                   CONTRACTED}", V["muted"], 9.5)
    s += txt(46, 466, "  on_missing: fail_closed", V["red"], 9.5)
    # gate
    s += diamond(470, 364, 44, 32, V["green"])
    s += txt(470, 361, "entry_guard", V["green"], 8.5, anchor="middle")
    s += txt(470, 374, "run in code", V["green"], 8, anchor="middle")
    s += line(360, 392, 430, 372, V["faint"])
    s += line(700, 210, 502, 344, V["violet"], dash=True)
    s += txt(556, 250, "thin view feeds the gate", V["violet"], 8.5, italic=True)
    # open -> approve_po
    s += line(514, 356, 706, 332, V["green"])
    s += txt(560, 330, "open ✓", V["green"], 9.5)
    s += panel(710, 306, 240, 76, V["violet"], fill=V["panel"])
    s += txt(726, 332, "approve_po", V["violet"], 12.5, weight="700")
    s += txt(726, 352, "fires only when gate = open", V["muted"], 9)
    s += txt(726, 368, "Agent 2 · F→R→E", V["faint"], 8.5)
    # deny
    s += line(486, 394, 556, 446, V["red"])
    s += box(556, 430, 394, 46, "DENY — fail closed", "supplier_type missing / empty → never approve", V["red"], fs=11)
    # blob fallback
    s += panel(30, 500, 920, 88, V["blue"], fill=V["panel2"])
    s += txt(46, 524, "OPEN RUNTIME QUESTION → a json-path, not a guess", V["blue"], 10.5, weight="700")
    s += txt(46, 544, "customer: “only if it’s a project supplier” — a field FetchPO returned but design-time never promoted", V["muted"], 9.5)
    s += txt(46, 562, "Resolver maps the utterance → po_raw$.POHedSupplierCategory      LLM selects WHICH · code runs the compare (WHETHER)", V["text"], 9.5)
    s += txt(46, 580, "the resolved path is promoted back into the ledger — every writer converges on ②", V["faint"], 9)
    s += txt(30, 624, "PRINCIPLE   ·   the ledger is the channel   ·   get_slots returns only needed slots   ·   model selects ids/paths   ·   code computes the gate   ·   missing ⇒ fail closed", V["green"], 9.5, weight="700")
    return s + "</svg>"

def s_context_switch():
    W, H = 920, 866
    s = svg_open(W, H)
    SPX = 640  # session-state spine left edge
    def warrow(y, label, color, direction="write"):
        if direction == "write":
            return line(306, y, SPX, y, color) + txt(312, y-5, label, color, 8.5)
        return line(SPX, y, 306, y, color) + txt(312, y-5, label, color, 8.5)
    s += txt(30, 30, "ONE CONVERSATION · FOUR AGENTS · ONE SHARED SESSION — switch, resume & teardown", V["text"], 12.5, weight="700")
    s += txt(30, 49, "each agent’s context (①) is ephemeral and private; the session state (②) on the right is the ONE thing shared by all — until the conversation ends", V["faint"], 9.5)
    # ===== SHARED SESSION STATE spine (right) =====
    s += panel(SPX, 92, 250, 668, V["green"], sw=1.9, fill=V["panel"])
    s += txt(SPX+16, 116, "② SHARED SESSION STATE", V["green"], 11, weight="700")
    s += txt(SPX+16, 132, "keyed by conv_id", V["muted"], 9)
    s += txt(SPX+16, 147, "the ONE store shared by ALL agents", V["faint"], 8.5)
    s += line(SPX+16, 156, SPX+234, 156, V["border"], marker=False)
    s += txt(SPX+16, 176, "ACTIVE JOURNEY", V["green"], 9, weight="700")
    s += txt(SPX+16, 192, "create_po → fetch_invoice → create_po", V["text"], 8.5)
    s += txt(SPX+16, 220, "JOURNEY STACK (suspended)", V["green"], 9, weight="700")
    s += panel(SPX+14, 230, 222, 116, V["amber"], fill=V["panel2"], rx=8)
    s += txt(SPX+28, 250, "frame · create_po", V["amber"], 9.5, weight="700")
    s += txt(SPX+28, 268, "ledger:", V["muted"], 9)
    s += txt(SPX+28, 283, "  supplier_code = S001 ✓", V["text"], 9)
    s += txt(SPX+28, 298, "  need_by = (pending)", V["amber"], 9)
    s += txt(SPX+28, 320, "cursor → need_by", V["violet"], 9.5, weight="700")
    s += txt(SPX+28, 338, "status: SUSPENDED", V["red"], 9)
    s += line(SPX+16, 366, SPX+234, 366, V["border"], marker=False)
    # lifecycle / discard block — answers "when is each thing discarded?"
    s += txt(SPX+16, 386, "WHEN IS EACH DISCARDED?", V["green"], 9.5, weight="700")
    s += txt(SPX+16, 406, "· ctx ① — after each model call", V["muted"], 8.5)
    s += txt(SPX+16, 424, "· a journey’s slots — when THAT", V["muted"], 8.5)
    s += txt(SPX+16, 435, "  journey completes (frame→DONE)", V["muted"], 8.5)
    s += txt(SPX+16, 453, "· a suspended frame — on resume,", V["muted"], 8.5)
    s += txt(SPX+16, 464, "  abandon, or TTL expiry", V["muted"], 8.5)
    s += txt(SPX+16, 482, "· the WHOLE ② — only when the", V["text"], 8.5, weight="700")
    s += txt(SPX+16, 493, "  conv_id ends: idle-TTL / close", V["text"], 8.5, weight="700")
    s += line(SPX+16, 514, SPX+234, 514, V["border"], marker=False)
    s += txt(SPX+16, 534, "② is NOT dropped when a journey", V["faint"], 8.5)
    s += txt(SPX+16, 545, "finishes — J1 is still on the stack", V["faint"], 8.5)
    s += txt(SPX+16, 728, "DB copy kept for audit, then", V["faint"], 8)
    s += txt(SPX+16, 740, "purged on the retention schedule", V["faint"], 8)
    # ===== JOURNEY 1 (create_po) =====
    s += panel(40, 68, 552, 24, V["violet"], fill=V["panel2"], rx=6)
    s += txt(52, 84, "JOURNEY 1 · create_po", V["violet"], 10, weight="700")
    s += box(56, 100, 250, 48, "AGENT 1 · Brain / intent", "selects the journey", V["violet"], fs=10.5)
    s += warrow(124, "write → chosen journey + ids", V["green"])
    s += panel(56, 158, 250, 72, V["violet"], fill=V["panel2"])
    s += txt(70, 180, "AGENT 2 · F→R→E (worker)", V["violet"], 10.5, weight="700")
    s += txt(70, 200, "ctx ①: supplier_code = S001 ✓", V["text"], 9)
    s += txt(70, 216, "        need_by = (asking…)", V["amber"], 9)
    s += warrow(196, "write → slot ledger (continuous)", V["green"])
    # ===== SWITCH / ABANDON =====
    s += panel(56, 248, 250, 32, V["amber"], fill=V["panel2"], rx=10)
    s += txt(181, 268, "USER: “forget that — show invoice 4471”", V["amber"], 9, anchor="middle", weight="600")
    s += box(56, 290, 250, 46, "BRAIN gate → SWITCH / ABANDON", "classifies the turn", V["violet"], fs=10)
    s += warrow(318, "PERSIST → suspended frame {ledger, cursor=need_by}", V["green"])
    s += txt(56, 356, "✕ Context A (Agent 2’s window) discarded — ephemeral", V["red"], 9)
    # ===== JOURNEY 2 (fetch_invoice) =====
    s += panel(40, 374, 552, 24, V["amber"], fill=V["panel2"], rx=6)
    s += txt(52, 390, "JOURNEY 2 · fetch_invoice   (fresh start — new agents, new context)", V["amber"], 10, weight="700")
    s += box(56, 406, 250, 44, "AGENT 3 · Brain / intent", "selects the new journey", V["violet"], fs=10.5)
    s += warrow(428, "write → chosen journey + ids", V["green"])
    s += panel(56, 460, 250, 60, V["violet"], fill=V["panel2"])
    s += txt(70, 480, "AGENT 4 · F→R→E (worker)", V["violet"], 10.5, weight="700")
    s += txt(70, 500, "ctx ①: invoice_no = 4471   (NEW window)", V["text"], 9)
    s += warrow(490, "write → slot ledger", V["green"])
    # ===== JOURNEY 2 FINISHES — teardown =====
    s += panel(40, 536, 552, 24, V["green"], fill=V["panel2"], rx=6)
    s += txt(52, 552, "JOURNEY 2 FINISHES — the teardown", V["green"], 10, weight="700")
    s += txt(56, 578, "Executioner fired → invoice returned to the user", V["muted"], 9)
    s += warrow(598, "update → frame fetch_invoice = DONE · its slots cleared", V["green"])
    s += txt(56, 620, "✕ Context B discarded (ephemeral, as always)", V["red"], 9)
    s += txt(56, 636, "✓ ② NOT discarded — Journey 1 is still suspended on the stack", V["green"], 9, weight="600")
    # ===== RESUME =====
    s += panel(40, 654, 552, 24, V["green"], fill=V["panel2"], rx=6)
    s += txt(52, 670, "RESUME Journey 1 — stack non-empty ⇒ we must return", V["green"], 10, weight="700")
    s += warrow(700, "READ ← pop suspended frame {ledger, cursor}", V["green"], direction="read")
    s += panel(56, 718, 250, 56, V["violet"], fill=V["panel2"])
    s += txt(70, 738, "AGENT 1′/2′ · Journey 1 RESUMED", V["violet"], 10, weight="700")
    s += txt(70, 758, "rebuild ctx from frame · continue at cursor → need_by", V["text"], 8.5)
    # ===== bottom banner =====
    s += txt(30, 806, "LIFETIMES:  ctx ① → each model call  ·  a journey’s slots → when it completes  ·  a suspended frame → on resume / abandon / TTL  ·  the WHOLE ② → when conv_id ends.", V["text"], 9.5, weight="700")
    s += txt(30, 826, "So Journey 2 finishing discards only ITS context + working slots. The session ② survives — it’s dropped only when the conversation ends (idle-TTL or explicit close), which also clears any frames still on the stack.", V["faint"], 9)
    return s + "</svg>"

SCHEMATICS = {
    "state_tool": s_state_tool, "context_switch": s_context_switch,
    "memory": s_memory, "why": s_why, "state_storage": s_state_storage, "composite_hero": s_composite_hero,
    "master": s_master, "llm_map": s_llm_map, "state_machine": s_state_machine, "p2p_graph": s_p2p_graph,
    "brain_return": s_brain_return, "resolver": s_resolver, "slot_view": s_slot_view,
    "two_algorithms": s_two_algorithms, "create_approve": s_create_approve,
    "executioner": s_executioner, "composite": s_composite, "context_window": s_context_window,
}

# ---- per-journey flow schematic (the primary view; full text goes behind a toggle) ----
def _short(st):
    u = (st.get("uses") or "").strip()
    if u:
        lab = u
    else:
        t = (st.get("text") or "").strip(); lab = t
        for sep in [" — ", " – ", ". ", "; ", ": "]:
            if sep in t[:80]: lab = t.split(sep)[0]; break
    lab = re.sub(r"\s+", " ", lab)
    return lab[:60] + ("…" if len(lab) > 60 else "")

def _journey_groups(j):
    groups = j.get("groups") or [{"key": "_all", "title": "", "agent2": False}]
    by = {}
    for st in j.get("steps", []):
        by.setdefault(st.get("group", "_all"), []).append(st)
    return groups, by

def s_journey_flow(j):
    """Grouped flow: Agent-1/Brain handoff, then ONE Agent-2 loop per journey, with
    field-map handoff bars between journeys. Order within a journey is Finder→Resolver→Executioner."""
    groups, by = _journey_groups(j)
    railX, W = 60, 960
    H = 16
    for g in groups:
        ho = g.get("handoff")
        if ho: H += 42 if ho.get("kind") == "decision" else 36
        H += 30 + len(by.get(g["key"], []))*46 + 10
    s = svg_open(W, H)
    y = 16
    for g in groups:
        gs = by.get(g["key"], [])
        ho = g.get("handoff")
        if ho and ho.get("kind") == "decision":
            s += panel(40, y, 880, 34, V["violet"], rx=8, fill=V["panel2"], sw=1.3)
            s += chip(52, y+6, "Handoff agent", V["violet"], 112, 22, 9.5)
            s += txt(178, y+21, "decides → " + (ho["text"][:76]), V["text"], 10)
            s += f'<rect x="846" y="{y+6}" width="62" height="22" rx="11" style="fill:none;stroke:{V["violet"]};stroke-width:1.2"/>'
            s += txt(877, y+21, "LLM", V["violet"], 10.5, anchor="middle")
            y += 42
        elif ho:
            s += panel(40, y, 880, 28, V["green"], rx=8, fill=V["panel2"], dash=True, sw=1.2)
            s += txt(54, y+18, "↓ field map  ·  " + (ho["text"][:96]), V["green"], 9.5)
            y += 36
        col = V["violet"] if g.get("agent2") else V["muted"]
        s += panel(40, y, 880, 26, V["border"], rx=8, fill=V["panel"])
        s += txt(54, y+17, g["title"], col, 11.5, weight="700")
        if g.get("agent2"):
            s += txt(906, y+17, "Agent 2 · Finder → Resolver → Executioner", V["faint"], 9, anchor="end")
        y += 32
        if gs:
            s += (f'<line x1="{railX}" y1="{y+10}" x2="{railX}" y2="{y+(len(gs)-1)*46+28}" '
                  f'style="stroke:{V["border"]};stroke-width:2"/>')
        for st in gs:
            actor = st.get("actor", ""); c = ACTOR.get(actor, V["muted"])
            llm = bool(st.get("llm")); tag = "LLM" if llm else "det"; tcol = V["violet"] if llm else V["green"]
            s += dot(railX, y+19, 5, c)
            s += line(railX+6, y+19, 78, y+19, V["border"], marker=False, w=1)
            s += panel(80, y, 840, 38, V["border"], rx=9, fill=V["panel"], sw=1.2)
            s += chip(94, y+8, actor, c, 104, 22, 10)
            s += txt(214, y+24, _short(st), V["text"], 11.5)
            s += (f'<rect x="846" y="{y+8}" width="62" height="22" rx="11" '
                  f'style="fill:none;stroke:{tcol};stroke-width:1.2"/>')
            s += txt(877, y+23, tag, tcol, 10.5, anchor="middle")
            y += 46
        y += 10
    return s + "</svg>"

# ---- reference code for the three Agent-2 tools (shown on their cards) ----
def hl(code):
    out = []
    for ln in code.split("\n"):
        e = esc(ln)
        out.append(f'<span class="cm">{e}</span>' if ln.lstrip().startswith("#") else e)
    return "\n".join(out)

def hljson(code):
    out = []
    for ln in code.split("\n"):
        i = ln.find("//")
        if i >= 0:
            out.append(esc(ln[:i]) + f'<span class="cm">{esc(ln[i:])}</span>')
        else:
            out.append(esc(ln))
    return "\n".join(out)

TOOL_CODE = {
"finder": r'''# TOOL 1 — FINDER  (Agent 2)        deterministic · no model call
# Given the journey name the Brain returned, LOCATE its JSON file in the
# journey database and hand back a HANDLE. The file is never opened here.

class Finder:
    def __init__(self, db):                 # db = journey-file store (S3 / table / FS)
        self.db = db

    def locate(self, journey_id: str) -> JourneyHandle:
        row = self.db.lookup(journey_id)    # one indexed read: "po_create_direct"
        if row is None:
            raise JourneyNotFound(journey_id)
        # a pointer + tiny metadata — NOT the 197-slot / 146-tool / 493-rule body
        return JourneyHandle(
            journey_id = row.journey_id,
            uri        = row.uri,            # s3://journeys/po_create_direct.json
            version    = row.version,        # lets the skill-cache invalidate
            size_bytes = row.size_bytes,
        )

# No LLM. No file load. An O(1) lookup that returns a handle the Resolver
# reads lazily. The heavy JSON never touches the context window.''',

"resolver": r'''# TOOL 2 — RESOLVER  (Agent 2)      deterministic flow · LLM only where it must reason
# Three resolutions over a THIN slot view:  (a) slots->values  (b) algorithm  (c) authorization.

class Resolver:
    def __init__(self, handle, services, llm):     # llm = Gemini 3 Pro client
        self.h, self.svc, self.llm = handle, services, llm

    def slot_view(self):
        # reads ONLY slots + descriptions + lookup bindings — never the whole JSON
        return read_slot_view(self.h.uri)          # [{slot_id, label, desc, lookup_service?, fuzzy?}]

    def resolve(self, query, user) -> Resolution:
        view = self.slot_view()
        return Resolution(
            slots         = self._map_slots(query, view),   # (a)
            algorithm     = self._pick_algorithm(query),    # (b)
            authorization = self._authorize(user),          # (c)
        )

    # (a) keyword/regex FIRST (deterministic); the LLM is scoped to one fuzzy slot
    def _map_slots(self, query, view):
        ledger = {}
        for s in view:
            v = regex_extract(query, s)            # "S001"->supplier_code, "100"->quantity
            if v is None and s.get("fuzzy"):       # "our usual vendor", "this month's MRO"
                v = self.llm.extract(query, s)     # <-- LLM INSIDE, one slot only
            if v and s.get("lookup_service"):
                v = self.svc.call(s["lookup_service"], v)   # validate: supplier exists in OU?
            if v is not None:
                ledger[s["slot_id"]] = v
        return ledger

    # (b) one file can carry >1 algorithm (approve = bulk vs full-detail)
    def _pick_algorithm(self, query):
        algos = list_algorithms(self.h.uri)        # from the thin view, not the body
        if len(algos) == 1:
            return algos[0]                        # e.g. create_po -> trivial no-op
        return self.llm.choose(query, algos) or ask_user(algos)   # user intent selects

    # (c) the Brain never makes user-level decisions — Chia resolves them here
    def _authorize(self, user):
        level = self.svc.call("user_access", user.id)     # access granted at login
        return Authorization(can_approve = "PO.Approve" in level.grants)

# Control flow is deterministic. The model is called ONLY for fuzzy slots and the
# bulk-vs-detail choice — never to "drive" the journey.''',

"executioner": r'''# TOOL 3 — EXECUTIONER  (Agent 2)   deterministic · NO model call
# The algorithm is a registered TOOL (a function), not text. It runs OUTSIDE the
# context window; the model never reads the rule list. Slots flow through context.

ALGORITHMS = {                              # the algorithm IS the tool
    "create_po":  create_po_algorithm,      # plain Python: sequences services + client-side rules
    "approve_po": approve_po_algorithm,
    "fetch_gr":   fetch_gr_algorithm,
}

class Executioner:
    def __init__(self, services):
        self.svc = services

    def run(self, resolution, ctx) -> CommitResult:
        algo  = ALGORITHMS[resolution.algorithm]   # look up the function — never load its body as text
        slots = dict(resolution.slots)
        for step in algo.steps:                    # a fixed sequence of instructions
            if step.guard and not step.guard(slots):
                continue                           # client-side rule / variant branch
            out = self.svc.call(step.service, slots)      # fire the Ramco service
            slots.update(step.write_back(out))     # updated slots -> back into context
            ctx.update_slots(slots)
        result = self.svc.call(algo.commit, slots) # terminal commit: CreatePO / ApprovePO
        ctx.add_output(map_fields(result, algo.field_map))   # output -> field map -> next journey
        return result

# Zero model calls. Same inputs -> same APIs, same order, every time. This is the
# determinism that keeps the context window small and the run auditable.''',
}

def render_tool_code(card_id):
    meta = {"finder":      ("the Finder",      V["blue"]),
            "resolver":    ("the Resolver",    V["violet"]),
            "executioner": ("the Executioner", V["green"])}
    if card_id not in TOOL_CODE: return ""
    name, col = meta[card_id]
    return (f'<div class="codewrap"><div class="codehead" style="color:{col}">'
            f'▦ Reference implementation — {esc(name)}</div>'
            f'<pre><code>{hl(TOOL_CODE[card_id])}</code></pre></div>')

# section id -> [(schematic_key, caption), ...]   (SVG only — no raster plates)
FIGS = {
    "why": [("why", "Two ways to build Chia — the naive all-in-context build versus the engineered two-touchpoint build.")],
    "memory": [("memory", "A tiered memory: an ephemeral working ledger, a durable per-user profile, and a shared skill cache the Brain version invalidates.")],
    "brain": [("state_machine", "The PO lifecycle — documents are states; journeys are the transitions; every transition carries a state guard."),
              ("p2p_graph", "The Procure-to-Pay graph — a small fixed set of document nodes joined by journey edges.")],
    "agent1": [("brain_return", "What the Brain hands back — a single journey, or a chain with its connections, field map and order.")],
    "resolver": [("resolver", "The Resolver runs three resolutions over a thin slot view and outputs a slot ledger, an algorithm choice and an authorization verdict.")],
    "resolver-slots": [("slot_view", "The central context-engineering move: a Python function lifts a thin slot view out of the file; the 197-slot JSON stays in the database.")],
    "resolver-algo-auth": [("two_algorithms", "Two algorithms in one file — user intent selects."),
                           ("create_approve", "One algorithm with a termination criterion — authorization decides the branch.")],
    "executioner": [("executioner", "The Executioner runs the algorithm as a deterministic tool; the rule list never enters the context window.")],
    "composite": [("composite", "A composite journey. Each leg runs the full two-agent loop; the field map carries pr_no, supplier and lines forward.")],
    "context-window": [("state_storage", "Where state actually lives. The LLM context (①) is ephemeral — a thin projection rebuilt each turn. The slot ledger lives in the durable session/thread state (②, Redis between turns + a DB for durability). The full journey JSON lives in the static journey-file DB (③) and never enters context. Context pulls a thin mirror from ②; a thin slot view crosses up from ③."),
                        ("context_window", "The Chia context window — what is deliberately kept in, and what is deliberately kept out.")],
    "state-as-tool": [("state_tool", "Session state as a tool. Journeys meet on one shared ledger; the next journey reads only the slots it needs through a read-only get_slots window, and a code-evaluated entry-guard gates whether it fires — fail-closed on missing data.")],
}

# ============================= block + section rendering =============================
def render_block(b):
    t = b.get("type")
    if t == "para":  return f'<p>{esc(b.get("text",""))}</p>'
    if t == "note":  return f'<p class="note">{esc(b.get("text",""))}</p>'
    if t == "list":  return "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in b.get("items", [])) + "</ul>"
    if t == "callout":
        col = TONE.get(b.get("tone", "neutral"), V["muted"]); title = b.get("title", "")
        h = f'<div class="callout-title" style="color:{col}">{esc(title)}</div>' if title else ""
        return f'<div class="callout" style="border-left-color:{col}">{h}<p>{esc(b.get("text",""))}</p></div>'
    if t == "code":  return f'<pre><code>{esc(b.get("text",""))}</code></pre>'
    if t == "table":
        heads = "".join(f"<th>{esc(h)}</th>" for h in b.get("headers", []))
        rows = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in b.get("rows", []))
        return f'<table class="data"><thead><tr>{heads}</tr></thead><tbody>{rows}</tbody></table>'
    return ""

def render_figure(key, cap):
    body = SCHEMATICS[key]()
    capn = f'<figcaption>{esc(cap)}</figcaption>' if cap else ""
    return f'<figure class="figure">{body}{capn}</figure>'

def render_section(sec, show_heading=True):
    out = ['<div class="block">']
    if show_heading:
        out.append(f'<div class="eyebrow"><span class="tick"></span>{esc(sec["heading"])}</div>')
        out.append(f'<h2>{esc(sec["heading"])}</h2>')
    if sec.get("lede"): out.append(f'<p class="lede">{esc(sec["lede"])}</p>')
    blocks = sec.get("blocks", []); figs = FIGS.get(sec["id"], [])
    half = max(1, len(blocks)//2)
    for b in blocks[:half]: out.append(render_block(b))
    for k, c in figs: out.append(render_figure(k, c))
    for b in blocks[half:]: out.append(render_block(b))
    out.append('</div>')
    return "\n".join(out)

def render_steps_grouped(j):
    groups, by = _journey_groups(j)
    out = []
    for g in groups:
        ho = g.get("handoff")
        if ho:
            if ho.get("kind") == "decision":
                out.append(f'<div class="handoffbar decision">⤳ handoff agent (LLM) decides · {esc(ho["text"])}</div>')
            else:
                out.append(f'<div class="handoffbar">↓ field map · {esc(ho["text"])}</div>')
        if g.get("title"):
            tag = ' <span class="a2">Agent 2</span>' if g.get("agent2") else ""
            out.append(f'<div class="grouphdr">{esc(g["title"])}{tag}</div>')
        out.append('<div class="steps">')
        for st in by.get(g["key"], []):
            actor = st.get("actor", ""); col = ACTOR.get(actor, V["muted"])
            tagc = "LLM" if st.get("llm") else "det"; tagcol = V["violet"] if st.get("llm") else V["green"]
            uses = f'<div class="stepuses">↳ {esc(st["uses"])}</div>' if st.get("uses") else ""
            out.append(
                f'<div class="step">'
                f'<span class="actor" style="color:{col};border-color:{col}">{esc(actor)}</span>'
                f'<div class="stepbody"><div class="steptext">{esc(st.get("text",""))}</div>{uses}</div>'
                f'<span class="tag" style="color:{tagcol};border-color:{tagcol}">{tagc}</span>'
                f'</div>')
        out.append('</div>')
    return "".join(out)

def render_context_trace(j):
    tr = j.get("context_trace") or []
    if not tr:
        return '<p class="note">No context trace for this journey.</p>'
    cum, out = [], ['<div class="ctxtrace">']
    for i, e in enumerate(tr):
        add = e.get("add", []); newset = set(add); cum = cum + add
        out.append('<div class="ctxstep">')
        out.append(f'<div class="ctxstep-hd"><span class="ctxn">{i+1}</span> after <b>{esc(e.get("step",""))}</b> '
                   f'<span class="ctxadd">+ {esc(" · ".join(add))}</span></div>')
        out.append('<div class="ctxwin"><div class="ctxwin-hd">context window now holds</div><div class="ctxitems">')
        for it in cum:
            out.append(f'<span class="{"ctxitem new" if it in newset else "ctxitem"}">{esc(it)}</span>')
        out.append('</div></div></div>')
    out.append('</div>')
    return "".join(out)

def render_journey(j, n):
    out = [f'<article class="journey" id="jrn-{esc(j["id"])}">']
    out.append(f'<div class="jhead"><span class="jn">Journey {n}</span>'
               f'<span class="jkind">{esc(j.get("kind",""))}</span></div>')
    out.append(f'<h3>{esc(j["title"])}</h3>')
    out.append(f'<div class="userq">“{esc(j.get("userQuery",""))}”</div>')
    if j.get("summary"): out.append(f'<p>{esc(j["summary"])}</p>')
    if j.get("brainReturn"):
        out.append(f'<div class="callout" style="border-left-color:{V["violet"]}">'
                   f'<div class="callout-title" style="color:{V["violet"]}">Brain returns</div>'
                   f'<p>{esc(j["brainReturn"])}</p></div>')
    # tabs: Flow / Context window / Walkthrough
    out.append('<div class="jtabs">'
               '<button class="jtab on" data-tab="flow">Flow</button>'
               '<button class="jtab" data-tab="ctx">Context window</button>'
               '<button class="jtab" data-tab="walk">Walkthrough</button></div>')
    out.append('<div class="jpanel" data-panel="flow"><figure class="figure jflow">' + s_journey_flow(j) +
               '<figcaption>Actor by actor; violet = LLM, green = deterministic. A green dashed bar is a field-map handoff; '
               'a violet bar is a handoff-agent decision (dedupe / reframe). Open “Context window” to watch the context fill.</figcaption></figure></div>')
    out.append('<div class="jpanel hidden" data-panel="ctx">'
               '<p class="note">The LLM can\'t see the algorithm. This is what its context window holds after each step — newly written items are highlighted.</p>'
               + render_context_trace(j) + '</div>')
    out.append('<div class="jpanel hidden" data-panel="walk">' + render_steps_grouped(j) + '</div>')
    if j.get("contextNote"):
        out.append(f'<div class="callout" style="border-left-color:{V["green"]}">'
                   f'<div class="callout-title" style="color:{V["green"]}">Context</div><p>{esc(j["contextNote"])}</p></div>')
    if j.get("takeaway"):
        out.append(f'<div class="callout" style="border-left-color:{V["amber"]}">'
                   f'<div class="callout-title" style="color:{V["amber"]}">Takeaway</div><p>{esc(j["takeaway"])}</p></div>')
    out.append('</article>')
    return "\n".join(out)

# ============================= runtime coverage (L2 test cases) =============================
MECH_COLOR = {"sub-screen": V["blue"], "guards": V["amber"], "derivation": V["green"],
              "logic gate": V["violet"], "decision-handoff": V["violet"], "decision-handoff + logic gate": V["violet"]}
COVERAGE = [
 {"id":"L2-TC-01","q":"Raise & approve a PR for 100 units of FPSCNC with staggered delivery — 50 by 15-Jul-2026, 50 by 15-Aug-2026.","mech":"sub-screen","journey":"pr_create → approve","how":"Resolver maps item=FPSCNC, qty=100 and two schedule rows (50@15-Jul, 50@15-Aug) as the Specify-Schedules sub-screen; Executioner runs create → schedules → approve."},
 {"id":"L2-TC-12","q":"Club three PRs from different OUs (PR-101/North, 102/South, 103/East) into one PO.","mech":"sub-screen","journey":"create_po + PO-PR Coverage","how":"Resolver surfaces the PO-PR Coverage sub-screen and maps the 3 PRs by their ‘PR Created At’ OU; Executioner covers them into one PO (poprq_prou). Cross-OU clubbing is sub-screen rows."},
 {"id":"L2-TC-03","q":"For a PO, amend the delivery date (+15 days) and get it reauthorized.","mech":"guards","journey":"amend_po (PoAmnd)","how":"Brain attaches the eligibility GUARDS (PO Open/Under-Amendment, line not Short/Closed); Resolver sets new_date = today+15 and validates the early/late tolerance; Executioner fires Amend & Approve PO."},
 {"id":"L2-TC-04","q":"Goods arrived against a PO — inward the full ordered quantity and freeze the receipt.","mech":"derivation","journey":"gr_create","how":"Resolver fires PO-lookup to read the ordered qty per line and sets received = ordered; Executioner runs Create → Freeze Receipt (or the one-shot Create-and-Freeze)."},
 {"id":"L2-TC-21","q":"Fetch the quantity un-covered in a PR.","mech":"derivation","journey":"pr_view + PO-PR Coverage (view)","how":"Resolver reads the PR and the View PO-PR Coverage sub-screen; computes uncovered = requested − covered — a derived value the screen doesn’t show directly."},
 {"id":"L2-TC-13","q":"POs approved last month that don’t have PR coverage.","mech":"logic gate","journey":"po_search + in-journey gate","how":"Derived. Resolver surfaces the predicate; Executioner fetches POs and loops PO-PR coverage; Resolver judges ‘no PR coverage’ per PO. Same shape as the PO-audit journey."},
 {"id":"L2-TC-15","q":"POs approved last month where any GR is not done and the delivery date has passed.","mech":"decision-handoff + logic gate","journey":"po_search → gr_check","how":"Resolver filters approved-last-month + delivery-past; a handoff decision reframes ‘check GR per PO’; Executioner loops View Receipt Document; Resolver flags POs with no GR."},
 {"id":"L2-TC-18","q":"Suppliers with active POs this quarter who are on Hold Buy or Hold Payment.","mech":"decision-handoff","journey":"po_search → supplier_status","how":"A handoff AGENT dedupes the active POs to distinct suppliers and reframes the query; Resolver filters status ∈ {Hold Buy, Hold Payment}. Full walkthrough in Dynamic journeys."},
]

def render_coverage():
    out = ['<p class="lede">Eight real L2 runtime questions, mapped to the two-agent / three-tool workflow. '
           'Every one is handled — what changes is the <b>mechanism</b>: a sub-screen, a state guard, a derived value, '
           'an in-journey logic gate, or a handoff-agent decision.</p>']
    mechs = [("sub-screen", "an extra Ramco screen the Resolver surfaces & fills"),
             ("guards", "state preconditions the Brain attaches to the edge"),
             ("derivation", "a value the Resolver computes (not on any screen)"),
             ("logic gate", "an in-journey predicate the Resolver surfaces & judges"),
             ("decision-handoff", "a Handoff agent dedupes/reframes between journeys")]
    out.append('<div class="covlegend">' + "".join(
        f'<div class="covleg"><span class="covmech" style="color:{MECH_COLOR.get(m,V["muted"])};border-color:{MECH_COLOR.get(m,V["muted"])}">{esc(m)}</span>'
        f'<span class="covlegd">{esc(d)}</span></div>' for m, d in mechs) + '</div>')
    out.append(f'<div class="covsum">✓ <b>8 / 8 handled</b> · across 5 mechanisms — no new agent shapes required beyond Finder · Resolver · Executioner + the handoff agent.</div>')
    out.append('<div class="covgrid">')
    for c in COVERAGE:
        col = MECH_COLOR.get(c["mech"], V["muted"])
        out.append(
            f'<div class="covcard">'
            f'<div class="covtop"><span class="covid">{esc(c["id"])}</span><span class="covverdict">✓ handled</span></div>'
            f'<div class="covq">{esc(c["q"])}</div>'
            f'<div class="covmeta"><span class="covmech" style="color:{col};border-color:{col}">{esc(c["mech"])}</span>'
            f'<span class="covjourney">{esc(c["journey"])}</span></div>'
            f'<div class="covhow">{esc(c["how"])}</div>'
            f'</div>')
    out.append('</div>')
    out.append('<p class="note">The three « data has to be derived; screens don’t convey this directly » cases (TC-13/15/18) are exactly where the Resolver earns its keep — surfacing an in-journey decision the Brain never bakes in.</p>')
    return "".join(out)

# ============================= card model =============================
CARDS = [
    ("why",            "01", "Why context engineering", "Keep the LLM at two points; keep the heavy journey files out of the window.", ["why"]),
    ("brain",          "02", "The Brain is a state machine", "Documents are states, journeys are edges, every edge has a guard.", ["brain"]),
    ("agent1",         "03", "Agent 1 & the Brain SDK", "Intent → the knowledge graph → a single journey or a composite chain.", ["agent1"]),
    ("finder",         "04", "Tool 1 · the Finder", "Locate the journey JSON in the database — without loading it.", ["finder"]),
    ("resolver",       "05", "Tool 2 · the Resolver", "The heart: slots → values, which algorithm, and authorization.", ["resolver", "resolver-slots", "resolver-algo-auth"]),
    ("executioner",    "06", "Tool 3 · the Executioner", "Deterministic. The algorithm is the tool — never loaded into context.", ["executioner"]),
    ("composite",      "07", "Composite journeys", "Chained journeys, field-map handoff, guards in sequence.", ["composite"]),
    ("context-window", "08", "The context window", "Exactly what stays in — and what is kept out · session state as a tool.", ["context-window", "state-as-tool"]),
    ("memory",         "09", "A memory design", "Scratchpad ledger · per-user profile · skill cache.", ["memory"]),
    ("context-switching","10", "Context switching", "The user changes their mind mid-journey — classify, re-route, and resume without losing state.", ["context-switching"]),
    ("journeys",       "11", "Dynamic journeys", "Nine requests, step by step — flow, context window, and walkthrough for each.", ["__journeys__"]),
    ("coverage",       "12", "Runtime coverage", "Eight real L2 questions — can the workflow handle them? Yes; here’s the mechanism for each.", ["__coverage__"]),
]

CSS = r"""
:root{
  --bg:#f6f6f3; --panel:#ffffff; --panel2:#f1f1ed; --border:#e3e3dc;
  --text:#1b1b1f; --muted:#5e5e68; --faint:#9a9aa2;
  --green:#4f8f00; --violet:#7c3aed; --amber:#b06a00; --blue:#1f6fd4; --red:#cf3a3a;
  --shadow:0 1px 2px rgba(0,0,0,.04),0 8px 28px rgba(0,0,0,.06);
}
[data-theme="dark"]{
  --bg:#0a0a0a; --panel:#111114; --panel2:#16161b; --border:#272730;
  --text:#e9e9ec; --muted:#9a9aa4; --faint:#63636d;
  --green:#b6f24a; --violet:#a78bfa; --amber:#f0b357; --blue:#6cb8ff; --red:#ff7a7a;
  --shadow:0 1px 2px rgba(0,0,0,.4),0 10px 34px rgba(0,0,0,.5);
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font-size:17px;line-height:1.65;
  font-family:'Inter Tight',system-ui,sans-serif;-webkit-font-smoothing:antialiased;
  transition:background .25s,color .25s}
.wrap{max-width:940px;margin:0 auto;padding:0 28px}
a{color:var(--violet);text-decoration:none}
code,pre,.mono{font-family:'JetBrains Mono',monospace}

.topbar{position:sticky;top:0;z-index:50;backdrop-filter:blur(10px);
  background:color-mix(in srgb, var(--bg) 78%, transparent);border-bottom:1px solid var(--border)}
.topbar .wrap{display:flex;align-items:center;justify-content:space-between;height:56px}
.brand{font-family:'JetBrains Mono',monospace;font-size:13px;letter-spacing:.04em;color:var(--text)}
.brand b{color:var(--green)}
.tbtns{display:flex;gap:10px;align-items:center}
.tbtn{font-family:'JetBrains Mono',monospace;font-size:12px;color:var(--muted);border:1px solid var(--border);
  background:var(--panel);padding:6px 12px;border-radius:20px;cursor:pointer;transition:.15s}
.tbtn:hover{border-color:var(--violet);color:var(--text)}

/* password gate */
.gate{position:fixed;inset:0;z-index:1000;display:flex;align-items:center;justify-content:center;padding:24px;
  background:var(--bg);
  background-image:radial-gradient(1100px 600px at 78% -8%, color-mix(in srgb,var(--violet) 11%,transparent), transparent 60%),
                   radial-gradient(900px 520px at 10% 4%, color-mix(in srgb,var(--green) 7%,transparent), transparent 55%);}
body:not(.locked) .gate{display:none}
body.locked .topbar,body.locked>.wrap{display:none}
.gate .box{max-width:430px;width:100%;background:var(--panel);border:1px solid var(--border);border-radius:18px;
  padding:38px 34px;text-align:center;box-shadow:var(--shadow)}
.gate .lock{font-size:28px;margin-bottom:14px}
.gate h3{font-size:21px;letter-spacing:-.01em;margin:0 0 8px;color:var(--text);font-weight:700}
.gate p{color:var(--muted);font-size:14.5px;margin:0 0 22px;line-height:1.5}
.gate input{width:100%;padding:12px 14px;border-radius:10px;border:1px solid var(--border);background:var(--panel2);
  color:var(--text);font-family:'JetBrains Mono',monospace;font-size:14px;margin-bottom:12px;outline:none}
.gate input:focus{border-color:var(--violet)}
.gate button{width:100%;padding:12px;border-radius:10px;border:none;background:var(--violet);color:#fff;
  font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:600;cursor:pointer}
.gate button:hover{filter:brightness(1.06)}
.gate .err{color:var(--red);font-size:12.5px;margin-top:12px;min-height:15px;font-family:'JetBrains Mono',monospace}
.gate .brandline{font-family:'JetBrains Mono',monospace;font-size:11px;color:var(--faint);margin-top:20px;letter-spacing:.04em}

.view[hidden]{display:none}

/* hero */
.hero{padding:64px 0 26px}
.hero .kicker{font-family:'JetBrains Mono',monospace;font-size:12px;letter-spacing:.22em;text-transform:uppercase;
  color:var(--green);margin-bottom:18px}
.hero h1{font-size:clamp(34px,5.6vw,60px);line-height:1.04;letter-spacing:-.03em;font-weight:800;margin:0 0 18px}
.hero h1 .g{background:linear-gradient(120deg,var(--violet),var(--green));-webkit-background-clip:text;
  background-clip:text;-webkit-text-fill-color:transparent}
.hero .sub{font-size:19px;color:var(--muted);max-width:680px;line-height:1.5}

.leadfig{margin:18px 0 8px}
.leadnote{font-family:'JetBrains Mono',monospace;font-size:12px;color:var(--faint);margin:6px 0 0}

.legend{display:flex;gap:8px;flex-wrap:wrap;margin:26px 0;padding:16px 18px;border:1px solid var(--border);
  border-radius:14px;background:var(--panel)}
.legend .li{display:flex;align-items:center;gap:9px;font-family:'JetBrains Mono',monospace;font-size:12px;color:var(--muted);padding:3px 8px}
.legend .dot{width:11px;height:11px;border-radius:50%}
.legend b{color:var(--text);font-weight:500}

.framing{font-size:18px;color:var(--text);opacity:.92;max-width:720px;margin:8px 0 6px;line-height:1.55}

/* cards */
.cards-title{font-family:'JetBrains Mono',monospace;font-size:12px;letter-spacing:.14em;text-transform:uppercase;
  color:var(--muted);margin:42px 0 14px;display:flex;align-items:center;gap:10px}
.cards-title:before{content:"";width:8px;height:8px;border-radius:2px;background:var(--violet)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:15px;margin:0 0 30px}
.card{display:block;padding:20px 22px;border:1px solid var(--border);border-radius:16px;background:var(--panel);
  position:relative;transition:.18s;box-shadow:var(--shadow)}
.card:hover{border-color:var(--violet);transform:translateY(-2px)}
.card .n{font-family:'JetBrains Mono',monospace;font-size:12px;color:var(--faint)}
.card h3{margin:7px 0 6px;font-size:18.5px;letter-spacing:-.01em;color:var(--text)}
.card p{margin:0;color:var(--muted);font-size:14px;line-height:1.45}
.card .go{position:absolute;top:20px;right:22px;color:var(--violet);font-size:16px}

/* topic views */
.viewhead{padding:54px 0 6px}
.backlink{font-family:'JetBrains Mono',monospace;font-size:12px;color:var(--muted);display:inline-flex;gap:7px;margin-bottom:22px}
.backlink:hover{color:var(--violet)}
.block{padding:14px 0 30px}
.eyebrow{font-family:'JetBrains Mono',monospace;font-size:11.5px;letter-spacing:.12em;text-transform:uppercase;
  color:var(--muted);display:flex;align-items:center;gap:10px;margin-bottom:14px}
.eyebrow .tick{width:8px;height:8px;border-radius:2px;background:var(--green)}
h2{font-size:clamp(25px,3.4vw,34px);letter-spacing:-.025em;line-height:1.12;font-weight:700;margin:0 0 14px}
h3{font-size:22px;letter-spacing:-.02em;font-weight:650;margin:0 0 10px}
.lede{font-size:18.5px;color:var(--text);opacity:.92;max-width:730px;margin:0 0 22px;line-height:1.5}
p{margin:0 0 15px;color:var(--text);opacity:.9}
[data-theme="dark"] p{opacity:.86}
p.note{color:var(--muted);font-size:15px;border-left:2px solid var(--border);padding-left:14px;opacity:1}
ul{margin:0 0 18px;padding-left:2px;list-style:none}
ul li{position:relative;padding-left:22px;margin-bottom:9px;color:var(--text);opacity:.9}
ul li:before{content:"";position:absolute;left:2px;top:11px;width:7px;height:7px;border-radius:50%;background:var(--green);opacity:.9}

.callout{background:var(--panel);border:1px solid var(--border);border-left-width:3px;border-radius:10px;padding:15px 18px;margin:6px 0 20px;box-shadow:var(--shadow)}
.callout-title{font-family:'JetBrains Mono',monospace;font-size:11.5px;letter-spacing:.08em;text-transform:uppercase;margin-bottom:6px;font-weight:600}
.callout p{margin:0;opacity:1;color:var(--text);font-size:15.5px}

pre{background:var(--panel2);border:1px solid var(--border);border-radius:12px;padding:16px 18px;overflow:auto;margin:0 0 20px}
code{font-size:13.5px;color:var(--green)}
pre code{color:var(--text)}

table.data{width:100%;border-collapse:collapse;margin:6px 0 22px;font-size:14.5px}
table.data th{font-family:'JetBrains Mono',monospace;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);text-align:left;padding:9px 12px;border-bottom:1px solid var(--border)}
table.data td{padding:10px 12px;border-bottom:1px solid var(--border);color:var(--text);opacity:.92;vertical-align:top}

figure.figure{margin:26px 0;border:1px solid var(--border);border-radius:16px;background:var(--panel);padding:20px;box-shadow:var(--shadow)}
figure .schematic{display:block}
figcaption{font-family:'JetBrains Mono',monospace;font-size:12px;color:var(--muted);line-height:1.5;margin-top:14px;padding:0 2px}

/* journeys */
.journey{padding:30px 0;border-top:1px solid var(--border)}
.jhead{display:flex;gap:10px;align-items:center;margin-bottom:8px}
.jn{font-family:'JetBrains Mono',monospace;font-size:11.5px;color:var(--faint)}
.jkind{font-family:'JetBrains Mono',monospace;font-size:10.5px;color:var(--amber);border:1px solid var(--amber);border-radius:20px;padding:2px 10px}
.userq{font-family:'JetBrains Mono',monospace;font-size:15px;color:var(--amber);background:var(--panel2);border:1px solid var(--border);border-left:3px solid var(--amber);border-radius:10px;padding:12px 16px;margin:6px 0 16px}
.steps{display:flex;flex-direction:column;gap:8px;margin:8px 0 18px}
.step{display:grid;grid-template-columns:108px 1fr 64px;gap:12px;align-items:start;background:var(--panel);
  border:1px solid var(--border);border-radius:10px;padding:11px 14px}
.step .actor{font-family:'JetBrains Mono',monospace;font-size:11px;border:1px solid;border-radius:14px;padding:3px 0;text-align:center;height:fit-content}
.step .stepbody .steptext{font-size:14.5px;color:var(--text);opacity:.95;line-height:1.45}
.step .stepuses{font-family:'JetBrains Mono',monospace;font-size:11.5px;color:var(--faint);margin-top:4px}
.step .tag{font-family:'JetBrains Mono',monospace;font-size:10.5px;border:1px solid;border-radius:12px;padding:3px 0;text-align:center;height:fit-content}

.viewnav{display:flex;justify-content:space-between;gap:12px;padding:30px 0 10px;border-top:1px solid var(--border);margin-top:18px}
.viewnav a{font-family:'JetBrains Mono',monospace;font-size:13px;color:var(--muted);max-width:46%}
.viewnav a:hover{color:var(--violet)}
.viewnav .nx{text-align:right}
.viewnav .lbl{display:block;font-size:11px;color:var(--faint);text-transform:uppercase;letter-spacing:.08em;margin-bottom:3px}

/* journey schematic + click-to-reveal walkthrough */
figure.jflow{padding:18px 16px}
details.walk{margin:4px 0 18px;border:1px solid var(--border);border-radius:10px;background:var(--panel);overflow:hidden}
details.walk>summary{cursor:pointer;font-family:'JetBrains Mono',monospace;font-size:12.5px;color:var(--violet);padding:12px 16px;list-style:none}
details.walk>summary::-webkit-details-marker{display:none}
details.walk>summary:hover{background:var(--panel2)}
details.walk[open]>summary{border-bottom:1px solid var(--border)}
.walkbody{padding:8px 16px 6px}
.walkbody .steps{padding:0;margin:0 0 4px}
.grouphdr{font-family:'JetBrains Mono',monospace;font-size:12.5px;color:var(--violet);font-weight:600;margin:16px 0 8px;display:flex;align-items:center;gap:9px}
.grouphdr .a2{font-size:9.5px;color:var(--faint);border:1px solid var(--border);border-radius:10px;padding:1px 8px;letter-spacing:.04em;font-weight:400}
.handoffbar{font-family:'JetBrains Mono',monospace;font-size:11px;color:var(--green);background:var(--panel2);border:1px dashed var(--green);border-radius:8px;padding:8px 12px;margin:12px 0 6px}

/* tool reference code */
.codewrap{margin:24px 0 8px}
.codehead{font-family:'JetBrains Mono',monospace;font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;margin-bottom:9px;font-weight:600}
.codewrap pre{margin:0;line-height:1.55}
.cm{color:var(--faint)}

/* journey tabs */
.jtabs{display:flex;gap:4px;margin:16px 0 14px;border-bottom:1px solid var(--border)}
.jtab{font-family:'JetBrains Mono',monospace;font-size:12.5px;color:var(--muted);background:none;border:none;border-bottom:2px solid transparent;padding:9px 14px;cursor:pointer;margin-bottom:-1px}
.jtab.on{color:var(--violet);border-bottom-color:var(--violet)}
.jtab:hover{color:var(--text)}
.jpanel.hidden{display:none}
.handoffbar.decision{color:var(--violet);border-style:solid;border-color:var(--violet)}

/* context-window trace */
.ctxtrace{display:flex;flex-direction:column;gap:10px;margin:6px 0 4px}
.ctxstep{border:1px solid var(--border);border-radius:10px;background:var(--panel);padding:13px 15px}
.ctxstep-hd{font-family:'JetBrains Mono',monospace;font-size:12.5px;color:var(--muted);margin-bottom:9px;line-height:1.5}
.ctxstep-hd .ctxn{display:inline-block;width:20px;height:20px;line-height:19px;text-align:center;border-radius:50%;background:var(--panel2);border:1px solid var(--border);color:var(--text);margin-right:8px;font-size:11px}
.ctxstep-hd b{color:var(--text)}
.ctxadd{color:var(--green);margin-left:4px}
.ctxwin{border:1px dashed var(--border);border-radius:8px;padding:11px 12px;background:var(--panel2)}
.ctxwin-hd{font-family:'JetBrains Mono',monospace;font-size:10px;letter-spacing:.07em;text-transform:uppercase;color:var(--faint);margin-bottom:9px}
.ctxitems{display:flex;flex-wrap:wrap;gap:6px}
.ctxitem{font-family:'JetBrains Mono',monospace;font-size:11.5px;color:var(--muted);background:var(--panel);border:1px solid var(--border);border-radius:6px;padding:4px 9px}
.ctxitem.new{color:var(--green);border-color:var(--green);background:color-mix(in srgb,var(--green) 9%,transparent);font-weight:500}

/* runtime coverage */
.covlegend{display:flex;flex-direction:column;gap:8px;margin:8px 0 16px;padding:15px 17px;border:1px solid var(--border);border-radius:12px;background:var(--panel)}
.covleg{display:flex;align-items:center;gap:12px;font-size:13.5px;color:var(--muted)}
.covmech{font-family:'JetBrains Mono',monospace;font-size:10.5px;border:1px solid;border-radius:20px;padding:2px 10px;white-space:nowrap}
.covsum{font-family:'JetBrains Mono',monospace;font-size:13px;color:var(--green);margin:0 0 18px}
.covsum b{color:var(--text)}
.covgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(335px,1fr));gap:14px;margin:0 0 18px}
.covcard{border:1px solid var(--border);border-radius:14px;background:var(--panel);padding:18px;box-shadow:var(--shadow)}
.covtop{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px}
.covid{font-family:'JetBrains Mono',monospace;font-size:11.5px;color:var(--faint);letter-spacing:.03em}
.covverdict{font-family:'JetBrains Mono',monospace;font-size:10.5px;color:var(--green);border:1px solid var(--green);border-radius:20px;padding:2px 9px}
.covq{font-size:15px;color:var(--text);line-height:1.4;margin-bottom:12px;font-weight:500}
.covmeta{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:11px}
.covjourney{font-family:'JetBrains Mono',monospace;font-size:11.5px;color:var(--muted)}
.covhow{font-size:13.5px;color:var(--muted);line-height:1.5}

/* clickable hotspot + brain-return modal */
.jr-hotspot{cursor:pointer}
.jr-hotspot:hover{opacity:.6}
.modal{position:fixed;inset:0;z-index:200;display:none}
.modal.open{display:block}
.modal-bg{position:absolute;inset:0;background:rgba(8,8,10,.55);backdrop-filter:blur(3px)}
.modal-card{position:relative;max-width:780px;width:calc(100% - 36px);max-height:86vh;overflow:auto;margin:6vh auto;background:var(--panel);border:1px solid var(--border);border-radius:16px;padding:28px 30px 26px;box-shadow:0 24px 70px rgba(0,0,0,.45)}
.modal-x{position:absolute;top:14px;right:18px;background:none;border:none;color:var(--muted);font-size:26px;line-height:1;cursor:pointer}
.modal-x:hover{color:var(--text)}
.modal-hd{font-size:20px;font-weight:700;letter-spacing:-.01em;color:var(--text);margin:0 30px 6px 0}
.modal-hd span{color:var(--violet);font-weight:600}
.modal-sub{color:var(--muted);font-size:14px;line-height:1.55;margin:0 0 14px}
.modal-sub b{color:var(--text);font-weight:600}
.modal-sec{margin:16px 0}
.modal-sec-hd{font-family:'JetBrains Mono',monospace;font-size:12px;letter-spacing:.03em;color:var(--violet);margin-bottom:8px;font-weight:600}
.modal-card pre{margin:0}
.modal-card code{font-size:12.5px;line-height:1.55}

/* interactive figures + per-node popover */
figure.popfig{overflow:visible;position:relative}
.mf-hint{font-family:'JetBrains Mono',monospace;font-size:12px;color:var(--violet);margin-bottom:10px;line-height:1.45}
.node-hot{cursor:pointer}
.node-hot:hover{opacity:.82}
.node-pop{position:absolute;display:none;z-index:30;width:316px;background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:14px 15px;box-shadow:0 16px 44px rgba(0,0,0,.32);font-size:13px;line-height:1.5}
.node-pop .np-hd{font-family:'JetBrains Mono',monospace;font-size:11.5px;font-weight:700;letter-spacing:.03em;margin-bottom:6px;color:var(--violet)}
.node-pop .np-hd.det{color:var(--green)}
.node-pop .np-hd.neu{color:var(--text)}
.node-pop .np-b{color:var(--text);opacity:.92;margin:0 0 6px}
.node-pop .np-b b{font-weight:600}
.node-pop code{font-family:'JetBrains Mono',monospace;font-size:12px;color:var(--green)}
.node-pop .np-ledger{display:flex;flex-direction:column;gap:4px;margin:7px 0;padding:9px 11px;background:var(--panel2);border:1px solid var(--border);border-radius:8px;font-family:'JetBrains Mono',monospace;font-size:11.5px}
.node-pop .np-ledger .sl{color:var(--text)}
.node-pop .np-ledger .sl b{color:var(--green);font-weight:600}
.node-pop .np-ledger .sl i{color:var(--faint);font-style:normal}
.node-pop .np-link{color:var(--violet);cursor:pointer;font-size:12px;margin-top:6px;font-family:'JetBrains Mono',monospace}
.node-pop .np-link:hover{text-decoration:underline}

footer{padding:54px 0 80px;border-top:1px solid var(--border);color:var(--faint);font-family:'JetBrains Mono',monospace;font-size:12px;margin-top:30px}
footer b{color:var(--muted)}
@media(max-width:680px){body{font-size:16px}.step{grid-template-columns:92px 1fr 52px;gap:9px}.hero{padding:44px 0 18px}}
"""

THEME_INIT = ("(function(){var t=localStorage.getItem('chia-theme')||'light';"
              "document.documentElement.setAttribute('data-theme',t);})();")

JS = r"""
function setTheme(t){document.documentElement.setAttribute('data-theme',t);localStorage.setItem('chia-theme',t);
  document.getElementById('themeBtn').textContent=(t==='dark'?'☀ light':'☾ dark');}
document.getElementById('themeBtn').onclick=function(){
  setTheme(document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark');};
setTheme(document.documentElement.getAttribute('data-theme'));
function route(){var h=(location.hash||'#home').slice(1)||'home';var found=false;
  document.querySelectorAll('.view').forEach(function(v){var on=(v.id==='view-'+h);v.hidden=!on;if(on)found=true;});
  if(!found){document.getElementById('view-home').hidden=false;}
  document.querySelectorAll('.card').forEach(function(c){c.style.borderColor=(c.getAttribute('href')==='#'+h)?'var(--violet)':'';});
  window.scrollTo(0,0);}
window.addEventListener('hashchange',route);route();
document.addEventListener('click',function(e){var t=e.target.closest('.jtab');if(!t)return;
  var art=t.closest('.journey'),name=t.getAttribute('data-tab');
  art.querySelectorAll('.jtab').forEach(function(b){b.classList.toggle('on',b===t);});
  art.querySelectorAll('.jpanel').forEach(function(p){p.classList.toggle('hidden',p.getAttribute('data-panel')!==name);});});
"""

GATE = ('<div class="gate" id="gate"><div class="box">'
        '<div class="lock">🔒</div>'
        '<h3>Context Engineering of Chia</h3>'
        '<p>Internal · Vizuara × Ramco. Enter the access code to continue.</p>'
        '<input id="gatePass" type="password" placeholder="Access code" autocomplete="off" autofocus>'
        '<button id="gateBtn">Enter →</button>'
        '<div class="err" id="gateErr"></div>'
        '<div class="brandline">▮ ramco · chia · context engineering</div>'
        '</div></div>')

GATE_JS = r"""
(function(){var PASS='vizuara-ramco';var gate=document.getElementById('gate');
function unlock(){document.body.classList.remove('locked');gate.style.display='none';}
if(sessionStorage.getItem('chia_ok')==='1'){unlock();return;}
var inp=document.getElementById('gatePass'),btn=document.getElementById('gateBtn'),err=document.getElementById('gateErr');
function go(){if((inp.value||'').trim().toLowerCase()===PASS){sessionStorage.setItem('chia_ok','1');unlock();}
else{err.textContent='Incorrect access code.';inp.value='';inp.focus();}}
btn.addEventListener('click',go);inp.addEventListener('keydown',function(e){if(e.key==='Enter')go();});})();
"""

# ----- "returns journey id(s)" detail modal: the Brain-return format + the handoff -----
_BR_SINGLE = r'''{
  "kind": "single",
  "journey_id": "po_create_direct",                       // the id only — the Finder locates the file
  "guard": "PR.state == Approved AND uncovered_qty > 0",  // a STATE precondition, attached by the Brain
  "termination": ["create", "create-and-approve"]
}'''
_BR_COMPOSITE = r'''{
  "kind": "composite",
  "order": ["approve_pr", "create_po", "approve_po"],       // the sequence Chia runs
  "journeys": {
    "approve_pr": { "guard": "PR.state == Fresh" },
    "create_po":  { "guard": "—", "termination": ["create", "create-and-approve"] },
    "approve_po": { "guard": "PO.state == Fresh" }
  },
  "connections": [
    {
      "from": "approve_pr", "to": "create_po",
      "handoff": {
        "kind": "field_map",                                // deterministic copy — no LLM
        "map": [
          { "from": "approve_pr.pr_no",         "to": "create_po.prcov_pr_no" },
          { "from": "approve_pr.supplier_code", "to": "create_po.supplier_code" },
          { "from": "approve_pr.item_lines",    "to": "create_po.lines" }
        ]
      }
    },
    {
      "from": "create_po", "to": "approve_po",
      "handoff": { "kind": "field_map",
                   "map": [ { "from": "create_po.po_no", "to": "approve_po.po_no" } ] }
    }
  ]
}'''
_BR_DECISION = r'''{
  "from": "po_search", "to": "supplier_status",
  "handoff": {
    "kind": "decision",            // a HANDOFF AGENT (LLM) runs here — non-deterministic
    "decide": "dedupe the active POs to DISTINCT suppliers, then reframe the query",
    "in":  "po_search.results[].supplier_code",     // 240 rows, many duplicates
    "out": "supplier_status.supplier_set"           // 57 distinct suppliers
  }
}'''
_BR_FILE = r'''// po_create_direct.json — LOCATED by the Finder, never loaded whole into context
{
  "journey": { "journey_id": "po_create_direct", "activity_code": "PoCrt", "title": "Create Direct PO" },
  "slots": [                       // 197 — the Resolver reads ONLY {slot_id, description, lookup_service}
    { "slot_id": "supplier_code", "requirement": "must_fill",
      "fill_behaviour": "lookup", "lookup_service": "supplier_help",
      "description": "Supplier (SUPP component). Unconditionally mandatory." },
    { "slot_id": "quantity", "requirement": "must_fill", "fill_behaviour": "user_entry" }
    // … 195 more slots
  ],
  "tools":  [ /* 146 Ramco services */ ],
  "rules":  [ /* 493 validations — server-owned, surfaced at commit */ ],
  "flow": { }, "variants": [ ], "termination": { }
}'''

def _brsec(title, code):
    return (f'<div class="modal-sec"><div class="modal-sec-hd">{esc(title)}</div>'
            f'<pre><code>{hljson(code)}</code></pre></div>')

BRAIN_MODAL = (
    '<div class="modal" id="brModal" aria-hidden="true">'
    '<div class="modal-bg" data-close></div>'
    '<div class="modal-card" role="dialog" aria-modal="true" aria-label="Brain return format">'
    '<button class="modal-x" data-close aria-label="Close">×</button>'
    '<div class="modal-hd">What “returns journey id(s)” carries <span>— and how the handoff is wired</span></div>'
    '<p class="modal-sub">This arrow hands Chia a lightweight <b>plan</b> — ids, connections, field map, order and guards. '
    'It is <b>not</b> the 197-slot journey body; that stays in the journey-file DB and is located by the Finder.</p>'
    + _brsec("① Single journey", _BR_SINGLE)
    + _brsec("② Composite — ordered chain + field-map handoff", _BR_COMPOSITE)
    + _brsec("③ When the handoff is a DECISION, not a copy (a Handoff agent runs)", _BR_DECISION)
    + _brsec("④ The journey FILE the Finder locates (stays in the DB)", _BR_FILE)
    + '</div></div>')

MODAL_JS = r"""
(function(){var m=document.getElementById('brModal');if(!m)return;
document.addEventListener('click',function(e){
  if(e.target.closest&&e.target.closest('.jr-hotspot')){m.classList.add('open');return;}
  if(e.target.closest&&e.target.closest('[data-close]')){m.classList.remove('open');}});
document.addEventListener('keydown',function(e){if(e.key==='Escape')m.classList.remove('open');});})();
"""

# ----- interactive walkthrough: per-node detail for the example query -----
NODE_DETAILS = {
 "user": '<div class="np-hd det">USER QUERY</div>'
         '<div class="np-b">“Raise a PO on supplier <b>S001</b> for <b>100</b> units of <b>ITEM-100</b>.” — free-text input; the only non-fixed thing in the whole run.</div>',
 "agent1": '<div class="np-hd det">AGENT 1 · intent</div>'
           '<div class="np-b">Recognizes it needs a journey and relays the message to the Brain SDK as a tool call. Deterministic — it does no reasoning about the journey itself.</div>',
 "brain": '<div class="np-hd">BRAIN SDK</div>'
          '<div class="np-b">Ranks the journey graph and returns the <b>plan</b>: journey = <code>po_create_direct</code>, guard, termination = create | create-and-approve. Ids + connections + order — <b>not</b> the JSON.</div>'
          '<div class="np-link">▸ see the full return format</div>',
 "finder": '<div class="np-hd det">1 · FINDER</div>'
           '<div class="np-b">Locates <code>po_create_direct.json</code> in the journey-file DB and returns a <b>handle</b> (uri + version). The 197-slot file is <b>not</b> loaded into context.</div>',
 "resolver": '<div class="np-hd">2 · RESOLVER — which slots get filled</div>'
             '<div class="np-b">Reads the thin slot view and maps the query into the slot ledger:</div>'
             '<div class="np-ledger">'
             '<span class="sl"><b>supplier_code</b> = S001 <i>· user · keyword</i></span>'
             '<span class="sl"><b>quantity</b> = 100 <i>· user · keyword</i></span>'
             '<span class="sl"><b>item_code</b> = ITEM-100 <i>· user · keyword</i></span>'
             '<span class="sl"><b>currency</b> = USD <i>· lookup (supplier cascade)</i></span>'
             '<span class="sl"><b>po_date</b> = today <i>· default</i></span>'
             '<span class="sl">need_by · ship_from <i>· still empty → asks the user</i></span>'
             '</div>'
             '<div class="np-b">Fires the supplier service → <b>S001 validated ✓</b>. Output: the ledger + algorithm <code>create_po</code> + auth verdict.</div>',
 "exec": '<div class="np-hd det">3 · EXECUTIONER</div>'
         '<div class="np-b">Takes the slot ledger and runs <code>create_po</code> step by step as deterministic code (no LLM): validate header → stage the line → apply defaults → commit. Then fires CreatePO.</div>',
 "slotview": '<div class="np-hd det">thin slot view</div>'
             '<div class="np-b">The Resolver’s input — only <code>slot_id · description · lookup_service</code> per slot, e.g. <code>supplier_code · lookup: supplier_help</code>. The 197-slot body stays in the DB.</div>',
 "api": '<div class="np-hd det">RAMCO APIs</div>'
        '<div class="np-b">CreatePO fires with the assembled body → returns <b>PO-88012</b> in state <b>Fresh</b>. The output <code>po_no</code> is field-mapped into context for any next journey.</div>',
 "ctx": '<div class="np-hd neu">CONTEXT WINDOW · a thin mirror</div>'
        '<div class="np-b">What’s in the prompt right now: recent turns · memory · Brain return (ids+map+order) · <b>slot snapshot</b> (a mirror of the ledger) · chosen-algorithm <b>name</b> · auth. The authoritative ledger + full history live in <b>session state</b>. OUT: the full journey JSON and the algorithm body.</div>',
 "comp-j1": '<div class="np-hd">Journey 1 · approve_pr</div>'
            '<div class="np-b">Agent 2 runs F→R→E: Finder locates <code>approve_pr.json</code>, Resolver maps <code>pr_no=4685</code>, Executioner fires ApprovePR → PR 4685 <b>Approved</b>.</div>',
 "comp-j2": '<div class="np-hd">Journey 2 · create_po</div>'
            '<div class="np-b">F→R→E: the Resolver pre-fills PO slots from the PR field-map and fires the standard-supplier service; Executioner fires CreatePO → PO <b>Fresh</b>.</div>',
 "comp-j3": '<div class="np-hd">Journey 3 · approve_po</div>'
            '<div class="np-b">Loaded only if not approved inline. Resolver checks authorization; Executioner fires ApprovePO → PO <b>Open</b>.</div>',
 "comp-h1": '<div class="np-hd det">Handoff ① · approve_pr → create_po</div>'
            '<div class="np-b">Type: <b>FIELD-MAP</b> (deterministic). Copies <code>pr_no→prcov_pr_no</code>, supplier_code and item_lines into the PO slots. No reasoning.</div>',
 "comp-h2": '<div class="np-hd">Handoff ② · create_po → approve_po</div>'
            '<div class="np-b">Type: <b>DECISION</b>. The create_po termination + authorization decide: approve <b>inline now</b> (if authorized) or load approve_po as a <b>separate</b> journey.</div>',
}
NODE_DETAILS_JS = "var NODE_DETAILS = " + json.dumps(NODE_DETAILS) + ";\n" + r"""
(function(){
  function hideAll(except){document.querySelectorAll('.node-pop').forEach(function(p){if(p!==except)p.style.display='none';});}
  document.addEventListener('click',function(e){
    if(e.target.closest && e.target.closest('.np-link')){var m=document.getElementById('brModal');if(m)m.classList.add('open');hideAll();return;}
    if(e.target.closest && e.target.closest('.jr-hotspot')){hideAll();return;}
    var n=e.target.closest && e.target.closest('.node-hot');
    if(n){
      var fig=n.closest('.popfig'), pop=fig&&fig.querySelector('.node-pop'), key=n.getAttribute('data-node');
      if(pop && NODE_DETAILS[key]){
        hideAll(pop); pop.innerHTML=NODE_DETAILS[key];
        var nr=n.getBoundingClientRect(), fr=fig.getBoundingClientRect();
        var left=nr.left-fr.left+nr.width/2-160; left=Math.max(6, Math.min(left, fr.width-330));
        pop.style.left=left+'px'; pop.style.top=(nr.top-fr.top+nr.height+8)+'px'; pop.style.display='block';
      }
      e.stopPropagation(); return;
    }
    if(!(e.target.closest && e.target.closest('.node-pop'))) hideAll();
  });
})();
"""

# ----- commenting layer (anchored comments · resolve · reply). localStorage adapter (swap for a shared backend). -----
COMMENTS_CSS = r"""
.tbtn.cmt{display:inline-flex;align-items:center;gap:5px}
.cmt-anchor-el{position:relative}
.cmt-add-btn{position:absolute;left:-30px;top:4px;width:24px;height:24px;border-radius:7px;border:1px solid var(--border);background:var(--panel);color:var(--violet);cursor:pointer;font-size:12px;line-height:1;opacity:0;transition:.12s;padding:0;z-index:6}
figure.cmt-anchor-el .cmt-add-btn{left:auto;right:12px;top:12px}
.cmt-anchor-el:hover .cmt-add-btn{opacity:1}
.cmt-add-btn:hover{border-color:var(--violet)}
.cmt-badge{position:absolute;top:6px;right:6px;background:var(--violet);color:#fff;font-family:'JetBrains Mono',monospace;font-size:10px;border-radius:11px;padding:2px 7px;z-index:6}
figure.cmt-anchor-el .cmt-badge{top:12px;right:auto;left:12px}
.cmt-flash{animation:cmtflash 1.5s ease}
@keyframes cmtflash{30%{box-shadow:0 0 0 3px var(--violet)}}
.cmt-side{position:fixed;top:0;right:0;height:100vh;width:362px;max-width:90vw;background:var(--panel);border-left:1px solid var(--border);z-index:120;transform:translateX(100%);transition:transform .22s ease;display:flex;flex-direction:column;box-shadow:-12px 0 40px rgba(0,0,0,.18)}
.cmt-side.open{transform:none}
.cmt-head{display:flex;justify-content:space-between;align-items:center;padding:18px 18px 12px;border-bottom:1px solid var(--border);font-weight:700;font-size:16px;color:var(--text)}
.cmt-head button{background:none;border:none;color:var(--muted);font-size:20px;cursor:pointer;line-height:1}
.cmt-filter{display:flex;gap:6px;padding:12px 18px;border-bottom:1px solid var(--border)}
.cmt-filter button{font-family:'JetBrains Mono',monospace;font-size:11.5px;color:var(--muted);background:none;border:1px solid var(--border);border-radius:20px;padding:4px 12px;cursor:pointer}
.cmt-filter button.on{color:var(--violet);border-color:var(--violet)}
.cmt-list{flex:1;overflow:auto;padding:14px 16px}
.cmt-empty{color:var(--muted);font-size:13.5px;line-height:1.55;padding:18px 4px}
.cmt-item{border:1px solid var(--border);border-radius:12px;padding:13px 14px;margin-bottom:12px;background:var(--panel)}
.cmt-item.resolved{opacity:.62}
.cmt-on{font-family:'JetBrains Mono',monospace;font-size:11px;color:var(--violet);cursor:pointer;margin-bottom:7px;border-left:2px solid var(--violet);padding-left:8px;line-height:1.4}
.cmt-on:hover{text-decoration:underline}
.cmt-meta{font-size:12px;color:var(--muted);margin-bottom:6px}
.cmt-meta b{color:var(--text)}
.cmt-res{color:var(--green)}
.cmt-body{font-size:14px;color:var(--text);line-height:1.5;white-space:pre-wrap}
.cmt-reply{margin:9px 0 0 10px;padding-left:10px;border-left:2px solid var(--border);font-size:13px;color:var(--text)}
.cmt-reply b{color:var(--text)} .cmt-reply span{color:var(--faint);font-size:11px}
.cmt-replybox{display:flex;gap:6px;margin-top:10px}
.cmt-replybox input{flex:1;background:var(--panel2);border:1px solid var(--border);border-radius:8px;padding:7px 10px;color:var(--text);font-size:13px;outline:none}
.cmt-replybox button{background:none;border:1px solid var(--border);border-radius:8px;color:var(--muted);font-size:12px;padding:0 12px;cursor:pointer}
.cmt-item-actions{display:flex;gap:8px;margin-top:10px}
.cmt-item-actions button{font-family:'JetBrains Mono',monospace;font-size:11.5px;background:none;border:1px solid var(--border);border-radius:8px;padding:4px 10px;cursor:pointer;color:var(--muted)}
.cmt-item-actions button[data-resolve]{color:var(--green);border-color:var(--green)}
.cmt-composer{position:absolute;display:none;z-index:130;width:320px;background:var(--panel);border:1px solid var(--violet);border-radius:12px;padding:14px;box-shadow:0 16px 44px rgba(0,0,0,.3)}
.cmt-composer .cmt-anchor{font-family:'JetBrains Mono',monospace;font-size:11px;color:var(--violet);margin-bottom:9px;line-height:1.4}
.cmt-composer input,.cmt-composer textarea{width:100%;background:var(--panel2);border:1px solid var(--border);border-radius:8px;padding:8px 10px;color:var(--text);font-size:13.5px;margin-bottom:8px;outline:none;font-family:inherit}
.cmt-composer textarea{min-height:64px;resize:vertical}
.cmt-composer .cmt-actions{display:flex;justify-content:flex-end;gap:8px}
.cmt-composer button{font-size:12.5px;border-radius:8px;padding:6px 14px;cursor:pointer;border:1px solid var(--border);background:var(--panel);color:var(--text)}
#cmtSubmit{background:var(--violet);color:#fff;border:none}
.cmt-note{position:fixed;bottom:14px;left:50%;transform:translateX(-50%);z-index:115;background:var(--panel);border:1px solid var(--amber);color:var(--text);font-size:12.5px;border-radius:20px;padding:8px 16px;box-shadow:0 8px 24px rgba(0,0,0,.2);font-family:'JetBrains Mono',monospace}
.cmt-note b{color:var(--amber)} .cmt-note span{text-decoration:underline;cursor:pointer;color:var(--muted)}
.cmt-selbar{position:absolute;display:none;z-index:135}
.cmt-selbar button{background:var(--violet);color:#fff;border:none;border-radius:8px;font-size:12.5px;padding:7px 13px;cursor:pointer;box-shadow:0 6px 20px rgba(0,0,0,.3);font-family:'JetBrains Mono',monospace}
mark.cmt-hl{background:color-mix(in srgb,var(--amber) 30%,transparent);color:inherit;border-radius:2px;cursor:pointer;padding:0 1px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
mark.cmt-hl:hover{background:color-mix(in srgb,var(--amber) 48%,transparent)}
mark.cmt-hl.resolved{background:color-mix(in srgb,var(--green) 20%,transparent)}
.cmt-item.flash{box-shadow:0 0 0 2px var(--violet)}
.cmt-on.txt{font-style:italic}
"""

COMMENTS_SIDEBAR = (
 '<div class="cmt-side" id="cmtSide">'
 '<div class="cmt-head"><span>Comments</span><button id="cmtClose" aria-label="Close">✕</button></div>'
 '<div class="cmt-filter"><button data-f="open" class="on">Open</button><button data-f="all">All</button><button data-f="resolved">Resolved</button></div>'
 '<div class="cmt-list" id="cmtList"></div></div>'
 '<div class="cmt-composer" id="cmtComposer">'
 '<div class="cmt-anchor" id="cmtAnchorLabel"></div>'
 '<input id="cmtAuthor" placeholder="Your name" autocomplete="off">'
 '<textarea id="cmtBody" placeholder="Add a comment…"></textarea>'
 '<div class="cmt-actions"><button id="cmtCancel">Cancel</button><button id="cmtSubmit">Comment</button></div></div>'
 '<div class="cmt-selbar" id="cmtSelBar"><button id="cmtSelAdd">💬 Comment</button></div>'
 '<div class="cmt-note" id="cmtNote">💬 <b>Shared comments</b> — <b>select any text</b> to comment on it, or hover a heading/figure and click 💬. <span id="cmtNoteX">got it</span></div>'
)

FB_CONFIG = {
  "apiKey": "AIzaSyBl9CD7yeOce8EwvCm6oINe6FGap4DLrGA",
  "authDomain": "chia-review-2026.firebaseapp.com",
  "projectId": "chia-review-2026",
  "storageBucket": "chia-review-2026.firebasestorage.app",
  "messagingSenderId": "974902630883",
  "appId": "1:974902630883:web:d23fb97ab574db74ada8d6",
}
COMMENTS_JS = "var FB_CONFIG = " + json.dumps(FB_CONFIG) + ";\n" + r"""
(function(){
  var LSKEY='chia_comments_v1';
  function uid(){return 'c'+Date.now().toString(36)+Math.random().toString(36).slice(2,7);}
  function getName(){return localStorage.getItem('chia_cmt_name')||'';}
  function setName(n){localStorage.setItem('chia_cmt_name',n);}
  function esc(s){return (s==null?'':String(s)).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
  function ago(ts){var s=(Date.now()-ts)/1000;if(s<60)return'just now';if(s<3600)return Math.floor(s/60)+'m ago';if(s<86400)return Math.floor(s/3600)+'h ago';return new Date(ts).toLocaleDateString();}
  function cssEsc(s){return s.replace(/["\\]/g,'\\$&');}
  var db=null;try{if(window.firebase&&FB_CONFIG&&FB_CONFIG.apiKey){firebase.initializeApp(FB_CONFIG);db=firebase.firestore();}}catch(e){db=null;}
  var Store={all:[],subs:[],
    init:function(){var self=this;
      if(db){db.collection('comments').onSnapshot(function(snap){self.all=snap.docs.map(function(d){var o=d.data();o.id=d.id;o.replies=o.replies||[];return o;});self._emit();},function(err){console.warn('comments:',err&&err.message);});}
      else{this._read();window.addEventListener('storage',function(e){if(e.key===LSKEY)self._read();});}
    },
    _read:function(){try{this.all=JSON.parse(localStorage.getItem(LSKEY)||'[]');}catch(e){this.all=[];}this._emit();},
    _write:function(){localStorage.setItem(LSKEY,JSON.stringify(this.all));this._emit();},
    _emit:function(){this.subs.forEach(function(f){f(Store.all);});},
    on:function(f){this.subs.push(f);},
    add:function(c){c.ts=Date.now();c.status='open';c.replies=[];if(db){db.collection('comments').add(c);}else{c.id=uid();this.all.push(c);this._write();}},
    reply:function(id,r){var rep={author:r.author,body:r.body,ts:Date.now()};if(db){var c=this._g(id);var reps=(c&&c.replies?c.replies:[]).concat([rep]);db.collection('comments').doc(id).update({replies:reps});}else{var c2=this._g(id);if(c2){c2.replies.push(rep);this._write();}}},
    setStatus:function(id,st){if(db){db.collection('comments').doc(id).update({status:st});}else{var c=this._g(id);if(c){c.status=st;this._write();}}},
    del:function(id){if(db){db.collection('comments').doc(id)['delete']();}else{this.all=this.all.filter(function(x){return x.id!==id;});this._write();}},
    _g:function(id){return this.all.filter(function(x){return x.id===id;})[0];}
  };
  function anchorOf(el,card){var t=(el.textContent||'').trim().replace(/\s+/g,' ').replace('💬','').slice(0,48);return card+'|'+el.tagName+'|'+t;}
  function scanAnchors(){
    document.querySelectorAll('.view').forEach(function(view){
      var card=view.id.replace('view-','');
      view.querySelectorAll('h2,h3,figure').forEach(function(el){
        if(el.getAttribute('data-anchor'))return;
        el.classList.add('cmt-anchor-el');
        var label=el.tagName==='FIGURE'?('Figure · '+(((el.querySelector('figcaption')||{}).textContent)||'').trim().slice(0,44)):(el.textContent||'').trim().slice(0,60);
        el.setAttribute('data-anchor',anchorOf(el,card));el.setAttribute('data-anchor-label',label);el.setAttribute('data-card',card);
        var b=document.createElement('button');b.className='cmt-add-btn';b.type='button';b.title='Comment on this';b.textContent='💬';
        b.addEventListener('click',function(ev){ev.stopPropagation();openComposer(el);});el.appendChild(b);
        var bd=document.createElement('span');bd.className='cmt-badge';bd.style.display='none';el.appendChild(bd);
      });
    });
  }
  function findEl(a){try{return document.querySelector('[data-anchor="'+cssEsc(a)+'"]');}catch(e){return null;}}
  var composer=document.getElementById('cmtComposer'),cur=null;
  function openComposer(el){
    cur={kind:'element',anchor:el.getAttribute('data-anchor'),label:el.getAttribute('data-anchor-label'),card:el.getAttribute('data-card')};
    document.getElementById('cmtAnchorLabel').textContent='On: '+cur.label;
    document.getElementById('cmtAuthor').value=getName();document.getElementById('cmtBody').value='';
    var r=el.getBoundingClientRect();
    composer.style.top=(window.scrollY+r.bottom+6)+'px';
    composer.style.left=Math.max(10,Math.min(window.scrollX+r.left,document.documentElement.clientWidth-336))+'px';
    composer.style.display='block';setTimeout(function(){document.getElementById('cmtBody').focus();},10);
  }
  function closeComposer(){composer.style.display='none';cur=null;}
  document.getElementById('cmtCancel').addEventListener('click',closeComposer);
  document.getElementById('cmtSubmit').addEventListener('click',function(){
    var author=(document.getElementById('cmtAuthor').value||'').trim()||'Anon';
    var body=(document.getElementById('cmtBody').value||'').trim();
    if(!body||!cur)return;setName(author);
    var c={card:cur.card,author:author,body:body,kind:cur.kind||'element',anchorLabel:cur.label};
    if((cur.kind||'element')==='text'){c.quote=cur.quote;c.prefix=cur.prefix||'';c.suffix=cur.suffix||'';}else{c.anchor=cur.anchor;}
    Store.add(c);
    closeComposer();side.classList.add('open');
  });
  var side=document.getElementById('cmtSide'),filter='open';
  document.getElementById('cmtBtn').addEventListener('click',function(){side.classList.toggle('open');});
  document.getElementById('cmtClose').addEventListener('click',function(){side.classList.remove('open');});
  side.querySelectorAll('.cmt-filter button').forEach(function(bt){bt.addEventListener('click',function(){filter=bt.getAttribute('data-f');side.querySelectorAll('.cmt-filter button').forEach(function(x){x.classList.toggle('on',x===bt);});render();});});
  var nx=document.getElementById('cmtNoteX');if(nx)nx.addEventListener('click',function(){document.getElementById('cmtNote').style.display='none';});
  function render(){
    var list=document.getElementById('cmtList');
    var items=Store.all.slice().sort(function(a,b){return b.ts-a.ts;});
    if(filter!=='all')items=items.filter(function(c){return c.status===filter;});
    if(!items.length){list.innerHTML='<div class="cmt-empty">No '+(filter==='all'?'':filter+' ')+'comments yet.<br><br>Select any text, or hover a heading/figure and click 💬, to comment on that exact spot.</div>';return;}
    list.innerHTML=items.map(function(c){
      var reps=(c.replies||[]).map(function(r){return '<div class="cmt-reply"><b>'+esc(r.author)+'</b> <span>'+ago(r.ts)+'</span><div>'+esc(r.body)+'</div></div>';}).join('');
      return '<div class="cmt-item '+(c.status==='resolved'?'resolved':'')+'" data-id="'+c.id+'">'
        +'<div class="cmt-on'+(c.kind==='text'?' txt':'')+'" data-cid="'+c.id+'">'+esc(c.anchorLabel)+'</div>'
        +'<div class="cmt-meta"><b>'+esc(c.author)+'</b> · '+ago(c.ts)+(c.status==='resolved'?' · <span class="cmt-res">✓ resolved</span>':'')+'</div>'
        +'<div class="cmt-body">'+esc(c.body)+'</div>'+reps
        +'<div class="cmt-replybox"><input placeholder="Reply…" data-reply="'+c.id+'"><button data-replybtn="'+c.id+'">Reply</button></div>'
        +'<div class="cmt-item-actions">'+(c.status==='open'?'<button data-resolve="'+c.id+'">✓ Resolve</button>':'<button data-reopen="'+c.id+'">↺ Reopen</button>')+'<button data-del="'+c.id+'">Delete</button></div></div>';
    }).join('');
    list.querySelectorAll('.cmt-on[data-cid]').forEach(function(e){e.addEventListener('click',function(){gotoComment(e.getAttribute('data-cid'));});});
    list.querySelectorAll('[data-resolve]').forEach(function(e){e.addEventListener('click',function(){Store.setStatus(e.getAttribute('data-resolve'),'resolved');});});
    list.querySelectorAll('[data-reopen]').forEach(function(e){e.addEventListener('click',function(){Store.setStatus(e.getAttribute('data-reopen'),'open');});});
    list.querySelectorAll('[data-del]').forEach(function(e){e.addEventListener('click',function(){if(confirm('Delete this comment?'))Store.del(e.getAttribute('data-del'));});});
    list.querySelectorAll('[data-replybtn]').forEach(function(e){e.addEventListener('click',function(){var id=e.getAttribute('data-replybtn');var inp=list.querySelector('[data-reply="'+id+'"]');var v=(inp.value||'').trim();if(!v)return;Store.reply(id,{author:getName()||'Anon',body:v});});});
  }
  function updCount(){var n=Store.all.filter(function(c){return c.status==='open';}).length;document.getElementById('cmtCount').textContent=n;}
  function renderBadges(){
    document.querySelectorAll('.cmt-badge').forEach(function(b){b.style.display='none';b.textContent='';});
    var by={};Store.all.filter(function(c){return c.status==='open'&&c.kind!=='text'&&c.anchor;}).forEach(function(c){by[c.anchor]=(by[c.anchor]||0)+1;});
    Object.keys(by).forEach(function(a){var el=findEl(a);if(el){var b=el.querySelector('.cmt-badge');if(b){b.textContent='💬'+by[a];b.style.display='inline-flex';}}});
  }
  function gotoComment(id){var c=Store._g(id);if(!c)return;location.hash='#'+c.card;if(window.route)window.route();setTimeout(function(){var el=(c.kind==='text')?document.querySelector('mark.cmt-hl[data-cid="'+c.id+'"]'):findEl(c.anchor);if(el){el.scrollIntoView({block:'center'});el.classList.add('cmt-flash');setTimeout(function(){el.classList.remove('cmt-flash');},1500);}},120);}
  // ---- text highlight engine (re-anchors a quote across reloads) ----
  function textMap(root){var nodes=[],text='',w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:function(n){if(!n.nodeValue)return NodeFilter.FILTER_REJECT;var p=n.parentNode;if(!p||(p.closest&&p.closest('.cmt-add-btn,.cmt-badge,.cmt-side,.cmt-composer,.cmt-selbar,svg,style,script')))return NodeFilter.FILTER_REJECT;return NodeFilter.FILTER_ACCEPT;}}),n;while(n=w.nextNode()){nodes.push({node:n,start:text.length});text+=n.nodeValue;}return {nodes:nodes,text:text};}
  function offsetOf(map,node,off){for(var i=0;i<map.nodes.length;i++){if(map.nodes[i].node===node)return map.nodes[i].start+off;}return -1;}
  function rangeFromOffsets(map,gs,ge){var r=document.createRange(),ds=false;for(var i=0;i<map.nodes.length;i++){var nd=map.nodes[i],a=nd.start,b=nd.start+nd.node.nodeValue.length;if(!ds&&gs>=a&&gs<b){r.setStart(nd.node,gs-a);ds=true;}if(ge>a&&ge<=b){if(!ds)return null;r.setEnd(nd.node,ge-a);return r;}}return null;}
  function wrapRange(range,cid,resolved){var root=range.commonAncestorContainer;if(root.nodeType===3)root=root.parentNode;var w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,null),n,parts=[];while(n=w.nextNode()){if(n.nodeValue&&range.intersectsNode(n))parts.push(n);}parts.forEach(function(tn){var s=(tn===range.startContainer)?range.startOffset:0;var e=(tn===range.endContainer)?range.endOffset:tn.nodeValue.length;if(e<=s)return;var mid=(s>0)?tn.splitText(s):tn;if((e-s)<mid.nodeValue.length)mid.splitText(e-s);var mk=document.createElement('mark');mk.className='cmt-hl'+(resolved?' resolved':'');mk.setAttribute('data-cid',cid);mid.parentNode.insertBefore(mk,mid);mk.appendChild(mid);});}
  function clearHighlights(){document.querySelectorAll('mark.cmt-hl').forEach(function(m){var t=document.createTextNode(m.textContent);m.parentNode.replaceChild(t,m);});}
  function applyHighlight(c){var view=document.getElementById('view-'+c.card);if(!view||!c.quote)return;if(view.querySelector('mark.cmt-hl[data-cid="'+c.id+'"]'))return;var m=textMap(view);var idx=-1;if(c.prefix||c.suffix){idx=m.text.indexOf((c.prefix||'')+c.quote+(c.suffix||''));if(idx>=0)idx+=(c.prefix||'').length;}if(idx<0)idx=m.text.indexOf(c.quote);if(idx<0)return;var range=rangeFromOffsets(m,idx,idx+c.quote.length);if(range){try{wrapRange(range,c.id,c.status==='resolved');}catch(e){}}}
  function applyAll(){clearHighlights();Store.all.forEach(function(c){if(c.kind==='text')applyHighlight(c);});}
  // ---- selection toolbar (select text -> comment) ----
  var selbar=document.getElementById('cmtSelBar'),selData=null;
  function hideSel(){if(selbar)selbar.style.display='none';}
  function initSelection(){
    document.addEventListener('mouseup',function(ev){
      if(ev.target.closest&&ev.target.closest('.cmt-selbar,.cmt-side,.cmt-composer'))return;
      setTimeout(function(){
        var sel=window.getSelection();var txt=((sel&&sel.toString())||'').replace(/\s+/g,' ').trim();
        if(!txt||txt.length<2||txt.length>800||!sel.rangeCount){hideSel();return;}
        var range=sel.getRangeAt(0);var el=range.commonAncestorContainer;el=el.nodeType===3?el.parentNode:el;
        var view=el.closest&&el.closest('.view');
        if(!view||el.closest('.cmt-side,.cmt-composer,.cmt-selbar')){hideSel();return;}
        var m=textMap(view);var gs=offsetOf(m,range.startContainer,range.startOffset),ge=offsetOf(m,range.endContainer,range.endOffset);
        selData={text:txt,card:view.id.replace('view-',''),prefix:gs>=0?m.text.slice(Math.max(0,gs-24),gs):'',suffix:ge>=0?m.text.slice(ge,ge+24):'',range:range.cloneRange()};
        var rect=range.getBoundingClientRect();
        selbar.style.top=(window.scrollY+rect.top-42)+'px';selbar.style.left=(window.scrollX+Math.max(rect.left,8))+'px';selbar.style.display='block';
      },10);
    });
    document.addEventListener('mousedown',function(ev){if(selbar&&!(ev.target.closest&&ev.target.closest('.cmt-selbar')))hideSel();});
    document.getElementById('cmtSelAdd').addEventListener('click',function(ev){
      ev.stopPropagation();if(!selData)return;
      cur={kind:'text',card:selData.card,quote:selData.text,prefix:selData.prefix,suffix:selData.suffix,label:'“'+selData.text.slice(0,60)+(selData.text.length>60?'…':'')+'”'};
      document.getElementById('cmtAnchorLabel').textContent='On: '+cur.label;
      document.getElementById('cmtAuthor').value=getName();document.getElementById('cmtBody').value='';
      var rect=selData.range.getBoundingClientRect();
      composer.style.top=(window.scrollY+rect.bottom+8)+'px';composer.style.left=Math.max(10,Math.min(window.scrollX+rect.left,document.documentElement.clientWidth-336))+'px';composer.style.display='block';
      hideSel();try{window.getSelection().removeAllRanges();}catch(e){}
      setTimeout(function(){document.getElementById('cmtBody').focus();},10);
    });
    document.addEventListener('click',function(ev){var mk=ev.target.closest&&ev.target.closest('mark.cmt-hl');if(!mk)return;var id=mk.getAttribute('data-cid');side.classList.add('open');render();setTimeout(function(){var it=document.querySelector('.cmt-item[data-id="'+id+'"]');if(it){it.scrollIntoView({block:'center'});it.classList.add('flash');setTimeout(function(){it.classList.remove('flash');},1400);}},60);});
  }
  function boot(){scanAnchors();Store.on(function(){render();renderBadges();updCount();applyAll();});Store.init();initSelection();}
  if(document.readyState!=='loading')boot();else document.addEventListener('DOMContentLoaded',boot);
})();
"""

def build():
    data = json.loads(CONTENT.read_text()) if CONTENT.exists() else {"sections": [], "journeys": []}
    secById = {s["id"]: s for s in data.get("sections", [])}
    journeys = data.get("journeys", [])

    # ---------- HUB ----------
    hub = ['<section id="view-home" class="view">']
    hub.append('<header class="hero">'
               '<div class="kicker">Recommendations · for the Chia engineering team</div>'
               '<h1>Context Engineering of<br/>the <span class="g">Chia</span> Chatbot.</h1>'
               '<p class="sub">How a natural-language request becomes a deterministic Ramco transaction — '
               'with the LLM placed at exactly two points, and the heavy journey definitions kept out of the '
               'context window.</p></header>')
    # THE diagram, up top
    hub.append('<div class="leadfig"><figure class="figure masterfig popfig">'
        '<div class="mf-hint">▸ Click any box to see what happens for the example query — “Raise a PO on supplier S001 for 100 units of ITEM-100.”</div>'
        + s_master()
        + '<div class="node-pop"></div>'
        '<figcaption>The Chia chatbot, end to end. The entire pipeline is deterministic (green); only two points are '
        'non-deterministic (violet) — the Brain’s journey selection and the Resolver. Click a box for the concrete example.</figcaption>'
        '</figure></div>')
    hub.append(render_figure("llm_map", "The only two LLM touchpoints in the entire pipeline."))
    # legend
    hub.append('<div class="legend">' + "".join(
        f'<div class="li"><span class="dot" style="background:{c}"></span><b>{n}</b></div>'
        for n, c in [("deterministic", V["green"]), ("non-deterministic — the LLM", V["violet"]),
                     ("kept out of context", V["red"])]) + '</div>')
    # framing = overview prose
    ov = secById.get("overview")
    if ov:
        if ov.get("lede"): hub.append(f'<p class="framing">{esc(ov["lede"])}</p>')
        for b in ov.get("blocks", []): hub.append(render_block(b))
    # cards
    hub.append('<div class="cards-title">Read it by topic — pick a card</div><div class="cards">')
    for cid, num, title, desc, _ in CARDS:
        hub.append(f'<a class="card" href="#{cid}"><div class="n">{num}</div>'
                   f'<h3>{esc(title)}</h3><p>{esc(desc)}</p><span class="go">→</span></a>')
    hub.append('</div></section>')

    # ---------- TOPIC VIEWS ----------
    views = []
    for idx, (cid, num, title, desc, members) in enumerate(CARDS):
        v = [f'<section id="view-{cid}" class="view" hidden>']
        v.append('<div class="viewhead wrap-inner">')
        v.append('<a class="backlink" href="#home">← all topics</a>')
        v.append(f'<div class="eyebrow"><span class="tick"></span>{num} · {esc(title)}</div>')
        v.append(f'<h2>{esc(title)}</h2></div>')
        if members == ["__journeys__"]:
            v.append('<p class="lede">The same two-agent framework runs every request. What changes is where the '
                     'work lands — how much the Resolver must reason, whether a logic gate is hidden inside the '
                     'journey, and whether a handoff is a field-map or a decision. Each journey has three tabs: '
                     '<b>Flow</b> (the schematic), <b>Context window</b> (how the context fills, step by step), and '
                     '<b>Walkthrough</b> (the full text).</p>')
            for n, j in enumerate(journeys, 1): v.append(render_journey(j, n))
        elif members == ["__coverage__"]:
            v.append(render_coverage())
        else:
            if cid == "composite":
                v.append('<figure class="figure popfig">'
                         '<div class="mf-hint">▸ Click a journey or a handoff marker for the concrete example. The three cards below are the kinds of handoff.</div>'
                         + s_composite_hero()
                         + '<div class="node-pop"></div>'
                         '<figcaption>The composite journey: Agent 2 runs once per journey, and each handoff between journeys is one of three kinds — '
                         'a deterministic field-map, a deterministic decision node, or an LLM decision agent.</figcaption>'
                         '</figure>')
            elif cid == "context-switching":
                v.append('<figure class="figure">' + s_context_switch()
                         + '<figcaption>One conversation, four agents, one shared session — with teardown. Journey 1 (Agents 1 &amp; 2) fills slots over its own private context and writes the ledger into ②. The user switches; the Brain gate persists a suspended frame — the partial ledger plus a cursor at the pending slot (need_by). Journey 2 (Agents 3 &amp; 4) runs with a brand-new context but the SAME session ②. When Journey 2 finishes, only its context + working slots are discarded — ② survives because Journey 1 is still on the stack; the orchestrator pops that frame and resumes at the cursor. The whole session ② is dropped only when the conversation ends (idle-TTL / explicit close).</figcaption></figure>')
            for mid in members:
                sec = secById.get(mid)
                if sec: v.append(render_section(sec, show_heading=(len(members) > 1)))
            if cid in TOOL_CODE:
                v.append(render_tool_code(cid))
        # prev / next
        prev = CARDS[idx-1] if idx > 0 else None
        nxt = CARDS[idx+1] if idx < len(CARDS)-1 else None
        nav = ['<div class="viewnav">']
        nav.append(f'<a href="#{prev[0]}"><span class="lbl">← previous</span>{esc(prev[2])}</a>' if prev else '<span></span>')
        nav.append(f'<a class="nx" href="#{nxt[0]}"><span class="lbl">next →</span>{esc(nxt[2])}</a>' if nxt else '<span></span>')
        nav.append('</div>')
        v.append("".join(nav))
        v.append('</section>')
        views.append("\n".join(v))

    page = f"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Context Engineering of the Chia Chatbot</title>
<script>{THEME_INIT}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
<style>{CSS}{COMMENTS_CSS}</style>
</head><body class="locked">
{GATE}
<script>{GATE_JS}</script>
<div class="topbar"><div class="wrap">
  <a class="brand" href="#home">▮ ramco · <b>chia</b> · context engineering</a>
  <div class="tbtns"><button class="tbtn cmt" id="cmtBtn">💬 <span id="cmtCount">0</span></button><button class="tbtn" id="themeBtn">theme</button></div>
</div></div>
<div class="wrap">
{''.join(hub)}
{''.join(views)}
<footer>
  <p><b>Context Engineering of the Chia Chatbot</b> — internal teaching note · two agents · three tools.</p>
  <p>Green = deterministic · Violet = non-deterministic (the LLM). All schematics are hand-built, theme-aware SVG.</p>
</footer>
</div>
{BRAIN_MODAL}
{COMMENTS_SIDEBAR}
<script>{JS}</script>
<script>{MODAL_JS}</script>
<script>{NODE_DETAILS_JS}</script>
<script src="https://www.gstatic.com/firebasejs/10.12.5/firebase-app-compat.js"></script>
<script src="https://www.gstatic.com/firebasejs/10.12.5/firebase-firestore-compat.js"></script>
<script>{COMMENTS_JS}</script>
</body></html>"""
    OUT.write_text(page)
    print(f"wrote {OUT}  ({len(page)} bytes)  cards={len(CARDS)} sections={len(secById)} journeys={len(journeys)}")

if __name__ == "__main__":
    build()
