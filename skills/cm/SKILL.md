---
name: cm
description: >-
  Use when the user says '/cm', "what should we do about this client's marketing", "need a marketing plan", "audit their ads", "analyze this client", "check the marketing", "which lever should we pull", "marketing strategy for this client", "offer decision", "which channel should we focus on", or any client-marketing question where you're not sure which entry stage to start from. /cm is the FRONT DOOR for Compound Marketing — performs symptom intake, runs decisions recall, checks for existing engagement artifacts, and recommends the right entry stage (cm-audit / cm-analyze / cm-plan / cm-review / cm-agent-plan / cm-execute / cm-analytics-audit / cm-experiment / cm-creative-loop) with a one-line reason, confirms with the user, then routes. Run this BEFORE any ce-* skill for client-marketing work.
---

# /cm — Compound Marketing: Front-Door Dispatcher

> **Where this sits.** This is the **front door** for the entire CM suite. Run it BEFORE any ce-\* skill for client-marketing work. It performs symptom intake, runs decisions recall, checks for existing engagement artifacts, and recommends the right entry stage.
>
> **Stage contract (read FIRST, every run):** `reference/protocol-cm-stage-contract.md` — the six contract steps (decisions recall, findings confirmation, quantitative-claim rule, handoff block, decision-time logging, open items) are mandatory for every cm-\* stage. This dispatcher runs Step 1 (recall) once and passes results down so the routed stage doesn't re-dispatch.
>
> Pipeline reference: `reference/sop-cm-pipeline.md`.

This skill **only routes**. It does not perform stage work. The stage skills do the work; this skill gets you to the right one.

## Step 0 — Load Contract + Run Recall Once

1. Load the stage contract (`reference/protocol-cm-stage-contract.md`).
2. Dispatch `cm-learnings-researcher` with the work-context block (Client slug + display name / Stage: "intake" / Channels-topics from the symptom).
3. List the returned carry-forward items visibly in chat (per contract Step 1 output shape).
4. **Pass results down** — note in the handoff to the routed stage that recall was already run; the stage should not re-dispatch the researcher.

## Step 1 — Intake: Classify the Signal Source

Identify how the symptom arose. Classify into one of:

| Signal source           | Example                                                |
| ----------------------- | ------------------------------------------------------- |
| Slack message or report | "The client asked about lead quality in Slack/Discord" |
| Report or metric change | "Google Ads ROAS dropped 20% this week"                |
| Commitment              | "We decided to test lighting as the seasonal lever"    |
| Prior artifact          | Pasted handoff block from a prior session              |
| Vague symptom           | "What should we do about this client's marketing?"     |

Trace how the symptom arose — what triggered it, what data or conversation led to it. This is the provenance trace (R1).

## Step 2 — Artifact Check

Resolve the engagement's artifact workspace profile per `reference/sop-cm-pipeline.md`, then search only that authoritative workspace. In project-local mode, list the flat `CM Artifacts` directory and group by `project_slug` + stable `run_id`; in shared-Drive mode, list the canonical `Compound Marketing` folder and filter by client display name. If both contain plausible continuations, stop and ask which is authoritative rather than merging them.

List what exists:

- project-local `audit.md`, or shared-Drive `Audit —` doc → Stage 1 complete
- project-local `analysis.md`, or shared-Drive `Analysis —` doc → Stage 2 complete
- project-local `plan.md`, or shared-Drive `Plan —` doc → Stage 3 complete
- project-local `review.md`, or a shared-Drive `Lens Review Summary` appended to plan → Stage 4 complete
- project-local `execution-manifest.md`, or shared-Drive `Execution Manifest —` / `Execution Tracker —` → Stage 5a (`cm-agent-plan`) complete, Stage 5b (`cm-execute`) in progress or complete
- project-local `learning-*.md`, or shared-Drive `Learning —` docs → prior learnings exist (already surfaced in Step 0)
- project-local `experiment.md`, or shared-Drive `Experiment —` doc → a measured test ran or is running
- project-local `creative-iteration-<NN>.md` or `creative-asset-ledger.md` → a creative loop is running; resume the open iteration with `/cm-creative-loop`
- `Client Context —` doc → the channel's success line is already discovered/persisted; no need to route through `/cm-channel-discovery`

