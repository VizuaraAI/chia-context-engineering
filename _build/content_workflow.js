export const meta = {
  name: 'chia-context-engineering-content',
  description: 'Author structured prose for the Context Engineering of the Chia Chatbot tutorial: concept sections + dynamic-journey walkthroughs, with an adversarial consistency critic against the ground-truth spec.',
  phases: [
    { title: 'Sections', detail: 'parallel authoring of the 12 concept sections' },
    { title: 'Journeys', detail: 'parallel authoring of the 8 dynamic-journey walkthroughs' },
    { title: 'Critic', detail: 'adversarial consistency check vs the ground truth' },
  ],
}

const SPEC = `
GROUND TRUTH — CHIA CONTEXT-ENGINEERING ARCHITECTURE. This is the ONLY source of truth.
Do not browse the web. Do not invent mechanisms beyond what is stated here. Use concrete
Ramco Procure-to-Pay examples. Audience: the CHIA engineering team (our collaborators).
Voice: precise, confident, teaching, no marketing fluff, short paragraphs.

WHAT CHIA IS. CHIA is Ramco's conversational agent over its ERP. A user types a natural-language
request (e.g. "Raise a PO on supplier S001 for 100 units of ITEM-100"). CHIA completes the
matching ERP business task by talking to the user and firing Ramco services — while keeping the
LLM context small and execution deterministic. Context engineering = deciding exactly what goes
into the LLM context window and what stays out, so the model only ever reasons over the minimum
it needs.

THE BRAIN (ground truth, a state machine).
- Documents are NODES and STATES: PO, PR, GR, Invoice, Quotation, Sale Order. Each document is
  always in one of a fixed set of states. PO lifecycle: Draft -> Fresh -> Open -> Amended ->
  Short/Closed. (Draft = saved but incomplete; Fresh = complete, ready to approve; Open = approved,
  can receive goods; Amended = reopened; Closed = received/invoiced.)
- Journeys are EDGES that mutate state. Intra-node edge = a transition within one document
  (approve_po: Fresh -> Open). Inter-node edge = consume one document to produce another
  (create_po_from_pr reads a PR, produces a PO).
- Every edge carries a GUARD = a state precondition checked BEFORE the journey can run.
  Examples: approve_po guard = PO.state == Fresh; create_po_from_pr guard = PR.state == Approved
  AND uncovered_qty > 0.
- The Brain holds the graph (a journey knowledge graph), selects the right journey for an intent,
  and hands a journey FILE to CHIA. Worked selection for "create a PO from PR": pick the two named
  nodes (PO, PR); enumerate each node's intra-node journeys plus the inter-node link; weight the
  link highest because both documents were named (their relationship is the intent); the LLM ranks
  the candidates and selects create_po_from_pr; attach its guard.
- The Brain is GROUND TRUTH. It owns nodes/edges/guards/journey-algorithms. It DOES NOT make
  user-level decisions (e.g. whether THIS user is allowed to approve). Those are resolved inside CHIA.
- Composite / sequenced requests: the Brain returns the journeys + the connecting edges + the
  field mapping + the ORDER, sequenced by state transitions. "Approve PR#300, then create PO"
  returns the approve-PR edge then the PR->PO link edge up front; PR must reach Approved before the
  link's guard passes.

THE THREE DISAMBIGUATIONS (how the Brain/CHIA handle an operation that appears in many places):
1. Differing user intent -> TWO ALGORITHMS in ONE file. Approve is the canonical case. The Brain
   returns one approve file that ALREADY contains both algorithms (Bulk-Approve = clear by number,
   no detail review; Approve-after-full-detail = open and review lines/tax/budget). The handoff
   happens first (Brain -> CHIA, both algorithms already inside the file). Only AFTER the file is in
   hand does CHIA ask the user which they mean; user intent selects the algorithm.
2. User convenience -> ONE algorithm + a TERMINATION CRITERION. "Create and Approve" is the
   clearest case. CHIA starts with one algorithm, create_po. At the END of that journey a
   termination criterion asks: approve now, or approve separately? "Approve now" fires
   create-and-approve INLINE; the approve journey is NOT loaded. Only if the user chooses to approve
   separately is the second (approve) journey loaded — otherwise it is never loaded.
3. Multiple sources -> different NODES and EDGES. A PO can be created from a Quotation, a Sale
   Order, or a PR; each source is itself a node, and creation is just an edge into PO with its own
   guard. When the intent is vague ("create a PO"), the Brain asks which source and follows that edge.

CHIA'S TWO-AGENT / THREE-TOOL ARCHITECTURE.
AGENT 1 (intent agent). Receives the user query. Calls the BRAIN SDK as a TOOL when it needs a
journey. The Brain SDK is the knowledge graph; it returns either a SINGLE journey, or — for a
composite request — the set of journeys + their connections + the field mapping + the execution
order. The Brain SDK writes BOTH the single journey and the chaining of multiple journeys and their
order. [LLM IS USED HERE: the Brain's graph-ranking selection.]
AGENT 2 has THREE tools, run in order:
  TOOL 1 — FINDER (a.k.a. lookup tool). Given the journey the Brain named, LOCATE the correct
  journey JSON file in the database. All journey JSON files live in the database. The Finder only
  LOCATES the file (returns a handle / path / id). It DOES NOT load the JSON into the context window.
  [No LLM reasoning needed.]
  TOOL 2 — RESOLVER (the heart). A Python tool that MAY embed an LLM (use Gemini 3 Pro for now) and
  MAY converse with the user. It performs THREE resolutions:
   (a) SLOT -> VALUE MAPPING. A Python function reads from the located JSON ONLY the slots, their
       descriptions, and (if a slot is a lookup) which service to fire — NOT the whole JSON. This is
       the key context-engineering move: a 197-slot / 146-tool / 493-rule file is never loaded; a
       thin slot view is. The function maps slot_id -> value from what the user already said.
       Example: "Raise a PO on supplier S001 for 100 units of ITEM-100" produces
       {supplier_code: S001}, {quantity: 100}, {item_code: ITEM-100}. Validation: e.g. the supplier
       must exist in the organization unit's supplier master (fire the supplier service). Slot
       matching can be keyword-based or LLM-based (recommend: keyword/regex first for exact codes,
       LLM only for fuzzy/natural references like "our usual vendor"). This resolution ALSO surfaces
       IN-JOURNEY LOGIC GATES that the Brain does NOT supply. Example: "Find POs for which no PR
       exists" requires firing a sub-screen / service — the "PR-PO coverage" sub-screen — to go to a
       screen, perform an action, and then check whether a PR exists for each PO. That decision is
       made INSIDE the journey and must be extracted here. Any USER-LEVEL decision inside a journey
       (which the Brain will not make) is surfaced here. In a composite journey, a middle screen may
       require a service call for one specific journey (e.g. "Select Standard Supplier" between
       Approve-PR and Create-PO) — that too is surfaced here.
   (b) ALGORITHM SELECTION. If the one file contains multiple algorithms (bulk approve vs
       approve-after-full-detail), pick which to run based on user intent; this may require asking
       the user a question. Surface the chosen algorithm. [Brain doc disambiguation type 1.]
   (c) USER-AUTHORIZATION RESOLUTION. For create-and-approve-style termination, whether the user may
       approve depends on their authority / access level. Call a user-access service (the access the
       user is granted at login) to learn the access level; surface it, because CHIA does not
       inherently know it. This decides the diverging path (approve inline vs not). [Brain doc
       disambiguation type 2.]
   RESOLVER OUTPUT = slot ledger (slot_id -> value, with validations + any surfaced in-journey/
   user-level decisions) + the chosen algorithm + the authorization verdict. May converse with the user.
  TOOL 3 — EXECUTIONER (deterministic; NO LLM). Locates the algorithm for the journey and runs it
  step by step. The algorithm is a sequence of instructions / rules; it is NEVER loaded into the LLM
  context. "The algorithm itself is the tool": it executes as code (a tool call) OUTSIDE the context
  window — the LLM never reads the rule list. As it runs, the updated slots are stored in context.
  Finally the Ramco APIs are called and the journey completes. The journey's output is added to
  context per the FIELD MAP and passed to the next journey, where the same two-agent framework runs
  again. Determinism here keeps the context window small and execution predictable.

WHERE LLMs ARE USED: ONLY (1) Agent 1's Brain-SDK journey selection and (2) the Resolver (slot
reasoning/validation, algorithm choice, conversing with the user). The Finder only locates; the
Executioner is fully deterministic. This is the core context-engineering win.

THE CHIA CONTEXT WINDOW holds: the system frame; the running conversation / user turns; memory;
the Brain's return (journey ids + connections + field map + order — NOT the full JSON); the
Resolver's outputs (slot ledger + chosen algorithm + authorization); the Executioner's running slot
updates; each journey's field-mapped output. Deliberately KEPT OUT of context: the full journey JSON
(197 slots / 146 tools / 493 rules) and the algorithm body.

MEMORY (recommend a design): short-term working memory = the slot ledger + conversation turns within
a journey/session; long-term memory = a per-user profile (cached access level from the user-access
service), supplier/item disambiguation preferences ("our usual vendor" -> S001), and a cache of
resolved composite "skills"/journeys keyed by intent so repeated multi-journey asks resolve straight
to the cached chain. Distinguish semantic (durable facts/preferences) from episodic (this session's
turns). Recommendation: a tiered memory — a scratchpad slot-ledger (ephemeral), a small per-user
profile store (durable), and a journey/skill cache keyed by intent (shared, versioned by the Brain).

THE FIVE EXAMPLE USE CASES (assume a journey JSON exists for each action — fetch_po, approve_po,
fetch_gr, fetch_invoice, etc., structured like po_create_direct):
1. Stainless Steel Sourcing — "Source 1000 units of 6mm SS rod from Vikram Metals, delivery in 2
   weeks": fetch PR -> validate supplier (Vikram Metals) -> create PO -> approve PO. Mostly static.
2. PR Approval & PO Creation (composite) — "Approve PR 4685 and create PO with standard supplier;
   payment terms 30 days; 5% discount if delivered within 2 weeks": approve_pr -> (select standard
   supplier — a service call mid-journey) -> create_po (with terms) -> approve_po. Conditional discount.
3. Invoice -> PO Lookup (read-only inquiry) — "Pull PO details for invoice #4026": fetch invoice ->
   extract linked PO reference -> fetch PO details.
4. Goods Receipt & Inventory (GR module) — "Receive 700 units of item M-001 for PO #45235, quality
   OK, freeze and move to inventory": fetch PO -> create freeze receipt -> freeze acceptance
   (quality OK) -> freeze movement (to inventory).
5. PO Audit Query (in-journey logic gate / dynamic) — "Find POs created between June 1-12 with
   status Approved that have NO linked approved PR": fetch POs by date+status -> for each PO fetch
   PR-PO coverage -> check (PR exists? AND PR status == Approved?) -> flag the POs that fail. The
   audit predicate is surfaced and evaluated INSIDE CHIA (a "slot with a brain" / dynamic decision),
   NOT supplied by the Brain.
Plus three more dynamic patterns:
6. "List POs from the top 5 suppliers" — the journey returns the supplier data; the "top 5" RANKING
   is a DECISION CHIA makes (a dynamic slot with an LLM), not a fixed condition.
7. Approve = Bulk vs Full-detail — ONE approve file, TWO algorithms; user intent selects.
8. Create and Approve — ONE algorithm (create_po) + a termination criterion + user-authorization.
`;

