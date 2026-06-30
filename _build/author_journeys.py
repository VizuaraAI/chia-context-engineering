#!/usr/bin/env python3
"""Re-author the dynamic journeys.
 - per-journey loop is Finder -> Resolver -> Executioner (Resolver fires lookup/validation
   services to build the slot ledger, then hands it to the Executioner).
 - handoffs between journeys are typed: {"kind":"map"} (deterministic field-map) or
   {"kind":"decision"} (a Handoff AGENT / LLM dedupes/reframes — not a 1:1 copy).
 - each journey carries a `context_trace` (incremental `add` per step) so the site can show
   how the LLM's context window fills and changes as the algorithm runs.
Writes the `journeys` array into _build/content.json (sections untouched)."""
import json
from pathlib import Path
CJ = Path(__file__).resolve().parent / "content.json"

def S(group, actor, text, uses="", llm=False):
    return {"group": group, "actor": actor, "text": text, "uses": uses, "llm": llm}

def handoff(brain=""):
    return [
        S("h", "Agent 1", "Relays the request to the Brain SDK once — it does not reason about the journey itself.", "Brain SDK (tool call)", False),
        S("h", "Brain SDK", brain, "journey knowledge graph (graph-ranking)", True),
    ]

def CT(step, *add):
    return {"step": step, "add": list(add)}

J = []

# ---------------- J1 · Stainless (chain: fetch_pr -> create_po -> approve_po) ----------------
J.append({
 "id":"stainless","title":"Stainless steel sourcing","kind":"chain","userQuery":"Source 1000 units of 6mm stainless steel rod from Vikram Metals, delivery in 2 weeks",
 "summary":"The Brain returns an ordered chain (fetch_pr → create_po → approve_po). Chia runs the full Finder → Resolver → Executioner loop once per journey. The Resolver fires the supplier service to validate Vikram Metals before the Executioner ever runs create_po.",
 "brainReturn":"Ordered chain fetch_pr → create_po → approve_po, with STATE guards (approve_po guard: PO.state == Fresh), the field map carrying the PR's item/qty/supplier into the PO, and the create_po termination. IDs + connections + order only — no supplier or quantity validation (that is Resolver work).",
 "groups":[
   {"key":"h","title":"Agent 1 relays → Brain SDK returns the plan","agent2":False},
   {"key":"j1","title":"Journey 1 · fetch_pr","agent2":True},
   {"key":"j2","title":"Journey 2 · create_po","agent2":True,"handoff":{"kind":"map","text":"into create_po: item · quantity · supplier (from the PR lines)"}},
   {"key":"j3","title":"Journey 3 · approve_po","agent2":True,"handoff":{"kind":"map","text":"into approve_po: po_no  (via the create_po termination)"}},
 ],
 "steps":[
   S("h","User","Types the natural-language request.","",False),
   *handoff(brain="Ranks candidate edges; returns the ordered chain fetch_pr → create_po → approve_po with their guards, the field map and the create_po termination. No validation."),
   S("j1","Finder","Locates fetch_pr.json and returns a handle — the file is never loaded into context.","journey-file DB (locate)",False),
   S("j1","Resolver","Reads the thin slot view and resolves which requisition to read (by item + supplier). No service fired here.","thin slot view",False),
   S("j1","Executioner","Runs fetch_pr as deterministic code, firing the Ramco PR-fetch service to read the requisition's item lines and quantities. The output is field-mapped into context for create_po.","fetch_pr algorithm + PR-fetch service",False),
   S("j2","Finder","Locates create_po.json (structured like po_create_direct); returns a handle, no load.","journey-file DB (locate)",False),
   S("j2","Resolver","Reads ONLY the thin slot view. Maps {item_code: 6mm SS rod, quantity: 1000, supplier_code: Vikram Metals, need_by: +2 weeks}. Exact codes match by keyword; 'Vikram Metals' is a friendly name, so the LLM resolves it to a code. FIRES the supplier service to validate the supplier exists in the OU. Picks the create_po algorithm. Emits the slot ledger.","thin slot view + supplier service + Gemini 3 Pro",True),
   S("j2","Executioner","Takes the slot ledger and runs create_po as deterministic code, firing the CreatePO service. The PO is minted in state Fresh.","create_po algorithm + CreatePO service",False),
   S("j3","Finder","Locates approve_po.json; returns a handle.","journey-file DB (locate)",False),
   S("j3","Resolver","Authorization (resolution c): fires the user-access service to learn the user's access level — may this user approve? The Brain never decides this.","user-access service",True),
   S("j3","Executioner","Runs approve_po as deterministic code, firing ApprovePO. Guard PO.state == Fresh holds, so the PO transitions Fresh → Open.","approve_po algorithm + ApprovePO service",False),
 ],
 "context_trace":[
   CT("Brain SDK returns the plan","conversation: “source 1000× 6mm SS rod from Vikram, deliver +2wk”","brain plan: fetch_pr → create_po → approve_po (+ field map + guards)"),
   CT("J1 · Resolver","slots(fetch_pr): requisition = the 6mm-SS-rod PR"),
   CT("J1 · Executioner fetches the PR","fetched: PR lines — item = 6mm SS rod, supplier = Vikram Metals"),
   CT("J2 · Resolver maps + validates supplier","slots(create_po): item_code, quantity = 1000, supplier_code = S-VIK ✓ validated, need_by = +2wk"),
   CT("J2 · Executioner fires CreatePO","po_no = PO-88012 (state Fresh)"),
   CT("J3 · Resolver authorizes","auth: can_approve = yes"),
   CT("J3 · Executioner fires ApprovePO","po state: Fresh → Open (approved)"),
 ],
 "contextNote":"Each journey's field-mapped output (PR lines → PO slots → po_no) is threaded into the next. The 197-slot JSON bodies and the algorithm rule-lists never enter context.",
 "takeaway":"One ordered chain; the per-journey loop is always Finder → Resolver → Executioner, and the Resolver fires the supplier validation before the Executioner runs create_po.",
})

