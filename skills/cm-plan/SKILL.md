---
name: cm-plan
description: "Use when you say '/cm-plan', 'build the marketing plan', 'turn the insights into a plan', 'sequence the recommendations', 'solution + execution plan for this client', 'marketing DD', 'fix this one problem for the client', 'what should we do about this problem', 'marketing plan', or after /cm-analyze produces an analysis doc. Compound Marketing — the PLAN stage (Stage 3). Two input modes: FULL-ACCOUNT (consume a /cm-analyze doc → a sequenced multi-initiative plan) or SINGLE-PROBLEM (a stated problem + cited evidence → a hardened solution+execution doc — the single-problem solution capability)."
---

# /cm-plan — Compound Marketing: Plan stage

> **Where this sits.**
> `/cm-audit` (Stage 1) → `/cm-analyze` (Stage 2) → **`/cm-plan` (this)** → `/cm-review` (Stage 4) → `/cm-agent-plan` (Stage 5a) → `/cm-execute` (Stage 5b).
>
> **Stage contract (read FIRST, every run):** `reference/protocol-cm-stage-contract.md` — the six contract steps (decisions recall, findings confirmation, quantitative-claim rule, handoff block, decision-time logging, open items) are mandatory for this stage. This skill is the thin driver; do not improvise contract mechanics from memory.
>
> Full pipeline reference: `reference/sop-cm-pipeline.md`
>
> **Companion:** when a plan action is a **measured test** (incrementality / brand-bid-down, geo holdout, budget-split lift, Google Ads native experiment, creative/LP A/B) rather than a direct change, route it to `/cm-experiment` (`reference/sop-cm-experiment.md`) to design + guardrail + baseline it before it ships.
>
> **Companion:** when a plan action's type is **produce creative** (make a new ad asset for a named format and target, then read it back before the next one), route it to `/cm-creative-loop` (`reference/protocol-cm-creative-adapter.md`, one adapter per asset type) to run one discovery → brief → draft → pre-check → approval → pre-registration → staged ship → read-back → verdict iteration per asset.

This is the **plan stage** — turn scored insights into a sequenced action plan. The output is a durable plan doc that the review stage (Stage 4) will adversarially probe and the build prep stage (Stage 5) will map to execution surfaces. No execution here. Plan only.

## Core principle

A plan with no success signal is a wish list. Every action names: who does it, when, how we know it worked, and what it costs if it doesn't.

## Input modes — detect first (KTD-1)

`cm-plan` runs in one of two modes. Detect from the input:

- **Full-account mode** — input is a `/cm-analyze` doc (or "plan the account / channel"). Consume the analysis → a sequenced **multi-initiative** plan (the default flow below).
- **Single-problem mode** — input is a stated **problem + cited evidence** for one issue (or "solution + execution for X", "marketing DD", "fix this problem"). This is the single-problem solution capability: produce a hardened **solution+execution** artifact for that single problem.

> **Invariant exception (documented, intentional).** The CM pipeline's rule is "each stage consumes the prior stage's doc." Single-problem mode is an **explicit exception**: its upstream is a problem statement + evidence, **not** a `/cm-analyze` doc. This is why `/cm-plan` can safely serve a reactive single-problem entry without re-creating a second pipeline.

Both modes run the **Scope gate** below before drafting, write a dated artifact, then hand off to `/cm-review` for the adversarial lens pass. The full-account flow is **Steps 1–5 below**; the single-problem flow is the **"Single-problem mode — methodology"** section immediately below (intake → evidence gate → draft → `/cm-review` → synthesize → approval gate), applying the same owner-map + evidence-pre-gate rules.

## Scope gate — both modes, before any draft (contract Step 6)

A plan cannot answer a "what are we building" question without inventing the answer. So before drafting or sequencing anything, run the contract's Scope gate (`reference/protocol-cm-stage-contract.md` › Step 6 › The Scope gate) against the input:

