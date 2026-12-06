# Compound Marketing

A staged, **report-at-each-gate** marketing workflow — the marketing adaptation of Compound Engineering. Each stage produces a reviewable artifact and stops at an approval gate before the next stage runs, so you always validate the work before it compounds.

```
audit → analyze → plan → review → agent-plan (compile) → execute (run)
```

Internal artifacts can use either of two deterministic profiles: an agent-native, project-local flat `CM Artifacts` directory (Markdown stages, stable cross-date run IDs, CSV decision log), or the existing flat shared-Drive `Compound Marketing` folder (`.docx` fallback). A cycle resolves one profile once and never silently splits across both.

## Front door

`/cm` — symptom intake, decisions recall, and an artifact check across your engagement docs, then a one-line recommendation for which stage to enter (with an alternative and a direct-bypass option). Run this before any numbered stage when you're not sure where to start; direct invocation of a stage skill is always still available.

## Pipeline

| Stage | Skill | What it does |
| --- | --- | --- |
| Audit | `/cm-audit` | Gather the real current state — pull the actual numbers from your analytics/dashboard/ad-platform sources and ground in your channel SOPs + account context. No analysis yet, just verified state. |
| Analyze | `/cm-analyze` | Turn audited state into scored insights — what's working, what's not, what to change and why. |
| Plan | `/cm-plan` | Sequence a marketing plan from an analysis (full-account mode) **or** from a single problem + evidence (single-problem mode). |
| Review | `/cm-review` | Adversarial multi-lens review of any plan/analysis doc — four independent lenses (evidence, measurement, ownership, brand/client) inline-quote the artifact and challenge it before it ships. |
| Agent-Plan | `/cm-agent-plan` | Compile an approved plan into validated Action Cards + a gated Execution Manifest. Never executes. |
| Execute | `/cm-execute` | Run an already-approved Execution Manifest, card by card, with Effect Probes and receipts — works like `ce-work`: resumable, in this session or a fresh one. |

Plus supporting skills:

- `/cm-experiment` — design and track a marketing experiment against the execution owner-map.
- `/cm-creative-loop` — produce creative one asset at a time: discovery, brief, draft, pre-check, owner approval, pre-registration, staged ship, read-back and a verdict whose constraint line feeds the next brief. Generic driver plus one adapter per asset type (Performance Max images first).
- `/cm-compound` — capture a solved marketing problem or durable decision so the next run inherits it.
- `/cm-analytics-audit` — deep analytics/measurement audit (web analytics + ad-platform data quality).
- `/cm-handoff` — the single owner of handoff format across workspaces: a pastable block whose first line is a skill invocation and whose payload points to the authoritative artifact workspace. Mode A routes to an artifact with the owning CE/CM skill; Mode B falls back to `/ce-handoff`; Mode C is the CM stage-completion block. Never a bare tracker pointer, never restated conclusions.
- `/cm-sound-like-me` — voice gate: match any outward email/Slack message to your per-user voice profile (read from your connected `Compound Marketing` Drive folder) before it's shown or sent. Draft-only, never sends.
- `/cm-build-voice` — set up or update your per-user voice profile for `/cm-sound-like-me`: samples your writing (existing profile, pasted samples, or a connected source), interviews for hard rules, and writes the profile to your connected `Compound Marketing` Drive folder.

## Stage contract

Every stage skill above (plus `/cm` and `/cm-handoff`) binds to one shared behavioral contract — `reference/protocol-cm-stage-contract.md` — so decisions recall, findings confirmation with denominator/coverage, a handoff block, and decision-time logging fire consistently on every run instead of depending on any one skill remembering to do it.

## Agents

Bundled review + recall agents the skills dispatch:

- `cm-learnings-researcher` — recalls prior marketing learnings from the resolved project-local or shared-Drive workspace before a run, so a new audit/analysis/plan inherits past decisions and evidence gaps.
- `cm-lens-evidence` — challenges every quantitative claim (full pull vs sample? does the math hold?).
- `cm-lens-measurement` — every recommended action must name a success signal and where it's observed.
- `cm-lens-ownership` — every execution step must have an owner who can actually do it (resolved against the owner-map).
- `cm-lens-brand-client` — catches positioning conflicts, channel cannibalization, and not-client-ready framing.

## Reference

The methodology docs the skills point to live in `reference/`:

- `protocol-compound-marketing.md` — the north-star vision.
- `sop-cm-pipeline.md` — stage order, artifact naming, and the report-at-each-gate discipline.
- `protocol-cm-stage-contract.md` — the shared per-stage behavioral contract (recall, findings confirmation, quantitative-claim rule, handoff block, decision-time logging, open items with the plan's Scope gate).
- `sop-cm-experiment.md` — experiment design + tracking.
- `protocol-cm-creative-adapter.md` — the six-slot adapter contract `/cm-creative-loop` runs against; `adapter-pmax-image.md` is the first adapter.
- `sop-cm-creative-discovery.md` — the creative discovery method (one-question-per-turn owner interview, gut-check, reference-and-beat, brand-and-source kit).
- `sop-cm-execution-owner-map.md` — the channel→owner map (a fillable template; a Red Pine example mapping is included as an appendix).

## Install

```
/plugin marketplace add buntysomroy/compound-marketing
/plugin install compound-marketing@compound-marketing
```

Or run `/plugin` for the interactive menu, add the `buntysomroy/compound-marketing` marketplace, and install from the list.

## Notes

- **Channel-agnostic.** The skills were authored in the Red Pine Digital agency workspace and generalized for any workspace — data-source references (spreadsheet/analytics/ad-platform tools) are examples; the pipeline runs against whatever tools and data sources your workspace has. Concrete Red Pine setups, where kept, are labelled as optional reference examples.
- **This plugin is now the primary CM surface (updated 2026-09-12).** RPD's own local `.claude/skills/cm-*` copies were deleted 2026-09-05 (#3770) — `compound-marketing@0.8.0`+ is the only CM surface, including inside RPD itself. Edit skills/reference docs directly in this repo; there is no separate upstream to re-publish from for the `cm-*` pipeline skills. (The publish SOP referenced below predates that migration and is kept for historical context / for any future skill that does start life RPD-local.)
- **Roadmap.** A future version folds in a *thinking layer* — a doctrine + judgment substrate that lets the pipeline reason toward your priorities and frameworks before the voice gate applies tone. Ships as part of this same plugin.