const BLOCK_SCHEMA = {
  type: 'object',
  required: ['type'],
  properties: {
    type: { type: 'string', enum: ['para', 'list', 'callout', 'code', 'note', 'table'] },
    text: { type: 'string', description: 'for para/callout/note/code: the text' },
    title: { type: 'string', description: 'for callout: a short title' },
    tone: { type: 'string', enum: ['llm', 'deterministic', 'user', 'service', 'neutral', 'key'], description: 'for callout: pedagogical tone/color' },
    items: { type: 'array', items: { type: 'string' }, description: 'for list: bullet strings' },
    lang: { type: 'string', description: 'for code: language hint' },
    headers: { type: 'array', items: { type: 'string' }, description: 'for table headers' },
    rows: { type: 'array', items: { type: 'array', items: { type: 'string' } }, description: 'for table rows' },
  },
};
const SECTION_SCHEMA = {
  type: 'object',
  required: ['id', 'heading', 'lede', 'blocks'],
  properties: {
    id: { type: 'string' },
    heading: { type: 'string' },
    lede: { type: 'string', description: '1-2 sentence intro paragraph' },
    blocks: { type: 'array', items: BLOCK_SCHEMA, minItems: 3 },
  },
};
const JOURNEY_SCHEMA = {
  type: 'object',
  required: ['id', 'title', 'userQuery', 'summary', 'brainReturn', 'steps', 'takeaway'],
  properties: {
    id: { type: 'string' },
    title: { type: 'string' },
    userQuery: { type: 'string' },
    kind: { type: 'string' },
    summary: { type: 'string' },
    brainReturn: { type: 'string' },
    steps: {
      type: 'array', minItems: 4,
      items: {
        type: 'object',
        required: ['actor', 'text'],
        properties: {
          actor: { type: 'string', enum: ['User', 'Agent 1', 'Brain SDK', 'Finder', 'Resolver', 'Executioner', 'Ramco API'] },
          uses: { type: 'string' },
          llm: { type: 'boolean' },
          text: { type: 'string' },
        },
      },
    },
    contextNote: { type: 'string' },
    takeaway: { type: 'string' },
  },
};
const CRITIC_SCHEMA = {
  type: 'object', required: ['overall_ok', 'issues'],
  properties: {
    overall_ok: { type: 'boolean' },
    issues: { type: 'array', items: { type: 'object', required: ['where', 'problem', 'fix'], properties: { where: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string' } } } },
  },
};

const sections = [
  { id: 'why', heading: 'Why context engineering for Chia', brief: `The problem. A naive general-purpose LLM orchestrator puts an LLM in EVERY node because it assumes zero domain knowledge — that bloats the context window, burns tokens, adds latency, and is unpredictable. The goal of this document: keep the LLM only where it must reason, make orchestration deterministic, and keep the journey JSON (197 slots / 146 tools / 493 rules) and the algorithm bodies OUT of the context window. State the thesis of the whole page. End with a one-line definition of context engineering for Chia.` },
  { id: 'brain', heading: 'The Brain is a state machine', brief: `Documents are nodes AND states (PO Draft->Fresh->Open->Amended->Closed). Journeys are edges (intra-node like approve_po Fresh->Open; inter-node like create_po_from_pr PR->PO). Every edge carries a GUARD = a state precondition checked before it runs. The Brain holds the graph, selects the journey, hands the file. The Brain is GROUND TRUTH and makes NO user-level decisions. Include a small table of PO states and a couple of guard examples.` },
  { id: 'overview', heading: 'The two agents and three tools', brief: `The architecture at a glance and the end-to-end loop. Agent 1 = intent + Brain SDK. Agent 2 = Finder -> Resolver -> Executioner. Walk the loop once for "Raise a PO on supplier S001 for 100 units of ITEM-100". Make explicit which steps use an LLM (Agent 1 Brain call, Resolver) and which are deterministic (Finder locate, Executioner). Include a callout listing the only two LLM touchpoints.` },
  { id: 'agent1', heading: 'Agent 1 and the Brain SDK', brief: `Agent 1 calls the Brain SDK as a tool. The Brain returns a single journey OR (composite) journeys + connections + field map + order. Show the graph-walk for "create a PO from PR" (pick named nodes PO+PR, enumerate intra-node journeys + the inter-node link, weight the link highest, the LLM selects create_po_from_pr, attach the guard). Explain sequenced requests are ordered by state transitions. Make clear the Brain writes both the single journey and the multi-journey chaining + order.` },
  { id: 'finder', heading: 'Tool 1 — the Finder', brief: `Given the journey name from the Brain, locate the correct journey JSON file in the database. It only LOCATES (returns a handle/path/id) — it does NOT load the JSON into context. Explain WHY: the file is huge (197 slots / 146 tools / 493 rules); loading it would defeat the whole context-engineering goal. The Finder is deterministic.` },
  { id: 'resolver', heading: 'Tool 2 — the Resolver (the heart)', brief: `Overview of the Resolver: a Python tool that may embed an LLM (Gemini 3 Pro) and may converse with the user. It performs THREE resolutions and outputs a slot ledger + chosen algorithm + authorization verdict. Explain why it is the heart of Chia and the only deep-reasoning surface besides Agent 1. Preview the three resolutions; the next two sections detail them.` },
  { id: 'resolver-slots', heading: 'Resolution 1 — slots to values', brief: `A Python function reads from the located JSON ONLY the slots, descriptions, and lookup-service bindings — never the whole JSON (the central context-engineering trick: thin slot view vs 197-slot file). Map slot_id->value from the query ("S001"->supplier_code, "100"->quantity, "ITEM-100"->item_code). Validate (supplier exists in the OU master via the supplier service). Recommend keyword/regex for exact codes, LLM only for fuzzy references ("our usual vendor"). CRUCIAL: this resolution also surfaces IN-JOURNEY LOGIC GATES the Brain does not supply (e.g. the "PR-PO coverage" sub-screen for "POs with no PR" — fire a service, go to a screen, check PR existence per PO) and any USER-LEVEL decision inside a journey. In composites, a middle-screen service (Select Standard Supplier) is surfaced here too. Include a small slot-ledger code/table example.` },
  { id: 'resolver-algo-auth', heading: 'Resolutions 2 and 3 — algorithm and authorization', brief: `Resolution 2 ALGORITHM SELECTION: one file can contain two algorithms (Bulk Approve vs Approve-after-full-detail); user intent picks which; may ask the user. (Brain doc disambiguation type 1.) Resolution 3 USER-AUTHORIZATION: for create-and-approve termination, whether the user may approve depends on access level; call the user-access service (login-granted access) to learn it and surface it because Chia does not inherently know it; this decides the diverging path. (Brain doc disambiguation type 2.) Emphasize the Brain does NOT make user-level decisions — Chia resolves them here.` },
  { id: 'executioner', heading: 'Tool 3 — the deterministic Executioner', brief: `The Executioner locates the algorithm and runs it step by step with NO LLM. The algorithm is a sequence of rules and is NEVER loaded into the LLM context — "the algorithm itself is the tool": it runs as code/a tool call outside the context window; the LLM never reads the rule list. As it runs, updated slots are stored in context; finally the Ramco APIs fire and the journey completes; the output is added to context per the field map and passed to the next journey. Directly answer the clarity question "is the algorithm the tool?" — yes, the algorithm is invoked as a deterministic tool, not loaded as text. Explain how this keeps the context window small.` },
  { id: 'composite', heading: 'Composite journeys', brief: `The Brain returns journey1 + field map, journey2 + field map, journey3, and the order. Each journey runs the full Agent 1 + Agent 2 framework again. Worked example: Approve PR 4685 -> Select Standard Supplier (a mid-journey service) -> Create PO (terms) -> Approve PO. Sequencing and guards: PR must reach Approved before the PR->PO link guard passes. The field map carries outputs from one journey into the next journey slots (pr_no -> prcov_pr_no, supplier, item lines -> PO lines) so the user re-enters nothing.` },
  { id: 'context-window', heading: 'The Chia context window', brief: `Itemize EXACTLY what is in the context window at each moment: system frame; conversation/user turns; memory; the Brain return (journey ids + connections + field map + order — NOT the JSON); the Resolver outputs (slot ledger + algorithm + authorization); the Executioner running slot updates; field-mapped journey outputs. Then list what is deliberately KEPT OUT (the full journey JSON; the algorithm body). This is the custom context-engineering picture — describe what the accompanying figure shows. Contrast with the naive all-in-context approach.` },
  { id: 'memory', heading: 'A memory design for Chia', brief: `Recommend a tiered memory. Short-term working memory = slot ledger + conversation turns (this journey/session). Long-term = per-user profile (cached access level from the user-access service), supplier/item disambiguation preferences ("our usual vendor"->S001), and a cache of resolved composite skills/journeys keyed by intent (repeated multi-journey asks resolve straight to the cached chain). Distinguish semantic vs episodic. Give a concrete recommendation and say what to persist vs discard, and how the Brain version invalidates the skill cache.` },
];

const journeys = [
  { id: 'stainless', title: 'Stainless steel sourcing', userQuery: `Source 1000 units of 6mm stainless steel rod from Vikram Metals, delivery in 2 weeks`, kind: 'single', brief: `Mostly static. Brain returns a single create-PO-oriented journey (or a short PR->PO chain). Walk: Agent1 calls Brain SDK; Finder locates po_create_direct.json; Resolver maps slots (item=6mm SS rod, qty=1000, supplier=Vikram Metals, need_date=+2 weeks) and validates the supplier exists in the OU; Executioner runs create_po deterministically and fires CreatePO; then approve_po. Show which steps are LLM vs deterministic.` },
  { id: 'pr-po-composite', title: 'PR approval then PO creation (composite)', userQuery: `Approve PR 4685 and create PO with standard supplier; payment terms 30 days; 5% discount if delivered within 2 weeks`, kind: 'composite', brief: `Composite. Brain returns [approve_pr, create_po, approve_po] + connections + field map + order. Each runs the full two-agent loop. The MIDDLE "Select Standard Supplier" is a mid-journey service surfaced by the Resolver. Show the field-map handoff (pr_no, supplier, item lines from PR into the PO slots), the guard (PR must be Approved before the PR->PO link), and the conditional 5% discount as a slot/term. Show the create-and-approve at the end depends on authorization.` },
  { id: 'invoice-po', title: 'Invoice to PO lookup (inquiry)', userQuery: `Pull PO details for invoice #4026`, kind: 'inquiry', brief: `Read-only inquiry. Brain returns a fetch_invoice -> fetch_po inquiry chain. Finder locates fetch_invoice.json; Resolver maps invoice_no=4026; Executioner fetches the invoice, extracts the linked PO reference, fetches the PO details; present. No commit, minimal LLM. Show how the linked-PO reference flows via the field map into the second fetch.` },
  { id: 'goods-receipt', title: 'Goods receipt and inventory', userQuery: `Receive 700 units of item M-001 for PO #45235, quality OK, freeze and move to inventory`, kind: 'single-multistep', brief: `GR module. Brain returns the goods-receipt journey (fetch PO context then GR create). Resolver maps po_no=45235, item=M-001, qty=700, quality=OK, warehouse. Executioner runs the deterministic GR algorithm: fetch PO -> create freeze receipt -> freeze acceptance (quality OK) -> freeze movement (to inventory) -> fire the four APIs. Emphasize this 4-step screen sequence is the algorithm, run deterministically with no LLM.` },
  { id: 'po-audit', title: 'PO audit — find POs with no approved PR', userQuery: `Find POs created between June 1 and 12 with status Approved that have no linked approved PR`, kind: 'dynamic-logic-gate', brief: `THE in-journey logic-gate / dynamic example. Brain returns a PO search/inquiry journey. Resolver surfaces the IN-JOURNEY LOGIC GATE the Brain does not supply: the audit predicate "no linked approved PR" requires firing the PR-PO coverage sub-screen/service for each PO and evaluating (PR exists? AND PR status == Approved?). Steps: fetch POs by date+status; loop fan-out fetch PR-PO coverage per PO; evaluate the predicate (a slot with a brain — LLM/decision inside Chia, not the Brain); flag failing POs; present. Show clearly that the decision logic is extracted in the Resolver and that the predicate evaluation is the dynamic LLM slot, while the data fetching/looping is deterministic.` },
  { id: 'top5', title: 'List POs from the top 5 suppliers', userQuery: `List the POs from our top 5 suppliers this quarter`, kind: 'dynamic-ranking', brief: `Dynamic ranking. Brain returns a PO/supplier inquiry journey that yields the supplier+spend data. The "top 5" RANKING is a DECISION Chia makes — a dynamic slot resolved by the Resolver (LLM/compute), not a fixed condition and not supplied by the Brain. Steps: fetch supplier spend; Resolver ranks and picks top 5 (dynamic slot); fetch POs for those 5 deterministically; present. Contrast the dynamic ranking slot vs the deterministic fetch.` },
  { id: 'approve-two-algo', title: 'Approve — bulk vs full detail (two algorithms)', userQuery: `Approve PO 7790`, kind: 'two-algorithm', brief: `Disambiguation type 1. Brain returns ONE approve file containing BOTH algorithms (Bulk Approve = clear by number; Approve-after-full-detail = open and review lines/tax/budget). The handoff (both algorithms in the file) happens FIRST; only then does the Resolver ask the user which they mean; user intent selects the algorithm; the Executioner runs the chosen one deterministically. Show the Resolver step that asks the user and the resulting algorithm choice.` },
  { id: 'create-and-approve', title: 'Create and approve (termination + authorization)', userQuery: `Create and approve a PO for this month's MRO items`, kind: 'termination-auth', brief: `Disambiguation type 2 + authorization. Chia starts with ONE algorithm, create_po. The Resolver resolves authorization: call the user-access service to learn the access level; surface whether this user may approve. At the END of create_po a termination criterion asks approve now or separately. "Approve now" + authorized -> fire create-and-approve inline (the second approve journey is NOT loaded). Not authorized or "approve separately" -> load the approve journey. Show authorization resolution and the termination branch.` },
];

phase('Sections');
const sectionResults = await pipeline(
  sections,
  (s) => agent(
    `${SPEC}

=== YOUR TASK ===
Write the tutorial section titled "${s.heading}" (id: ${s.id}).
Cover exactly this: ${s.brief}

Return a JSON object per the schema: a short lede plus 4-8 blocks (para / list / callout / code / note / table). Use callout.tone to color-code (llm = violet, deterministic = green, user = amber, service = blue, key = highlight). Keep it tight and concrete — total 250-500 words. Do NOT repeat the full architecture; assume sibling sections cover their own scope. Use real Ramco PO/PR/GR examples. Set id to "${s.id}" and heading to "${s.heading}".`,
    { label: `sec:${s.id}`, phase: 'Sections', schema: SECTION_SCHEMA }
  )
);

phase('Journeys');
const journeyResults = await pipeline(
  journeys,
  (j) => agent(
    `${SPEC}

=== YOUR TASK ===
Write a precise step-by-step walkthrough of how CHIA handles this exact user request:
"${j.userQuery}"
Kind: ${j.kind}.
Guidance: ${j.brief}

Return JSON per the schema. The steps[] array must trace the request actor-by-actor (User, Agent 1, Brain SDK, Finder, Resolver, Executioner, Ramco API), each step marked llm:true/false correctly, concrete and specific to THIS request (use the real numbers/codes from the query). Make the takeaway the single pedagogical point this example proves. Set id to "${j.id}".`,
    { label: `jrn:${j.id}`, phase: 'Journeys', schema: JOURNEY_SCHEMA }
  )
);

phase('Critic');
const okSections = sectionResults.filter(Boolean);
const okJourneys = journeyResults.filter(Boolean);
const critic = await agent(
  `${SPEC}

=== YOUR TASK (adversarial consistency critic) ===
Below are drafted sections and journey walkthroughs for the tutorial. Find every place that CONTRADICTS the ground-truth spec, mislabels which steps use an LLM, blurs the Brain-vs-Chia ownership boundary (the Brain makes NO user-level decisions; Chia resolves those), wrongly claims the journey JSON or the algorithm body is loaded into context, or duplicates the scope of another section. Be strict and specific; cite the section/journey id. Return JSON {overall_ok, issues:[{where, problem, fix}]}.

SECTIONS:
${JSON.stringify(okSections.map((s) => ({ id: s.id, heading: s.heading, lede: s.lede, blocks: s.blocks })))}

JOURNEYS:
${JSON.stringify(okJourneys.map((j) => ({ id: j.id, title: j.title, brainReturn: j.brainReturn, steps: j.steps, takeaway: j.takeaway })))}`,
  { label: 'critic', phase: 'Critic', schema: CRITIC_SCHEMA }
);

return { sections: okSections, journeys: okJourneys, critic };
