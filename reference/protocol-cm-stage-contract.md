# CM Stage Contract

> **Cross-cutting behavioral contract for all cm-\* skills.** Every stage skill reads this FIRST, every run. The skill is the thin driver; this doc is the canonical spec for the six contract steps. Do not improvise contract mechanics from memory.
>
> Pipeline reference (stage order, artifact naming, Drive mechanics): `reference/sop-cm-pipeline.md`. This doc does not restate pipeline mechanics — it defines the per-stage behavioral gates.

---

## Scope

This contract applies to every cm-\* stage skill: `/cm-audit`, `/cm-analyze`, `/cm-plan`, `/cm-review`, `/cm-agent-plan`, `/cm-execute`, `/cm-experiment`, `/cm-creative-loop`, `/cm-compound`, `/cm-analytics-audit`. The front-door dispatcher (`/cm`) and the standalone handoff skill (`/cm-handoff`) bind via their own Step 0, which loads this contract and runs its recall step once before routing. The session-wrap trigger (`/cm-session-review`) references this contract but is not itself a pipeline stage (it does not produce a pipeline artifact; it invokes `/cm-compound` for the actual write).

**Legitimate bypass.** A stage may skip a contract step only when the step's own bypass note permits it. No other reason qualifies. If a step cannot fire (tool unavailable, data missing), the stage surfaces the failure loudly and carries the gap in its handoff block — it does not silently skip.

**Live-platform execution routes through `/cm-agent-plan` → `/cm-execute`, never ad hoc.** Any action that changes state on a live client platform (a bid, a page edit, a status flip, a browser-driven click) routes through the Manifest-Gate model — Action Cards → Manifest Gate (`/cm-agent-plan`, Compile) → baseline → gate → act → read-back → receipt (`/cm-execute`, Run) — regardless of which stage is running or whether the plan is already approved. `/cm-plan` (Step 7) hands off to tactical skills and to your message-drafting skill for comms only; it never drives the live platform itself, even post-approval. This closes the gap that let a campaign build run ad hoc browser automation with no Manifest, no Action Cards, and no Effect Probe.

---

## Contract Step 1 — Decisions Recall (R4)

**When:** Before any stage work begins. This is the first action after loading the contract.

**What:** Dispatch the `cm-learnings-researcher` agent with a `<work-context>` block (Client slug + display name / Stage / Channels/topics / Task tracker, when the workspace keeps one). List the returned carry-forward items visibly in chat before proceeding.

**The task tracker is a recall surface too.** When the workspace keeps a task tracker for this project (a work board, an issue list, a task manager), recall also reads the project's open, snoozed and deferred items there, because a decision made on the tracker ("not doing X now") never reaches the decisions log on its own. Each such item lands under **Decisions (settled)** with its tracker id, or as a carry-forward constraint. A tracker you could not read is "recall unreachable", never "none". Worked here: 2026-10-30, a UTM deferral recorded only on the tracker was missing from a plan's recall and reached it only because a separate hook happened to fire.

**Output shape:**

```
## Prior CM Learnings — <Client Display Name>

**Decisions (settled):**
- <date> · <stage> · <decision> — <why>
- ...

**Topic-specific learnings:**
- <learning summary> (Source: <doc title>)
- ...

**Tracker items (open, snoozed, deferred):**
- <tracker id> · <status> · <what it settles or blocks for this run>
- ...

**Recall status:** <"X decisions + Y learnings + Z tracker items recalled" | "No prior learnings for this client" | "⚠️ Recall unreachable — <error>; prior learnings may exist but are unread">
```

**Distinguish "genuinely none" from "recall unreachable."** An empty result from the search = genuinely no learnings (early-adoption normal). MCP tool failure or unavailability = loud caveat, not a clean "none." Never conflate them.

**Bypass:** None. This step always fires. If the environment auto-dispatches recall before the stage loads, the stage still lists the results visibly — the step is mandatory regardless of how the recall was triggered.

---

## Contract Step 2 — Findings Confirmation (R5)

**When:** Before writing the stage's artifact (Drive doc). After the stage has gathered evidence and formed findings, but before any artifact write.

**What:** Render a findings block with the fixed machine-checkable shape below. Ask the user to confirm the findings and supply any context the stage could not find. Do not write the artifact until the user confirms.

**Output shape — one block per finding:**