1. Read the input artifact's `## Open Items` section and the decision log. Do not rely on the handoff block or the invocation to say which items are scope-defining: an item with no `Scope-defining` field is unclassified, and you classify it here by the contract's definition. In single-problem mode, classify the open questions in the stated problem the same way.
2. Print the gate's one line exactly as the contract gives it: `Scope gate: CLEAR — …`, `Scope gate: SETTLED — …` or `Scope gate: OPEN — …`.
3. On `OPEN`: ask the user to resolve each open item or approve a stated assumption, one question at a time, and log the answer per contract Step 5 naming the item. If they settle every item, the plan is unconditional. If they do not, or the run cannot ask, draft conditional alternatives: one branch per plausible answer, each with its own actions, and `Plan status: conditional on <OI-ids>` in the header.
4. Non-scope open items (evidence gaps, outside-owned items) do not hold the plan; a finding an item caps is cited with its cap, never as confirmed.

## Single-problem mode — methodology

A client problem/opportunity (from an investigation, a brief, a meeting, or an ad-platform/monitoring finding) becomes a review-hardened recommendation with an execution plan — before anything reaches a client or vendor. Two sub-modes:

- **Create (default):** author a new Solution+Execution artifact, then run the 7-step flow.
- **Review:** an existing client deliverable (audit, proposal, growth plan) already exists and needs hardening before it ships. Read the whole artifact, then audit it **section by section** through the four lenses with a per-section apply gate. Fix mechanical issues inline; defer numeric-table reconciliation to a clean rebuild. Keep your own worked examples of prior audit-review passes in your reference docs so future runs can learn from them (see Appendix for a Red Pine example).

### The 7-step flow

1. **Intake** — capture: client slug, the problem, and the evidence already in hand. Then run the Scope gate above.
2. **Evidence gate (pre-draft)** — confirm the data is the FULL pull, not a sample. If a number came from a sampled/secondary source (a daily-brief sample, a dashboard tile), re-pull the authoritative source before drafting. Do NOT draft on un-verified numbers.
3. **Draft** the artifact (template below).
4. **Lens review** — dispatch all 4 lens agents in parallel over the draft (`cm-lens-evidence`, `cm-lens-measurement`, `cm-lens-ownership`, `cm-lens-brand-client`) via `/cm-review`. **Read the drafted artifact and embed its FULL text inline in each agent prompt between `<ARTIFACT>…</ARTIFACT>` markers — never pass only a file path.** A pathless task returns a single `missing` finding, and every real finding must quote a verbatim substring from the inline artifact (the anti-hallucination guard).
5. **Synthesize + revise** — fold confirmed findings into the artifact. Unresolved findings become "Open questions." Record every lens's verdict in the Lens Review Summary.
6. **Approval gate** — present inline via `AskUserQuestion` (Approve / Modify), mirroring your standard plan/build approval gates. Never skip.
7. **Hand off execution** — the artifact is a PLAN. Route execution to tactical `marketing-skills` (ads, cro, copywriting…) and to your message-drafting skill for any client/vendor comms. **Any action that changes state on a live client platform routes through `/cm-agent-plan` → `/cm-execute`'s Manifest-Gate model — Action Cards → Manifest Gate (`/cm-agent-plan`) → baseline → gate → act → read-back → receipt (`/cm-execute`) — never ad hoc browser automation or direct tool calls, even post-approval.** This is not optional once the plan is approved — approval authorizes the WORK, not a shortcut around the safety model that exists for exactly this failure class (a campaign build once ran ad hoc browser automation on a live client platform with no Manifest, no Action Cards, and no Effect Probe). Do not auto-send anything client-facing.

### Artifact location + template

**Location:** use the resolved artifact profile. Project-local: `CM Artifacts/<project-slug>-<run-id>-<YYYY-MM-DD>-solution.md`. Shared Drive: `Solution — <Problem/Channel> — <Client Display Name> — <YYYY-MM-DD>.docx`.

```
<!-- cm:solution -->
# CM Solution — <Client> — <Problem>

Plan status: <unconditional | conditional on OI-n>

## 1. Problem
<recap, every claim linked to evidence in §2>

## 2. Evidence base                                   <!-- Evidence lens -->
| Claim | Source (pull/query/URL) | Value | Confidence |
<one row per number used anywhere in the doc>

## 3. Solution
2–3 options, then the recommendation and the root-cause reason it is correct (not the cheapest patch). Mark the recommended option.

## 4. Execution plan                                  <!-- Ownership lens -->
| # | Action | Owner | Effort | Impact | Depends on | Rollback |
<phased; every row has an owner and a rollback>

## 5. Measurement plan                                <!-- Measurement lens -->
| Action | Success signal | Where observed | Check when |
<one row per recommended action; no action without a signal>

## 6. Risk / brand & channel / client-framing         <!-- Brand-Client lens -->
<positioning conflict, channel cannibalization, and how any client-facing framing should read>

## 7. Open questions
<unresolved lens findings + anything needing a human decision>

## Lens Review Summary
| Lens | Verdict | Findings folded in |
<one row per lens>
```