Mark completed stages. Route past them rather than re-running (R3).

## Step 3 — Recommend Entry Stage

Use the intent→stage table to recommend ONE entry stage with a one-line reason:

| Intent / symptom                                                    | Recommended entry                     |
| ------------------------------------------------------------------- | ------------------------------------- |
| "What's happening with their marketing" / no prior artifacts        | `/cm-audit` (Stage 1)                 |
| "What's working / what should we change" / audit doc exists         | `/cm-analyze` (Stage 2)               |
| "Score/rank/prioritize these opportunities" / "RICE this" / a list of opportunities already surfaced (meeting history, backlog) | `/cm-analyze` (Stage 2, RICE Eval mode) |
| "Build a marketing plan" / "fix this problem" / analysis doc exists | `/cm-plan` (Stage 3)                  |
| "Review / pressure-test this plan" / plan doc exists                | `/cm-review` (Stage 4)                |
| "Make the changes / execute the plan" / approved plan exists, no manifest yet | `/cm-agent-plan` (Stage 5a) |
| "Run/resume the approved manifest" / an Execution Manifest already exists    | `/cm-execute` (Stage 5b — direct invocation, works standalone even in a fresh session) |
| "Tracking is broken / conversions look off"                         | `/cm-analytics-audit` (diagnostic)    |
| "Test this before we roll it out" / plan action is a measured test  | `/cm-experiment` (companion)          |
| "Produce a creative asset" / "make the next ad image or headline and read it back" / plan action of type "produce creative" / a creative-iteration artifact to resume | `/cm-creative-loop` (companion) |
| "Capture this learning / mark this decision"                        | `/cm-compound` (no dispatcher needed) |
| "What's our target CAC/ROAS/CPL for this channel" / "record the success line we agreed" (metric or not) / no `Client Context` doc yet / cm-audit blocked on the success line | `/cm-channel-discovery` (no dispatcher needed) |
| "Pause/hand off this cm session" / "what's the state of this cm run" / session ending or forking mid-stage | `/cm-handoff` (no dispatcher needed) |
| "Set up/update my voice profile" / "seed my voice from these samples" | `/cm-build-voice` (no dispatcher needed) |
| Drafting/revising any outward client message — "sound like me" / "gate this draft" | `/cm-sound-like-me` (no dispatcher needed) |
| "Wrap the marketing session / what did we learn"                    | `/cm-session-review` (session-wrap trigger) |

**Never route silently on a coin-flip.** If the intent is ambiguous between two stages, ask one outcome-framed question (e.g., "Do you want to understand what's happening first (audit), or do you already have data and want to know what to change (analyze)?"). Then recommend.

Present the recommendation via AskUserQuestion (or equivalent):

- **Recommended option:** the stage you identified, with a one-line reason and the artifact(s) you'll build on (if any).
- **Alternative:** the next-most-likely stage, with a one-line reason.
- **Direct bypass:** "Skip dispatcher — I know which stage to start from" (routes to direct `/cm-<stage>` invocation).

## Step 4 — Announce and Route

After the user confirms:

1. Announce one line: "Routing to `/cm-<stage>` — <one-line reason>."
2. Invoke the stage via the Skill tool.
3. Pass the recall results from Step 0 in the invocation context so the stage doesn't re-dispatch the researcher.

## Handoff

If the dispatcher run produces no stage invocation (e.g., the user just wanted to check what artifacts exist), emit a handoff block per contract Step 4 summarizing what was found and the next action.

## Self-Update Directive

If a routing call was wrong (the user corrected the recommendation, or the routed stage immediately re-ran recall because the dispatcher's results were stale), tighten the intent→stage table's trigger phrases. The goal: the audit's verbatim confusion cases ("or maybe /cm-audit then /cm-analyze before /cm-plan") route correctly on the first try.