```
### Finding <N>: <claim>

- **Source:** <what produced this — tool name, doc title, live system read>
- **Denominator + coverage:** <what the rate/number is out of; what fraction of the full population was sampled>
- **Proxy validity:** <is this metric a valid proxy for the claim, or an indirect measure? note if the metric measures something adjacent but not identical>
- **Live-platform verified:** <yes/no + how — REQUIRED for any current-state claim (live/not-live, built/not-built, launched/not-launched); "N/A" for findings that assert no current-state fact>
```

**Live-platform verified — why this field exists.** A CM Solution doc's Problem section asserted that a client's sales channel "hasn't launched yet" — it had, and was already selling thousands of products. Not caught by drafting, by any of the 4 adversarial review lenses, or by the approval gate — only found once live browser automation began, after approval closed. A current-state claim is not a quantitative claim (Step 3 doesn't cover it) and reads as settled fact unless something forces the stage to say how it knows. This field forces that: "yes — read the live channel admin, 2026-09-04" passes; "no — inferred from the last audit doc" fails and must be re-verified against the live platform before the finding stands.

**Client estimates are hypotheses.** Treat a client's qualitative or numeric estimate as an unverified hypothesis until checked against the live platform over a comparable scope and time window. Before it enters a plan as confirmed evidence, record the original estimate, observed result, scope/window, and verification method/date in the finding. Record a material discrepancy as a signal to investigate; a greater-than-2x difference between comparable numeric values qualifies. Do not assign a numeric multiplier to vague language or mismatched scopes/windows, or infer the client's motive from the discrepancy. If verification is unavailable, retain the hypothesis tag under the bypass below.

**Worked example (passes the gate):**

```
### Finding 1: 4 hard bounces persist across reads

- **Source:** email-processing log (inbox pipeline record), 2026-07-09
- **Denominator + coverage:** 4 bounces on 81 of 580 processed emails (14% coverage); full-segment bounce rate unknown
- **Proxy validity:** Direct measure — hard bounces are observed, not inferred
- **Live-platform verified:** N/A — not a current-state claim
```

```
### Finding 2: The new sales channel has not launched yet

- **Source:** live channel storefront, read via browser automation, 2026-09-04
- **Denominator + coverage:** N/A — binary state claim
- **Proxy validity:** N/A — binary state claim
- **Live-platform verified:** yes — read the live storefront directly, 2026-09-04; thousands of products listed and purchasable
```

**Worked example (fails the gate):**

```
### Finding 1: 6.67% bounce rate

- **Source:** ??? (no denominator stated)
- **Denominator + coverage:** NOT STATED — headline rate without coverage
- **Proxy validity:** Cannot assess without knowing what was measured
- **Live-platform verified:** N/A
```

```
### Finding 2: The new sales channel has not launched yet

- **Source:** last audit doc, 2026-06-01
- **Denominator + coverage:** N/A — binary state claim
- **Proxy validity:** N/A — binary state claim
- **Live-platform verified:** NOT STATED — current-state claim with no verification method
```

The first example fails because the headline rate has no denominator, no coverage, and no source. The stage must restate it as "4 bounces on 81 of 580 processed (14% coverage)" before the gate passes. The second fails because it is a current-state claim (live/not-live) carrying no live-platform verification — the stage must read the live platform before the finding stands, not assert from a stale doc.

**Bypass:** Hypothesis-stage findings (explicitly marked as such by the stage — e.g., cm-audit data-gathering that flags items as "unverified hypothesis") may render the findings block with a `⚠️ HYPOTHESIS — not yet verified` tag and proceed without blocking. The tag must be present; untagged unverified claims fail the gate. The Live-platform-verified field has no separate bypass — an untagged hypothesis-stage current-state claim still needs the field, answered `no — hypothesis, not yet verified` rather than omitted.

---

## Contract Step 3 — Quantitative-Claim Rule (R6)

**When:** Every time a quantitative claim appears in stage output — findings, artifacts, handoff blocks, chat summaries.

**Rule:** Every quantitative claim states its denominator and coverage. A headline rate without coverage fails the gate and must be restated with its full denominator before it propagates.

**Two questions the gate asks:**

1. **What is the denominator/coverage?** — "6.67% bounce" fails; "4 bounces on 81 of 580 processed (14% coverage)" passes.
2. **Is the metric a valid proxy for the claim?** — A quality-blind metric (e.g., word count as a proxy for draft quality) fails even if the denominator is stated. Verify against the live artifact, never a doc summary.

**Enforcement:** The findings block (Step 2) carries the denominator/coverage and proxy-validity fields explicitly. The `/cm-review` evidence lens cross-checks the provenance block shape during its adversarial review.

---

## Contract Step 4 — Handoff Block (R7)

**When:** After the stage writes its artifact. Every stage ends by emitting a handoff block inline in chat.

**Be thin. Point at the document; do not restate it.** The handoff block is a pointer, not a second copy of the artifact. If the artifact carries a Step 6 Open Items section, the handoff block's Evidence field is a one-line pointer to the doc, not a restatement of every finding — findings live in the doc; open items live in the doc's Open Items section and are pulled into the block verbatim (same IDs, same wording), never re-derived or re-summarized into new prose. Re-typing what the doc already says is the failure mode this rule exists to stop — it's how a handoff drifts out of sync with the artifact it's supposed to point at.

**Output shape:**

```
## Handoff — <Stage> complete

**What was done:**
- <1-2 lines summarizing the stage's work>

**Artifacts:**
- <artifact type> — <doc title> (Drive link or path)
- ...

**Evidence:**
- See <doc title> for full findings with provenance. <0-1 lines max of framing, only if the doc's scope needs a pointer sentence — no restated findings.>

**Open items (from <doc title>):**
- <OI-id> (blocking: yes/no · scope-defining: yes/no · outside owner: no|<who>) — <short description, verbatim from the doc>
- ... (or "No open items — this artifact carries no unresolved gaps.")

**Waiting on outside party:**
- <OI-id> — <who> · caps <the finding it caps> (the next stage carries the cap)
- ... (or "None.")

**Decisions made:**
- <date> · <stage> · <decision> — <why>
- ...

**Carried-over context (for the next stage):**
- <what the next stage needs to know without re-deriving>

**Don't repeat (confirmed findings, closed questions):**
- <what's settled and should not be re-opened>

**First step:**
- `<literal, pastable command>` — <one-line reason>
```

**The "First step" field is a command, not a description.** It must be something the user can paste as-is to continue — never a sentence describing what should happen next. Two cases:

1. **A blocking open item this stage's resume can close remains** (`Blocking: yes`, `Outside owner: no`, and not scope-defining). The first step is THIS stage's own resume invocation, addressed at the specific open items — never the next pipeline stage. Shape: `` `/cm-<stage> — resume open items: "<doc title>"` ``. This routes back into the same stage (see the stage's own Resume Mode, most stages should define one alongside their Step 4/5 artifact-writing step) to close the gaps, not forward into analysis/planning built on an artifact that admits it isn't finished.
2. **Otherwise** (no open items, only non-blocking ones, or blocking ones only an outside party can close). The first step is the next pipeline stage's normal invocation, with two additions:
   - **Outside-owned blocking items** are named in `Waiting on outside party`, each with its owner and the finding it caps. Resume mode cannot close an item that waits on someone else's action, so routing to it would be a loop that cannot finish. The next stage starts, and it treats each capped finding as capped: it may cite it only with its cap, and nothing it concludes may rest on it as confirmed, until the item closes.
   - **Scope-defining items** (Step 6) are named in the command itself, e.g. `` `/cm-plan "<doc title or path>" — scope items open: OI-2, OI-3` `` (the suffix is a pointer; the plan's Scope gate still reads the artifact's Open Items). Analysis may finish with them open; the plan's Scope gate (Step 6) settles them. A stage before the plan names them the same way in its next-stage command, and the next stage carries them forward, still open and with the same wording, into its own Open Items, so the plan's input always holds them.

Mixed cases. A closable blocking item and an outside-owned one together → rule 1: the resume closes what it can and carries the outside-owned item forward still open. A scope-defining item never routes to resume, even when it is blocking and waits only on the user: resume mode cannot settle a "what are we building" decision, so it goes by rule 2 to the plan's Scope gate, and the finding it caps stays capped until then. An outside-owned item that is also scope-defining → rule 2, and the Scope gate still applies to it.

Never mix the two: if rule 1 applies, the first step is the resume command, full stop — do not simultaneously suggest advancing to the next stage as an alternative in the same field. If the user wants to advance anyway despite open items, that's their call to make explicitly, not a default the handoff offers.

**Rendering:** Inline in chat, always, wrapped in a single fenced code block (triple backticks around the whole block, from `## Handoff —` through the last `First step` line) — never bare chat markdown. This is so the block is copyable in one click and pasteable in a second, which is the entire point of a literal, pastable "First step" command (see above): a command that can't be one-click-copied isn't actually thin, it's just short. A file copy is optional and never a replacement. The handoff block is internal scaffolding — strip it from any client-shared artifact (see Client-Facing Stripping Rule below).

**Bypass:** None. Every stage emits a handoff block, even if the stage produced no artifact (e.g., cm-compound invoked with nothing to capture → handoff block says "no learning captured this run").

---

## Contract Step 5 — Decision-Time Logging (R8)

**When:** At the moment a decision is made — during AskUserQuestion answers, chat confirmations, or any explicit choice the user makes.

**What:** Append the accepted decision to the decision log in the artifact workspace profile resolved under `reference/sop-cm-pipeline.md`. A proposal, recommendation, or draft does not become a decision merely because it appears in the log format.

**Project-local profile:**

- Find or create `<project-slug>-decisions.csv` in the flat `CM Artifacts` directory.
- Use this exact header: `decision_id,project,run_id,stage,decided_on,decision,rationale,status,source`.
- Allocate a stable, unique decision ID; quote CSV fields correctly; append exactly one row at decision time; then parse the complete CSV to verify column count and round-trip safety for commas, quotes, and multiline text.
- `run_id` identifies the pipeline cycle; `source` points to the artifact, live receipt, or URL that carries the decision's evidence. Use `active`, `superseded`, or `reversed` status rather than deleting history.

**Shared-Drive profile:**

- Find or create `Learning — Decisions — <Client Display Name>.docx` in the canonical `Compound Marketing` folder. Append one row as `| <YYYY-MM-DD> | <Stage> | <Decision> | <Why / rationale> |`.
- Update in this order: **download → local edit → upload under the identical title → read the new file back → trash the old file by its ID.** The old log is the only copy of the client's settled decisions until the new one is read back, so nothing is trashed before that. Trash only a file whose ID differs from the new one and whose every row you have read and found in the new file; a copy that appeared since you read the folder stays, and is reported. Where a write replaces the old file in place (a local mount, or a connector that keeps the file ID), there is nothing to trash: on a mount, write the new version under a temporary name in the same folder, read it back, then move it over the old file. Update the folder's manual index when creating the doc.
- **Two or more logs under the title.** This applies to every read of the log (recall, the Scope gate, a review), not only to updates. List the whole folder first; an earlier update that could not trash the old file leaves two. The **current log** is the copy that holds every row of all the others (if the copies are identical, the newest). Read and update that one, then try once to trash the copies it supersedes as well as the one just replaced. A copy that still cannot be trashed does not block this update or later ones: some connectors may only trash files they created. If no copy holds every row of the others, the log is **ambiguous**: write and trash nothing, take the error path below, and report every file ID with the rows found in only one copy, so the user can merge them.

| Update stops at | What the folder holds | Decision logged? | Do this |
| --- | --- | --- | --- |
| Upload returns an error | The old log. List the folder again before any retry: an upload can land and still return an error, and a landed file continues at the read-back. | No, unless it landed | Trash nothing; error path below |
| Read-back fails, or the new file lacks a row | The old log and an unproven new file | No | Leave the old log; trash the new file, or report both file IDs if that is refused; error path below |
| Trash of an old log is refused or no tool can do it | Two logs; the new one is current | **Yes** | Report it with the line below; no `PENDING DECISION LOG` |

A refused trash is reported in chat and in the session's handoff block, with both file IDs, so the user can trash the old copy:

```
**DUPLICATE DECISION LOG:** <title> · current: <file ID> · superseded, not trashed: <file ID(s)> · <error>
```

**Error path:** If the selected log is unavailable, unwritable, ambiguous (in shared Drive: several copies and none holds every row), or fails validation, surface the failure loudly and carry the unlogged decision verbatim in the session's handoff block. Never redirect to the other profile:

```
**PENDING DECISION LOG:** <date> · <stage> · <decision> · <why>
```

**Bypass:** None. Decisions are logged at decision time, not at session wrap. The selected decision log is the first recall surface Step 1 reads on the next run.

---

## Contract Step 6 — Open Items (R9)

**When:** Whenever a stage's artifact carries an unresolved gap — a live tooling defect, a missing data source, an unreconciled discrepancy between two readings, a capability the stage needed and didn't have, a "what are we building" question nobody has settled yet. This is the same material that used to get buried as freeform prose in a "Gaps" or "Open questions" section; Step 6 makes it a fixed, addressable, machine-checkable list instead.

**Why this exists.** A `/cm-audit` run once wrote 5 flagged gaps as prose, then the handoff block (Step 4) restated them in its own words, and the next session's `/cm-handoff` invocation restated them again in a third form — three descriptions of the same 5 things, drifting slightly each time, with no single place that said which ones were actually closed. Step 6 makes the artifact itself the one place open items live; everything downstream (handoff blocks, resume invocations, the next stage) points at it instead of re-describing it.

**What:** Any stage artifact with unresolved gaps ends with a fixed-shape `## Open Items` section:

```
## Open Items

- **OI-1** — <one-line description of the gap>
  - *Blocking:* yes (caps <Finding N>) / no — does this gap invalidate or cap the confidence of a finding elsewhere in this doc, or is it a parallel note that doesn't block downstream use of the rest of the doc?
  - *Scope-defining:* yes/no — is this a material "what are we building" question rather than an evidence gap?
  - *Owner:* <what closes this — a tool/code fix, a user decision, a live-platform re-read, another team's action>
  - *Outside owner:* no | yes — <who>
  - *Closes when:* <the concrete condition that resolves it — not "investigate further," a testable condition>
  - *Status:* open | closed (<date closed, one-line resolution>)

- **OI-2** — ...
```

The three flags are independent; one item can carry any combination.

- **Blocking — an evidence gap blocks only the conclusions that depend on it.** `yes` names the finding(s) it caps. Those findings reference the item by ID and stay capped; every other finding in the doc, and the conclusions built on them, stay usable downstream. A gap that caps no finding is `no`.
- **Scope-defining — a material question about what the work is.** `yes` when the item asks which deliverable, target, direction, audience or success line the work commits to, the data cannot answer it, only a decision can, and the plan's actions would differ with the answer. A number we do not have yet is an evidence gap, not a scope question, even when it is blocking. A question whose answer would not change the plan is non-material: `no`, and it stays a non-blocking note.
- **Outside owner — only someone outside this session can close it.** `yes` when another team, the client, a vendor or a platform must act before it closes, so this stage's resume mode cannot close it. The user in the session is not outside: an item waiting on the user's decision is `no`. When `Owner` names another team's, the client's or a vendor's action, `Outside owner` is `yes` and names the same party; the two fields never disagree.
- **Artifacts written before these fields existed** (plugin 0.11.8 and earlier) carry only `Blocking`. Read a missing `Outside owner` from the `Owner` field by the rule above. Wherever a skill says "an item this stage can close", it means `Outside owner: no` read this way, and not scope-defining. Read a missing `Scope-defining` as unclassified, never as `no`: the plan's Scope gate classifies it itself.

### The Scope gate — no unconditional plan over an open scope question

Every stage that writes a plan (`/cm-plan`, both input modes) runs this gate before it sequences anything. It reads the input artifact's Open Items (not the handoff block, so a plan started without one still hits the gate) and the decision log (Step 5), and classifies any item whose `Scope-defining` is missing. In single-problem mode it classifies the open questions in the stated problem the same way.

A scope-defining item is **settled** when one of these holds:

1. **Resolved** — its `Status` is closed with a resolution, or the decision log holds an `active` decision that answers it, naming the item.
2. **Approved assumption** — the plan states the assumption it will plan on, the user explicitly approves that assumption, and the approval is logged per Step 5 naming the item. Planning on an unstated or unapproved assumption is not settled.

An item that is not settled leaves one exit: **conditional alternatives** — the plan presents one branch per plausible answer, each with its own actions, and its header reads `Plan status: conditional on <OI-ids>`. Ask the user to resolve the item or approve an assumption first; when the run cannot ask (unattended, a dry run), take the conditional exit. A conditional plan may go to `/cm-review`; `/cm-agent-plan` compiles only an unconditional plan or one branch the user has chosen and that choice is logged.

The gate prints exactly one line before the plan is drafted, and the plan header carries the matching `Plan status:` line. With several scope-defining items, any unsettled item makes the line `OPEN`, listing only the unsettled ones; `SETTLED` lists every item, separated by `; `.

- `Scope gate: CLEAR — no scope-defining open items` → `Plan status: unconditional`
- `Scope gate: SETTLED — <OI-id>: <resolved | assumption approved> (<decision id or closure>)[; <OI-id>: …]` → `Plan status: unconditional`
- `Scope gate: OPEN — <OI-id>: <the question>[; <OI-id>: <the question>]` → `Plan status: conditional on <OI-ids>` unless the user settles them before the draft

An unconditional plan written over an open scope-defining item is a P0 at `/cm-review`.

IDs are stable and local to the artifact (`OI-1`, `OI-2`, ...) — they do not need to be globally unique across documents, only unique within the doc that owns them. Every quantitative finding elsewhere in the doc that Step 2/3 tagged `⚠️ HYPOTHESIS` because of one of these gaps should reference the Open Item by ID (e.g., "see OI-1") rather than repeating the caveat inline — one statement of the caveat, referenced, not restated.

**Resume mode.** A stage that produces a dated artifact (Audit, Analysis, Plan, etc.) should support being re-invoked specifically to close open items from its own prior artifact, without redoing the stage's full scope of work. This is the "resume" half of Step 4's resume-command rule: the stage reads the prior doc's Open Items list, does only the work needed to close the referenced items (verify a tool fix landed, pull the one missing data point, reconcile the one discrepancy), and writes a new dated artifact that explicitly states which Open Items it closes (updating their `Status` to closed with a one-line resolution), which it carries forward still open, and any new ones it found. It does not silently re-run the entire stage from scratch. Resume mode closes only what this stage can close: an item with `Outside owner: yes` is carried forward still open, and its closure is re-checked when the next artifact is written. Each stage skill defines its own Resume Mode step (see `/cm-audit`'s as the reference implementation); a stage with no Resume Mode yet should say so rather than silently lacking the capability.

**Bypass:** A stage whose artifact has no unresolved gaps omits the Open Items section entirely, or states `## Open Items` — `None.` explicitly. Do not write an empty or placeholder Open Items section "just in case" — its presence is itself a signal that something is unresolved.

---

## Client-Facing Stripping Rule

The following are internal scaffolding — strip them from any client-shared artifact:

- Handoff blocks (Step 4)
- Provenance blocks (Step 2 findings)
- Recall digests (Step 1)

The one deliberately client-facing artifact is the **Execution Tracker** (created by `/cm-agent-plan` after the Manifest Gate, kept updated by `/cm-execute` as cards run, per the Marketing Execution Protocol). It has its own format and is shared with client approval.

**Why this rule exists:** Internal QA scaffolding leaking into a client-shared doc is a known failure mode. The rule is explicit: if it's a contract step's output shape, it's internal unless the artifact's spec says otherwise.

---

## Verification

This doc reads standalone. A skill author can implement a compliant stage from it without reading any cm-\* skill. The contract's enforcement is layered:

1. **L1 — Blocking-and-visible instructions** in this doc (every skill loads it).
2. **L2 — Mechanical injection (optional, environment-dependent)** — if your environment supports pre-tool hooks, one can inject a recall reminder automatically before the skill loads (coverage would extend to all sixteen CM skills in `skills/`); otherwise the skill's own Step 1 satisfies this layer manually.
3. **L3 — Machine-checkable provenance shape** (the findings block's fixed shape is cross-checked by `/cm-review`'s evidence lens during adversarial review).
4. **L4 — Open Items as the single source of truth** (Step 6's fixed shape is what `/cm-handoff`, every stage's own handoff block and the plan's Scope gate read from — a handoff that lists an open item not present in the artifact's Open Items section, or restates findings instead of pointing at the doc, is out of compliance with Step 4).
5. **L5 — Fixture dry runs** — `docs/fixtures/open-items/run-dry-runs.sh` runs the routing and Scope gate rules above against fixture artifacts in a fresh `claude -p` agent. Re-run it after any edit to Step 4, Step 6 or a stage's handoff or Scope gate step.

No runtime hard block mid-run: the gated property is judgment, and a hard block would false-fire on legitimately-unverified hypothesis-stage claims.
