---
name: cm-analyze
description: "Use when the user says '/cm-analyze', 'strategic insights', 'what's working/not', 'analyze the channel or account data', 'what should we change', 'which lever should we pull', 'where's the opportunity', 'score/rank/prioritize these opportunities', 'RICE this', 'give me a RICE table', or after an audit/data refresh. Compound Marketing — the ANALYZE stage (Stage 2). Turn a marketing data set / account / channel — or an existing list of opportunities pulled from meeting history / a backlog — into a small set of high-confidence, scored strategic insights (what's working, what's not, what to change, why), written to a deliverable doc. Sits after /cm-audit (Stage 1) and before /cm-plan (Stage 3) + /cm-review (Stage 4). Reads the data first — never analyzes from generic knowledge."
---

# /cm-analyze — Compound Marketing: Analyze stage

> **Where this sits.** Compound Marketing mirrors Compound Engineering's "80% before building":
> `/cm-audit` (Stage 1) → **`/cm-analyze` (this, Stage 2)** → `/cm-plan` (Stage 3) → `/cm-review` (Stage 4) → `/cm-agent-plan` (Stage 5a) → `/cm-execute` (Stage 5b). This skill converts _what is_ (audit + data) into _what to do and why_, as a durable doc the plan stage consumes.
>
> **Stage contract (read FIRST, every run):** `reference/protocol-cm-stage-contract.md` — the six contract steps (decisions recall, findings confirmation, quantitative-claim rule, handoff block, decision-time logging, open items) are mandatory for this stage. This skill is the thin driver; do not improvise contract mechanics from memory.
>
> Full pipeline reference: `reference/sop-cm-pipeline.md`