# ---------------- J2 · PR-approval → PO (composite) ----------------
J.append({
 "id":"pr-po-composite","title":"PR approval then PO creation (composite)","kind":"composite",
 "userQuery":"Approve PR 4685 and create PO with standard supplier; payment terms 30 days; 5% discount if delivered within 2 weeks",
 "summary":"A composite. Agent 1 relays once; the Brain returns the ordered chain approve_pr → create_po → approve_po plus the PR→PO field map and the guard. The Resolver — not a standalone API step — FIRES the 'Select Standard Supplier' service the Brain did not supply, and authorization gates the final approve.",
 "brainReturn":"Ordered chain approve_pr → create_po → approve_po with the PR→PO field map, the guard (PR 4685 must reach Approved before the PR→PO link fires) and the create_po termination. The Brain does NOT supply the 'standard supplier' service or any validation — those are Chia's to surface in the Resolver.",
 "groups":[
   {"key":"h","title":"Agent 1 relays → Brain SDK returns the plan","agent2":False},
   {"key":"j1","title":"Journey 1 · approve_pr","agent2":True},
   {"key":"j2","title":"Journey 2 · create_po","agent2":True,"handoff":{"kind":"map","text":"into create_po: pr_no → prcov_pr_no · supplier_code · item lines  (PR_to_PO map)"}},
   {"key":"j3","title":"Journey 3 · approve_po","agent2":True,"handoff":{"kind":"map","text":"into approve_po: po_no  (via the create_po termination)"}},
 ],
 "steps":[
   S("h","User","Types the natural-language request.","",False),
   *handoff(brain="Both PR and PO are named. Returns the ordered chain approve_pr → create_po → approve_po with the PR→PO field map, the guard and the create_po termination. It does NOT supply the 'standard supplier' service or any validation."),
   S("j1","Finder","Locates approve_pr.json; handle only.","journey-file DB (locate)",False),
   S("j1","Resolver","Maps pr_no = 4685 (exact match, keyword). Single algorithm, so no algorithm choice. Emits the slot ledger.","thin slot view",False),
   S("j1","Executioner","Runs approve_pr as deterministic code, firing the ApprovePR service. PR 4685 → Approved, so the PR→PO link's guard now passes.","approve_pr algorithm + ApprovePR service",False),
   S("j2","Finder","Locates create_po.json; handle only.","journey-file DB (locate)",False),
   S("j2","Resolver","The heart of this composite. Pre-fills PO slots from the PR field map (supplier, lines). Maps payment_terms = 30 days and the '5% if delivered within 2 weeks' discount as a TERM/slot value — not control flow. SURFACES the mid-chain 'Select Standard Supplier' step the Brain did not supply and FIRES the standard-supplier service (ramco_pocrmn_ser_sup / supplier_help) to resolve and validate the standard supplier and cascade its defaults. Picks the create_po algorithm. Emits the slot ledger.","thin slot view + Standard-Supplier service + supplier service",True),
   S("j2","Executioner","Runs create_po as deterministic code with the resolved slots, firing CreatePO. PO minted in Fresh.","create_po algorithm + CreatePO service",False),
   S("j3","Finder","Locates approve_po.json; handle only.","journey-file DB (locate)",False),
   S("j3","Resolver","Authorization (resolution c): at the create_po termination, fires the user-access service — is this user allowed to approve? If yes, 'approve now' runs create-and-approve inline.","user-access service",True),
   S("j3","Executioner","Runs approve_po as deterministic code, firing ApprovePO. PO Fresh → Open.","approve_po algorithm + ApprovePO service",False),
 ],
 "context_trace":[
   CT("Brain SDK returns the plan","conversation: “approve PR 4685, create PO w/ standard supplier, 30-day terms, 5% if ≤2wk”","brain plan: approve_pr → create_po → approve_po (+ PR→PO map + guard)"),
   CT("J1 · Resolver","slots(approve_pr): pr_no = 4685"),
   CT("J1 · Executioner fires ApprovePR","pr 4685: → Approved","fetched: PR supplier + line items"),
   CT("field-map handoff → create_po","mapped: prcov_pr_no = 4685 · supplier · lines"),
   CT("J2 · Resolver (fires standard-supplier)","slots(create_po): lines (from PR), payment_terms = 30 days, discount = 5% if ≤2wk","standard supplier = S-STD ✓ (supplier service fired)"),
   CT("J2 · Executioner fires CreatePO","po_no = PO-90233 (state Fresh)"),
   CT("J3 · Resolver authorizes","auth: can_approve = yes → approve inline"),
   CT("J3 · Executioner fires ApprovePO","po state: Fresh → Open"),
 ],
 "contextNote":"The PR's number, supplier and lines are field-mapped into the PO so the user re-enters nothing. The standard-supplier resolution and the authorization both happen inside the Resolver — never in the Brain.",
 "takeaway":"In a composite, Agent 2 runs once per journey. The Resolver FIRES the standard-supplier service (it is resolution work), and it must run before the Executioner.",
})