### Lens contract

Each lens agent receives the draft artifact **inline** (between `<ARTIFACT>…</ARTIFACT>` markers — never a bare path) and returns a JSON array of findings. Every finding's `claim` MUST contain a verbatim substring copied from the inline artifact; a finding that can't be quoted is invalid (anti-hallucination guard):

```json
[{ "claim": "...", "verdict": "confirmed|overstated|unsupported|missing",
   "severity": "P0|P1|P2|P3", "confidence": 0-100, "fix": "..." }]
```

P0/P1 findings MUST be resolved (revise the doc) or surfaced in Open questions before the approval gate. P2/P3 are advisory. The owner lens resolves owners from `reference/sop-cm-execution-owner-map.md`.

### Global rules (single-problem mode)

- Data integrity: never draft on a number you have not traced to its authoritative source. Flag inferences with "⚠️ INFERENCE".
- Recommend the root-cause option, not the cheapest patch.
- Never auto-send client-facing comms — route through `/draft-message` (or your own drafting/comms workflow).

## Step 1 — Read the inputs (full-account mode)

**Required input:** the insights doc from Stage 2. If it's not provided, ask for the path or offer to run `/cm-analyze` first. (Single-problem mode skips this — its input is the problem + evidence.)

Read:

1. **The insights artifact** — read the complete Stage 2 artifact from the resolved workspace and same run; extract the "What to change" scored table as the primary raw material.
2. **Prior plan artifacts** — search the selected workspace for this project/client's prior plans to see what is already in flight. Do not merge a second storage profile implicitly.
3. **Client context** — your client/account folder's context doc for owner map, vendor relationships, and execution constraints (e.g., the ad vendor's scope, platform integration, your vs vendor authority). Read the **success line** from the `Client Context — <Channel> — <Client Display Name>` doc (the project-designated context doc in project-local mode) in its own shape: metric bands, a metric with no bands yet, or an agreed outcome that is deliberately not a metric. Carry it forward verbatim. If the insights doc states a different line, the Client Context doc wins; flag the mismatch as an Open Item. If there is no persisted line, or the user agrees or clarifies one during this run, hand it to `/cm-channel-discovery` (the only writer) before writing the plan. Never derive bands or a metric target over an agreed outcome.
4. **Business context** — any upcoming launches, seasonality, budget cycles, or known constraints from recent meeting notes.

Confirm the **planning horizon**: default 30-day sprint unless context suggests otherwise (a campaign launch, a seasonal peak, a quarterly planning cycle).

Then run the **Scope gate** (above) on the insights artifact before sequencing.

## Step 2 — Sequence the actions

Convert the "What to change" table from the insights doc into a prioritized plan. Sequencing rules:

1. **Quick wins first** (Very Low / Low effort) — prove momentum, build trust, compound into bigger moves.
2. **Blockers before dependents** — if Action B requires Action A's output (e.g., LP fix before bid increase), A goes first.
3. **Risk-ordered for budget-affecting actions** — changes that affect live spend (bid changes, campaign pauses, budget reallocations) sequence AFTER their pre-flights (LP audit, tracking verify).
4. **Spread the automation ladder** — include at least one fully-automated action (copilot executes without sign-off), one copilot-with-approval action, and one you-decide action per plan cycle. Avoid all-you plans (creates bottleneck) and all-automated plans (removes oversight).

## Step 3 — Write the plan doc

**Location:** use the analysis artifact's profile and stable run ID. Project-local: `CM Artifacts/<project-slug>-<run-id>-<YYYY-MM-DD>-plan.md`. Shared Drive: `Plan — <Channel> — <Client Display Name> — <YYYY-MM-DD>.docx`.

**Structure:**