CE roots this carries: **ground every claim in real observed data** (no platitudes), **adversarial honesty** (call out what's not working + the cost of inaction), **economics first**, **capture as a durable artifact** that compounds (the doc feeds the plan stage and the next analysis).

## Core principle

An insight with no cited number from the actual account/data is an opinion, not analysis. Every claim names the **metric, the value, and where it came from** (row / week / segment / source). Read the data first; reason from it.

## Step 1 — Frame the engagement

Establish, briefly:

- **Domain / channel** — paid ads (Google/Meta), SEO, email/lifecycle, CRO, content, social, full-funnel. This selects the framework + the specialist (Step 3).
- **The profitability / success line** — what "good" means for THIS client account, read from the `Client Context — <Channel> — <Client Display Name>` doc (the project-designated context doc in project-local mode) in whichever shape it was agreed. That may be metric bands (ROAS / CoS for ecom paid; CAC:LTV; pipeline/CPL for lead-gen; open/click/revenue-per-send for email), a metric with no bands yet, or an agreed outcome that is deliberately not a metric (goals + guardrails). Carry it forward as written. Never assume a generic benchmark, and never derive bands or a metric target over an agreed outcome.
- **Inputs available** — the audit output (`/cm-audit` if it ran), the live data source, and the context docs (Step 2).

**This stage never writes the success line, and never drops one.** If the success line is absent, stale or unclear, invoke `/cm-channel-discovery` before writing the analysis doc. The same applies if the user states, agrees or clarifies one during this run (for example, "we agreed success here is not a cost target"). Hand over any line the user stated, verbatim with its source, so discovery records it in its own shape and the next `/cm-audit` finds it. Then continue against the persisted line. Don't settle it with an ad hoc question whose answer lives only in this stage's dated doc. If the domain (not the success line) is genuinely unclear, ask ONE outcome-framed question, then proceed.

## Step 2 — Read the data + ground in methodology (MANDATORY, before any conclusion)

1. **Pull the actual numbers.** Read the real source — the performance dashboard sheet (via your spreadsheet/analytics tool), the ad-platform API (Google Ads, Meta, etc.), your web analytics (GA4, etc.), the analytics export, the email platform. Trust live cells over any stale dump; sample the boundary between recent and old data. Note provisional data (web analytics last 24–48h unprocessed; platform retention limits; double-counted conversions).
2. **Ground in your methodology + client context** — read your channel's audit SOP / account-intelligence doc rather than reasoning from generic best practice. For Google Ads: your daily-analysis-questions framework (a 10-category audit: Spend Health, Conversion Performance, Traffic Quality, Impression Share, Bidding, Ad Quality, Account Structure, Negatives, Vendor Activity, Business Context) plus any account-economics / conversion-discrepancy / LP-audit-gate reference doc you maintain. For other channels: the matching SOP + your client/account folder's audits + recent meeting context. Cite them; don't paraphrase from memory.
3. **Delegate the deep channel read when a specialist exists.** If your workspace provides a channel specialist agent (e.g. a Google Ads analyst or Meta Ads analyst that reads the dashboard + live platform/web-analytics data and returns a scored read), dispatch it. Otherwise do the channel-specific dig inline in this step. This skill orchestrates + writes the doc; a specialist (when available) does the channel-specific dig. Add specialists per channel over time (the compounding move).

## Step 3 — Build the insights

Work the framework relevant to the domain (for paid search/shopping, the 10-category audit framework from Step 2: Spend Health, Conversion Performance, Traffic Quality, Impression Share, Bidding, Ad Quality, Account Structure, Negatives, Vendor Activity, Business Context). Keep to the **highest-leverage findings** — a tight prioritized read beats an exhaustive dump.

Each recommendation is scored on three axes (the Compound Engineering / automation ladder):

- **Impact** Low / Medium / High
- **Effort** Very Low (<5min) / Low (<15min) / Medium (<1h) / High (>1h)
- **Ownership / Automation Ladder** — who acts: **you** (strategic call) · **Copilot w/ approval** (executes with sign-off) · **Fully automated** (autonomous, safe) · **Vendor** (e.g. your ad vendor executes). Adapt the rung labels to the engagement.
- **Why** — reasoning tied to the data + the success line, not the generic rule.

### RICE Eval mode — scoring an existing opportunity list

Use this mode instead of (or alongside) the Impact/Effort/Ownership ladder above when the input is already a **list of discrete opportunities** — pulled from meeting minutes, a client's history in your docs/CRM store, a backlog, or a brainstorm — rather than insights being derived fresh from one data pull. Trigger phrases: "RICE this", "score these opportunities", "rank/prioritize the list", "which of these should we do first".

1. Score each opportunity on the four RICE axes: **Reach** (customers/orders affected per period), **Impact** (0.25/0.5/1/1.5/2/2.5/3), **Confidence** (% — has it already shown a result in the data, or is it speculative), **Effort** (person-weeks). `Score = (Reach × Impact × Confidence) / Effort`.
2. Ground each axis in the source where a number exists (a stated result, a segment size, a stated cost). Flag any axis that is an estimate rather than a sourced figure with ⚠️ INFERENCE, per the stage contract's quantitative-claim rule — RICE inputs are almost always a mix of sourced and estimated, and the table should say which is which.
3. Present as a single table sorted by score descending. Call out any item that scores high mainly because of trivial effort (a validation call, a go/no-go gate) rather than because it's a large lever, so it isn't misread as the biggest opportunity.
4. If multiple tracks are mixed (e.g. the client's own growth vs. a spun-off venture idea that emerged from the engagement), keep them in one sorted table with a track column rather than splitting into separate tables — the decision-maker is choosing a shortlist across all of them at once.

## Step 4 — Write the deliverable doc

Write a dated markdown doc (ce-plan-style — a durable artifact, not just chat):

- **Location:** use the audit's resolved artifact profile and stable run ID. Project-local: `CM Artifacts/<project-slug>-<run-id>-<YYYY-MM-DD>-analysis.md`. Shared Drive: `Analysis — <Channel> — <Client Display Name> — <YYYY-MM-DD>.docx`.
- **Structure:**
  1. **Header** — account/scope, period, success line (verbatim from the Client Context doc, with its shape and set-on date), sources (sheet IDs, SOPs, meeting docs), prepared-by + date.
  2. **Bottom line** — 2–3 sentences: healthy vs the success line? trending which way? Judge it in the line's own shape: against the bands and sustained-signal window for metric bands, or against the agreed outcome and its guardrails for an agreed outcome. Under an agreed outcome, report a ruled-out metric only as an observation, never as the verdict.
  3. **What's working** — 2–4 points, each with the number + why.
  4. **What's not** — 2–4 points, each with number + root cause + cost of inaction.
  5. **What to change** — scored table (Impact / Effort / Ownership / Why), or the RICE-mode table (Reach / Impact / Confidence / Effort / Score) when scoring an existing opportunity list — the two aren't mutually exclusive; RICE mode adds a "Scored Opportunity Backlog" subsection rather than replacing this one.
  6. **Watch-outs / data caveats** — provisional numbers, gates (e.g. landing-page-audit before any pause), tracking discrepancies, anything unverified.
  7. **Open Items** (contract Step 6) — every unresolved gap, each with all three flags. Tag a material "what are we building" question (the deliverable, direction or target is not settled, and the plan would differ with the answer) `Scope-defining: yes`, even when it is not blocking: the analysis can still finish, and `/cm-plan`'s Scope gate settles it. Carry forward every open scope-defining and outside-owned item from the audit's Open Items, still open and with the same wording, so the plan's Scope gate sees it.
- Render numbers cleanly (resolve IDs to names; show CoS as % with its ROAS twin). State the **framing** (internal "we found + fixed" prep vs client-facing — paid-vendor analysis is internal, never blame the vendor).

Confirm the doc path in chat and render the bottom line + the "what to change" table inline so the user can act without opening the file.

## Step 5 — Hand off

The doc is the input to `/cm-plan`. Surface the single highest-leverage recommendation as the suggested next move, and emit the contract Step 4 handoff block. Its `First step` follows the contract: this stage's resume command when a blocking item this stage can close remains; otherwise `/cm-plan`, with any scope-defining open items named in the command (`` `/cm-plan "<doc title or path>" — scope items open: OI-2` ``) and any outside-owned blocking items listed under `Waiting on outside party`.

## Resume Mode (closing a prior analysis's open items)

Recognize it when the invocation names a prior analysis doc, says "resume open items", or is the literal `` `/cm-analyze — resume open items: "<doc title>"` `` a handoff emitted. Then, as in `/cm-audit` Step 5:

1. Read that doc's `## Open Items` in full; that is the scope, not a fresh Step 1–3 pass.
2. For each item this stage can close (contract Step 6), do only what its `Closes when` needs: pull the one missing number, reconcile the one discrepancy, re-read the one live value. Leave scope-defining and outside-owned items open; resume cannot close them.
3. Write a new dated analysis (same profile, same run ID) whose Open Items mark each closed item `closed (<date>, <one-line resolution>)`, carry the rest forward, and add any new ones. Revise only the findings and "What to change" rows the closed items touched. Never edit the prior dated doc in place.
4. Hand off per Step 5.

## Close — session-wrap offer (R10)

If this session settled a durable marketing decision, produced a CM artifact the user reworked before approving, or surfaced a methodology learning worth carrying forward, offer `/cm-session-review` as the wrap step: "This session settled something worth capturing — run `/cm-session-review` to mine the learnings and close the CM loop."

## Self-update directive

Compound Marketing compounds: when this run surfaces a reusable framework, a new channel specialist worth building, or a scoring rubric tweak, update this file (or propose the new specialist agent) before finishing — don't let the learning evaporate. As `/cm-audit`, `/cm-plan`, `/cm-review`, `/cm-agent-plan`, and `/cm-execute` come online, keep the hand-off pointers here accurate.