# ---------------- J3 · Invoice → PO lookup (read chain) ----------------
J.append({
 "id":"invoice-po","title":"Invoice to PO lookup (inquiry)","kind":"read-chain","userQuery":"Pull PO details for invoice #4026",
 "summary":"A read-only chain fetch_invoice → fetch_po. Both Resolvers are deterministic (exact codes); the only LLM is the Brain's journey selection.",
 "brainReturn":"Read-only chain fetch_invoice → fetch_po (the linked PO). IDs + order only.",
 "groups":[
   {"key":"h","title":"Agent 1 relays → Brain SDK returns the plan","agent2":False},
   {"key":"j1","title":"Journey 1 · fetch_invoice","agent2":True},
   {"key":"j2","title":"Journey 2 · fetch_po","agent2":True,"handoff":{"kind":"map","text":"into fetch_po: the linked po_no extracted from the invoice"}},
 ],
 "steps":[
   S("h","User","Types the natural-language request.","",False),
   *handoff(brain="Returns the read-only chain fetch_invoice → fetch_po (the linked PO). IDs + order only."),
   S("j1","Finder","Locates fetch_invoice.json; handle only.","journey-file DB (locate)",False),
   S("j1","Resolver","Maps invoice_no = 4026 by keyword/regex — an exact code, so NO model call and no question asked.","thin slot view",False),
   S("j1","Executioner","Runs fetch_invoice as code, firing the invoice-fetch service; reads the invoice and extracts the linked po_no, which is field-mapped into context.","fetch_invoice algorithm + invoice-fetch service",False),
   S("j2","Finder","Locates fetch_po.json; handle only.","journey-file DB (locate)",False),
   S("j2","Resolver","Takes po_no from the field map (deterministic) — nothing to reason about.","thin slot view",False),
   S("j2","Executioner","Runs fetch_po as code, firing the PO-fetch service; returns supplier, items, qty and value for presentation.","fetch_po algorithm + PO-fetch service",False),
 ],
 "context_trace":[
   CT("Brain SDK returns the plan","conversation: “pull PO details for invoice #4026”","brain plan: fetch_invoice → fetch_po"),
   CT("J1 · Resolver","slots(fetch_invoice): invoice_no = 4026"),
   CT("J1 · Executioner","fetched: invoice 4026 — linked po_no = PO-45110"),
   CT("field-map handoff → fetch_po","mapped: po_no = PO-45110"),
   CT("J2 · Executioner","fetched: PO-45110 — supplier, items, qty, value"),
 ],
 "contextNote":"The linked po_no is the only thing handed from journey 1 to journey 2 — a clean field-map. No commit, almost no model.",
 "takeaway":"A pure read chain — exact codes resolve deterministically; the LLM is used only by the Brain to pick the journeys.",
})