```markdown
# <Client> — <Channel> Marketing Plan — <YYYY-MM-DD>

## Context

- Insights source: [link to Stage 2 analysis doc]
- Planning horizon: [30 days / specific date range]
- Success line: [verbatim from the Client Context doc, in its shape: metric bands, metric with no bands yet, or agreed outcome (no metric, by design) with its guardrails; set-on date]
- Owner map: You · Copilot (Claude) · Vendor (the ad vendor / other) · Auto
- Plan status: [unconditional | conditional on OI-n — one Action plan per branch below]
- Waiting on outside party: [OI-ids from the insights doc, each with the finding it caps, or "None"]

## Goal, problems, solution

- **Goal:** [the outcome this plan serves, in plain language, with its success line as agreed; for an agreed outcome, the outcome and guardrails, never a metric target the agreement ruled out]
- **Problems:** [what stands between today and the goal, one line each, plain language]
- **Solution:** [what the plan does about them, in 1–3 sentences a non-marketer can repeat]

## Bottom line

[2–3 sentences: what this plan does to the success line and why now]

## Action plan

| #   | Action | Impact | Effort | Owner              | Surface    | Success signal                | Timing |
| --- | ------ | ------ | ------ | ------------------ | ---------- | ----------------------------- | ------ |
| 1   | ...    | High   | Low    | Copilot + approval | Ad platform tool | ROAS ↑ from X to Y within 14d | Week 1 |
| 2   | ...    | ...    | ...    | ...                | ...        | ...                           | ...    |

## Dependencies + sequencing

[Note any action → action dependencies that affect order]

## Budget impact

- Planned spend change: [+/- $X or %]
- Spend cap: [MAX_SPEND_CHANGE for Stage 5 build plan]
- Requires your approval above: [$X threshold]

## What this plan doesn't address

[Actions from the insights doc intentionally deferred — with why]

## Success review date

[When to run the next /cm-audit to measure results]
```

Every action still names its success signal (Core principle); a per-action signal is not the success line. Under an agreed outcome, each signal measures that action's own effect against the agreed outcome or a guardrail (for example, "new creative beats the last round" or "spend stays inside the ceiling"). A metric the agreement ruled out may appear only as an observation, never as the goal or a target.

Show the plan doc path in chat. Render the **Goal, problems, solution** block and the Action plan table inline, in that order, so the user sees what the plan is for before the task list. A recap of the plan later in the session leads the same way: goal, problems, solution, then decisions and actions. (2026-10-30: after a plan and its review, the user still had to ask "what's the problem, solution, goal" because the close led with tasks.)

## Step 4 — Surface the highest-risk action

After rendering the plan table, call out the single action most likely to fail review (Stage 4) or require the most care in execution (Stage 5). Frame it as:

> "Watch-out: Action #N ([name]) is highest-risk because [reason]. Stage 4 review will likely flag it — suggest we pressure-test the [evidence/measurement/ownership] before approving."

## Step 5 — Hand off

The handoff block opens with the plan's one-line goal and one-line solution before the next command, and carries the `Plan status:` line, so the next session starts from what the plan is for. Offer to proceed to `/cm-review` (Stage 4) to adversarially probe the plan before committing to execution. Always recommend running the review before Stage 5 — the lenses exist to catch things the planner misses.

## Close — session-wrap offer (R10)

If this session settled a durable marketing decision, produced a CM artifact the user reworked before approving, or surfaced a methodology learning worth carrying forward, offer `/cm-session-review` as the wrap step: "This session settled something worth capturing — run `/cm-session-review` to mine the learnings and close the CM loop."

## Self-update directive

When this run surfaces a recurring planning pattern (e.g., "we always need a LP pre-flight before bid changes"), a missing owner category, or a plan structure improvement — update this file or propose the improvement before finishing.

## Appendix — Red Pine reference implementation (optional)

Red Pine Digital's own deployment of this skill keeps a library of prior "Review" sub-mode passes as worked examples — e.g. `protocols-and-sops/case-seedboy-audit-review.md`, a section-by-section hardening of a pre-existing client audit doc through the four lenses. If your workspace accrues a similar body of past reviews, store them as durable case docs (Red Pine's convention: `case-<slug>.md` in its internal SOP knowledge base) so future single-problem runs can pull precedent instead of starting cold.