# ---------------- J4 · Goods receipt (single journey, 4-step algorithm) ----------------
J.append({
 "id":"goods-receipt","title":"Goods receipt and inventory","kind":"single","userQuery":"Receive 700 units of item M-001 for PO #45235, quality OK, freeze and move to inventory",
 "summary":"One journey. The Resolver fires the PO-lookup service to validate quantity and resolves the fuzzy warehouse with the LLM; the Executioner then runs the 4-screen GR algorithm deterministically — and the context fills after each screen.",
 "brainReturn":"The single goods-receipt journey gr_create with its guard (PO.state == Open). IDs + order only.",
 "groups":[
   {"key":"h","title":"Agent 1 relays → Brain SDK returns the plan","agent2":False},
   {"key":"j1","title":"Journey · gr_create","agent2":True},
 ],
 "steps":[
   S("h","User","Types the natural-language request.","",False),
   *handoff(brain="Returns the single goods-receipt journey gr_create with its guard (PO.state == Open). IDs + order only."),
   S("j1","Finder","Locates gr_create.json; handle only.","journey-file DB (locate)",False),
   S("j1","Resolver","Maps po_no = 45235, item = M-001, quantity = 700, quality = OK (exact codes, keyword). FIRES the PO-lookup service to validate uncovered/orderable quantity ≥ 700. The warehouse/bin is a fuzzy reference, so the LLM resolves it. Emits the slot ledger.","thin slot view + PO-lookup service + Gemini 3 Pro",True),
   S("j1","Executioner","Runs the GR algorithm as deterministic code — fetch PO → create freeze receipt → freeze acceptance (quality OK) → freeze movement (to inventory) — firing the four Ramco services in order. No LLM.","gr_create algorithm (4 steps) + GR services",False),
 ],
 "context_trace":[
   CT("Brain SDK returns the plan","conversation: “receive 700× M-001 for PO 45235, quality OK, freeze + move”","brain plan: gr_create (guard: PO Open)"),
   CT("Resolver maps + validates","slots: po_no=45235, item=M-001, quantity=700, quality=OK","validated: uncovered qty ≥ 700 ✓","warehouse = WH-MAIN (LLM resolved)"),
   CT("Executioner · fetch PO","fetched: PO 45235 context (order lines)"),
   CT("Executioner · create + freeze receipt","receipt: GR-50121 frozen (FZ)"),
   CT("Executioner · freeze acceptance","acceptance: quality OK confirmed"),
   CT("Executioner · freeze movement","inventory: WH-MAIN +700 (M-001)"),
 ],
 "contextNote":"This shows the context filling INSIDE one Executioner run — each of the four screens writes its result back so the LLM can narrate progress to the user.",
 "takeaway":"The Resolver fires the validation and resolves the fuzzy slot first; the multi-step screen sequence is the Executioner's deterministic algorithm, and each step updates the context.",
})

# ---------------- J5 · PO audit (dynamic in-journey logic gate) ----------------
J.append({
 "id":"po-audit","title":"PO audit — find POs with no approved PR","kind":"dynamic-logic-gate","userQuery":"Find POs created between June 1 and 12 with status Approved that have no linked approved PR",
 "summary":"One inquiry journey, but the audit predicate is an in-journey decision the Brain does not supply. The Resolver resolves the filters and surfaces the predicate; the Executioner fetches + loops the coverage deterministically; the Resolver then judges the predicate (the dynamic slot).",
 "brainReturn":"The single PO-search/inquiry journey. The audit predicate 'no linked approved PR' is NOT in the Brain's output — it is an in-journey decision Chia must surface.",
 "groups":[
   {"key":"h","title":"Agent 1 relays → Brain SDK returns the plan","agent2":False},
   {"key":"j1","title":"Journey · po_search  (with an in-journey logic gate)","agent2":True},
 ],
 "steps":[
   S("h","User","Types the natural-language request.","",False),
   *handoff(brain="Returns the single PO-search/inquiry journey. The audit predicate is NOT in its output — it is an in-journey decision Chia must surface."),
   S("j1","Finder","Locates po_search.json; handle only.","journey-file DB (locate)",False),
   S("j1","Resolver","Maps date_from = Jun 1, date_to = Jun 12, status = Approved (keyword). SURFACES the in-journey logic gate the Brain did not supply: 'no linked approved PR' means the PR-PO coverage subscreen must be fired per PO and judged. Emits the filters + the predicate plan.","thin slot view (surface in-journey gate)",True),
   S("j1","Executioner","Runs deterministic code: fires the PO-search service with the filters, then loops over each PO firing the PR-PO coverage service. Pure data gathering, no LLM.","po_search service + PR-PO coverage service (looped)",False),
   S("j1","Resolver","The dynamic slot. For each PO, judges the surfaced predicate over its coverage — does an approved PR exist? — and flags the violations with a one-line rationale.","Gemini 3 Pro (predicate judge)",True),
 ],
 "context_trace":[
   CT("Brain SDK returns the plan","conversation: “POs Jun 1-12, Approved, no linked approved PR”","brain plan: po_search (predicate NOT supplied)"),
   CT("Resolver maps + surfaces the gate","slots: date 1–12 Jun, status = Approved","surfaced gate: predicate ‘no approved PR’ → fire PR-PO coverage per PO"),
   CT("Executioner · search","fetched: 38 approved POs in range"),
   CT("Executioner · loop coverage","fetched: PR-PO coverage for each of the 38 POs"),
   CT("Resolver · judge predicate","flagged: 6 POs with no approved PR (+ rationale)"),
 ],
 "contextNote":"The Resolver brackets the Executioner here: it resolves filters + surfaces the gate, the Executioner gathers data, then the Resolver judges. The decision logic is extracted in the Resolver, not handed by the Brain.",
 "takeaway":"The in-journey logic gate is surfaced and judged by the Resolver; the deterministic fetch/loop is the Executioner's.",
})

# ---------------- J6 · Top-5 suppliers (dynamic ranking) ----------------
J.append({
 "id":"top5","title":"List POs from the top 5 suppliers","kind":"dynamic-ranking","userQuery":"List the POs from our top 5 suppliers this quarter",
 "summary":"The Resolver fires the supplier-spend service and ranks the top 5 (the dynamic slot), producing the 5 supplier codes; the Executioner then fetches their POs deterministically.",
 "brainReturn":"The PO/supplier inquiry journey. 'Top 5' is NOT a fixed filter the Brain supplies — it is a ranking decision Chia makes in the Resolver.",
 "groups":[
   {"key":"h","title":"Agent 1 relays → Brain SDK returns the plan","agent2":False},
   {"key":"j1","title":"Journey · supplier/PO inquiry","agent2":True},
 ],
 "steps":[
   S("h","User","Types the natural-language request.","",False),
   *handoff(brain="Returns the PO/supplier inquiry journey. 'Top 5' is a ranking decision Chia makes — not a fixed filter the Brain supplies."),
   S("j1","Finder","Locates the supplier/PO inquiry journey; handle only.","journey-file DB (locate)",False),
   S("j1","Resolver","Maps the period (this quarter). FIRES the supplier-spend service to get spend by supplier, then RANKS and selects the top 5 (the dynamic slot) — a decision, not a fixed condition. Emits the 5 supplier codes as slots.","thin slot view + supplier-spend service + Gemini 3 Pro",True),
   S("j1","Executioner","Takes the 5 supplier codes from the Resolver and fires the PO-search service for those suppliers. Deterministic; no LLM.","po_search service",False),
 ],
 "context_trace":[
   CT("Brain SDK returns the plan","conversation: “POs from our top 5 suppliers this quarter”","brain plan: supplier/PO inquiry (ranking NOT a fixed filter)"),
   CT("Resolver fires spend + ranks","slots: period = this quarter","fetched: spend by supplier","ranked: top 5 = [S-001, S-014, S-007, S-022, S-003]"),
   CT("Executioner fetches","fetched: POs for those 5 suppliers"),
 ],
 "contextNote":"The Resolver fired the spend service and made the ranking decision (got the slots); the Executioner only fetched.",
 "takeaway":"A clean Resolver-fires-service-then-ranks example: the Resolver produces the top-5 slots; the Executioner just fetches.",
})

# ---------------- J7 · Approve (two algorithms in one file) ----------------
J.append({
 "id":"approve-two-algo","title":"Approve — bulk vs full detail (two algorithms)","kind":"two-algorithm","userQuery":"Approve PO 7790",
 "summary":"The Brain hands back ONE approve_po file containing TWO algorithms. The Resolver — after the file is in hand — asks the user which they mean and checks authorization; the Executioner runs the chosen algorithm.",
 "brainReturn":"ONE approve_po file that already contains TWO algorithms (Bulk Approve, Approve-after-full-detail) plus the guard PO.state == Fresh. The handoff carries both algorithms; the Brain does not pick.",
 "groups":[
   {"key":"h","title":"Agent 1 relays → Brain SDK returns the plan","agent2":False},
   {"key":"j1","title":"Journey · approve_po  (file carries two algorithms)","agent2":True},
 ],
 "steps":[
   S("h","User","Types the natural-language request.","",False),
   *handoff(brain="Returns ONE approve_po file that already contains TWO algorithms (Bulk Approve, Approve-after-full-detail) and the guard. The handoff carries both; the Brain does not pick."),
   S("j1","Finder","Locates approve_po.json (two algorithms inside); handle only.","journey-file DB (locate)",False),
   S("j1","Resolver","Maps po_no = 7790. Resolution (b): the file has two algorithms, so it ASKS the user — bulk approve, or approve after full detail? User intent selects. Resolution (c): fires the user-access service to confirm the user may approve. Emits the chosen algorithm + ledger.","thin slot view + user (asks) + user-access service",True),
   S("j1","Executioner","Runs the CHOSEN algorithm as deterministic code, firing ApprovePO. PO Fresh → Open.","chosen approve algorithm + ApprovePO service",False),
 ],
 "context_trace":[
   CT("Brain SDK returns the plan","conversation: “approve PO 7790”","brain plan: approve_po (file carries TWO algorithms)"),
   CT("Resolver asks + authorizes","slots: po_no = 7790","asked user → chose: Bulk Approve","auth: can_approve = yes"),
   CT("Executioner runs chosen algo","po 7790: Fresh → Open (bulk)"),
 ],
 "contextNote":"Both algorithms arrive inside one file (the handoff). Only after that does the Resolver disambiguate with the user — and the chosen algorithm name is written to context.",
 "takeaway":"Two algorithms in one file; the Resolver — not the Brain — asks the user which, then the Executioner runs it.",
})

# ---------------- J8 · Create and approve (termination + authorization) ----------------
J.append({
 "id":"create-and-approve","title":"Create and approve (termination + authorization)","kind":"termination-auth","userQuery":"Create and approve a PO for this month's MRO items",
 "summary":"Chia starts with one algorithm, create_po. The Resolver resolves the fuzzy item set and the authorization. At the termination, 'approve now' + authorized fires create-and-approve inline — a decision handoff, where the approve_po journey is loaded only if the user defers.",
 "brainReturn":"The single create_po journey WITH its termination criterion (approve now or separately). The approve_po journey is NOT returned yet.",
 "groups":[
   {"key":"h","title":"Agent 1 relays → Brain SDK returns the plan","agent2":False},
   {"key":"j1","title":"Journey 1 · create_po  (+ termination criterion)","agent2":True},
   {"key":"j2","title":"Journey 2 · approve_po  (conditional)","agent2":True,"handoff":{"kind":"decision","text":"if authorized + ‘approve now’ → fire approve INLINE; only on deferral is approve_po loaded as its own loop"}},
 ],
 "steps":[
   S("h","User","Types the natural-language request.","",False),
   *handoff(brain="Returns the single create_po journey WITH its termination criterion (approve now or separately). The approve_po journey is NOT returned yet."),
   S("j1","Finder","Locates create_po.json; handle only.","journey-file DB (locate)",False),
   S("j1","Resolver","Maps 'this month's MRO items' (fuzzy → the LLM resolves the item set). Resolution (c) authorization: fires the user-access service — may this user approve? Emits the ledger + the authorization verdict.","thin slot view + Gemini 3 Pro + user-access service",True),
   S("j1","Executioner","Runs create_po as deterministic code, firing CreatePO. PO minted Fresh; the termination criterion is reached.","create_po algorithm + CreatePO service",False),
   S("j2","Executioner","If authorized and the user chose 'approve now', fires create-and-approve INLINE — the separate approve_po journey is never loaded. If the user defers, only THEN is approve_po loaded and run as its own Finder → Resolver → Executioner loop.","create-and-approve (inline) / else load approve_po",False),
 ],
 "context_trace":[
   CT("Brain SDK returns the plan","conversation: “create and approve a PO for this month’s MRO items”","brain plan: create_po (+ termination; approve NOT loaded yet)"),
   CT("Resolver resolves items + auth","slots: MRO item set (LLM resolved)","auth: can_approve = yes"),
   CT("Executioner fires CreatePO","po_no = PO-77001 (Fresh); termination reached"),
   CT("Handoff decision","decision: authorized + ‘approve now’ → approve INLINE (approve_po never loaded)"),
   CT("Executioner approves inline","po state: Fresh → Open"),
 ],
 "contextNote":"The second journey is loaded only on deferral. Nothing extra enters context when 'approve now' is chosen — the handoff itself is a decision, recorded in context.",
 "takeaway":"One algorithm + a termination criterion; authorization (resolved in the Resolver) decides whether approve fires inline or as a second journey.",
})

# ---------------- J9 · Suppliers on hold (DECISION HANDOFF · TC-18) ----------------
J.append({
 "id":"suppliers-hold","title":"Suppliers on hold with active POs (decision handoff)","kind":"dynamic-decision-handoff","userQuery":"Show me all suppliers who have active POs this quarter but are currently on Hold Buy or Hold Payment status",
 "summary":"L2-TC-18. Two journeys joined by a HANDOFF AGENT, not a field-map: Journey 1 fetches the active POs, then the handoff agent dedupes them to the DISTINCT suppliers and reframes the next query — a decision the Brain's field map cannot do. Journey 2 fetches each supplier's status; the Resolver filters to Hold Buy / Hold Payment.",
 "brainReturn":"Chain po_search (active POs this quarter) → supplier_status, with a field map (PO.supplier → supplier list). The 'distinct suppliers + on-hold filter' is a runtime decision the Brain does NOT bake in.",
 "groups":[
   {"key":"h","title":"Agent 1 relays → Brain SDK returns the plan","agent2":False},
   {"key":"j1","title":"Journey 1 · po_search (active POs)","agent2":True},
   {"key":"j2","title":"Journey 2 · supplier_status","agent2":True,"handoff":{"kind":"decision","text":"dedupe the active POs to the DISTINCT suppliers, then reframe the next query as ‘get hold status for these suppliers’ — not a 1:1 field copy"}},
 ],
 "steps":[
   S("h","User","Types the natural-language request.","",False),
   *handoff(brain="Returns the chain po_search (active POs this quarter) → supplier_status with the field map (PO.supplier → supplier list). The dedupe + on-hold filter is a runtime decision the Brain does NOT bake in."),
   S("j1","Finder","Locates po_search.json; handle only.","journey-file DB (locate)",False),
   S("j1","Resolver","Maps period = this quarter, status = active (Open). Keyword.","thin slot view",False),
   S("j1","Executioner","Fires the po_search service; returns the active POs — each carrying a supplier code (with many duplicates).","po_search service",False),
   S("j2","Finder","Locates supplier_status.json; handle only.","journey-file DB (locate)",False),
   S("j2","Resolver","Receives the DISTINCT suppliers from the handoff agent. Surfaces the dynamic filter: keep only suppliers whose status ∈ {Hold Buy, Hold Payment}. Emits the supplier set + the predicate.","thin slot view (surface filter)",True),
   S("j2","Executioner","Fires the supplier-status service for each distinct supplier; returns each one's current status (Active / Hold Buy / Hold Payment …). Deterministic loop.","supplier-status service (looped)",False),
   S("j2","Resolver","Judges the filter: keeps the suppliers on Hold Buy or Hold Payment and presents them.","Gemini 3 Pro (filter judge)",True),
 ],
 "context_trace":[
   CT("Brain SDK returns the plan","conversation: “suppliers w/ active POs this quarter on Hold Buy/Hold Payment”","brain plan: po_search(active) → supplier_status (+ field map)"),
   CT("J1 · Resolver","slots(po_search): period = this quarter, status = active"),
   CT("J1 · Executioner","fetched: 240 active POs (each w/ a supplier code — many duplicates)"),
   CT("Handoff AGENT decides","decision: distinct suppliers = 57 (deduped from 240 POs)","reframed query: ‘hold status for these 57 suppliers’"),
   CT("J2 · Resolver surfaces filter","surfaced filter: keep status ∈ {Hold Buy, Hold Payment}"),
   CT("J2 · Executioner loops","fetched: current status for the 57 suppliers"),
   CT("J2 · Resolver judges","result: 9 suppliers on Hold Buy / Hold Payment (+ which POs)"),
 ],
 "contextNote":"The handoff is NOT a field-map here. A Handoff agent reasons over Journey 1's output (240 POs) to produce Journey 2's input (57 distinct suppliers) and reframes the question — the kind of boundary decision the Brain never bakes in.",
 "takeaway":"A handoff can be a DECISION, not a copy: the handoff agent dedupes + reframes between journeys. Watch the context go 240 POs → 57 suppliers → 9 on hold.",
})

data = json.loads(CJ.read_text())
data["journeys"] = J
CJ.write_text(json.dumps(data, indent=1))
print(f"rewrote {len(J)} journeys: {[j['id'] for j in J]}")
# invariant + structure checks
for j in J:
    seen_exec, bad = {}, []
    for st in j["steps"]:
        g = st["group"]
        if st["actor"] == "Executioner": seen_exec[g] = True
        if st["actor"] == "Resolver" and seen_exec.get(g) and j["id"] not in ("po-audit", "suppliers-hold"):
            bad.append(g)
    decisions = sum(1 for grp in j["groups"] if (grp.get("handoff") or {}).get("kind") == "decision")
    print(f"  {j['id']:20} steps={len(j['steps'])} trace={len(j.get('context_trace',[]))} decision_handoffs={decisions} order_warn={bad}")
