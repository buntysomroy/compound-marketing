---
name: cm-review
description: "Use when you say '/cm-review', 'review the marketing plan', 'adversarial review', 'stress-test the plan', 'check the plan before we execute', 'is this plan solid', 'pressure-test this plan', or after /cm-plan produces a plan doc. Compound Marketing — the REVIEW stage (Stage 4). Adversarial multi-lens review of an insights doc + marketing plan before execution. Dispatches 4 parallel lens agents (evidence, measurement, ownership, brand/client) and synthesizes findings."
---

# /cm-review — Compound Marketing: Review stage

> **Where this sits.**
> `/cm-audit` (Stage 1) → `/cm-analyze` (Stage 2) → `/cm-plan` (Stage 3) → **`/cm-review` (this)** → `/cm-agent-plan` (Stage 5a) → `/cm-execute` (Stage 5b).
>
> **Stage contract (read FIRST, every run):** `reference/protocol-cm-stage-contract.md` — the six contract steps (decisions recall, findings confirmation, quantitative-claim rule, handoff block, decision-time logging, open items) are mandatory for this stage. This skill is the thin driver; do not improvise contract mechanics from memory.
>
> Full pipeline reference: `reference/sop-cm-pipeline.md`

This is the **review stage** — adversarially probe the plan before any execution resource is committed. Four independent lenses each review the same artifact for a different failure mode. Findings fold back into the plan or become Open questions for you. Nothing proceeds to Stage 5 without an approval gate here.

The 4 lens agents (`cm-lens-*`) are `/cm-review`'s lenses — generalized to be channel-agnostic and work on any CM analysis or plan artifact. (Single-problem work routes through `/cm-plan` single-problem mode → here.)

## Step 1 — Read the inputs

**Required inputs:**

1. **The plan artifact** — the Stage 3 plan from the resolved workspace and run.
2. **The insights artifact** — the Stage 2 analysis from that same workspace and run.

Read both artifacts fully. Then compose a single merged artifact block combining the key sections (Plan status line, Success line, Action plan table, Budget impact, What this plan doesn't address) from the plan artifact with the "What to change" table, Watch-outs and `## Open Items` from the insights artifact.

Before dispatching the lenses, run the Scope gate check yourself (contract Step 6 › The Scope gate): read the plan's `Plan status:` line, the insights artifact's Open Items and the decision log. If the plan reads `unconditional` while a scope-defining item (or an unclassified one that is scope-defining by the contract's definition) is neither resolved nor covered by a logged, approved assumption, record that as a P0 finding now; the lenses do not see the decision log and cannot raise it.

## Step 2 — Dispatch all 4 lens agents IN PARALLEL

**CRITICAL: embed the FULL merged artifact text inline in each agent prompt between `<ARTIFACT>` and `</ARTIFACT>` markers.** Never pass only the file path — the agents are hard-gated to refuse a path-only task (they learned from the single-problem flow's first dogfood run where a path-only dispatch produced hallucinated reviews).

Dispatch these 4 agents simultaneously in a single message with 4 Agent tool calls:

1. **`cm-lens-evidence`** — Are all claims grounded in cited numbers from the actual account data? Does the plan's projected impact have a data basis?
2. **`cm-lens-measurement`** — Does every action have a named success signal with a measurable threshold and an observable source? Anything without "we'll see X metric move to Y in Z days" is flagged.
3. **`cm-lens-ownership`** — Is every action's owner accurate? Does the assigned owner (You / Copilot / Vendor / Auto) actually have the authority and access to execute it?
4. **`cm-lens-brand-client`** — Are there positioning conflicts, channel cannibalization risks, or client-framing issues? Is any client-facing language not ready to send?

Each agent returns a JSON array of findings: `[{"claim": "...", "verdict": "...", "severity": "P0|P1|P2|P3", "confidence": 0-100, "fix": "..."}]`.

## Step 3 — Synthesize findings

After all 4 agents return:

1. **Triage by severity:**
   - **P0** — plan is not executable as written; must be fixed before Stage 5. Always P0: the Scope gate finding from Step 1.
   - **P1** — significant issue; strongly recommend fixing; can proceed with explicit acknowledgment
   - **P2** — notable gap or risk; surface as Open question for you
   - **P3** — minor / informational; include in watch-outs

2. **De-duplicate** findings that multiple lenses raised (common: measurement and evidence both flag an ungrounded projection).

3. **Fill the Lens Review Summary block** (to be appended to the plan doc):

```markdown
## Lens Review Summary — <date>

| Finding | Lens        | Severity | Verdict     | Fix                                            |
| ------- | ----------- | -------- | ----------- | ---------------------------------------------- |
| ...     | Evidence    | P1       | unsupported | Cite the specific campaign data, not aggregate |
| ...     | Measurement | P0       | missing     | Add success signal to Action #3                |

### Confirmed P0/P1 fixes applied

- [list of changes made to the plan doc]

### Open questions for you

- [P1/P2 items that need a human decision rather than a mechanical fix]
```

Apply confirmed fixes directly to the plan. In project-local mode, also write `<project-slug>-<run-id>-<YYYY-MM-DD>-review.md` identifying the exact reviewed plan revision and preserving findings, dispositions, and Open Items. In shared-Drive mode, append the Lens Review Summary to the Plan `.docx`. List unresolved items as Open Items under the stage contract; a later plan revision is not reviewed automatically.

## Step 4 — Approval gate

Present the synthesis inline. Then:

- If there are **P0 findings**: do NOT offer to proceed. Show the blocking issues and offer to fix them now.
- If P1/P2 only: offer to proceed via `AskUserQuestion`:
  - **Proceed to /cm-agent-plan** — plan looks good enough; take it to execution mapping (Compile)
  - **Fix open questions first** — address the P1/P2 items before Stage 5
  - **Cancel** — plan needs a full rethink; go back to Stage 3

Never proceed to Stage 5 without an explicit Approve response.

## Close — session-wrap offer (R10)

If this session settled a durable marketing decision, produced a CM artifact the user reworked before approving, or surfaced a methodology learning worth carrying forward, offer `/cm-session-review` as the wrap step: "This session settled something worth capturing — run `/cm-session-review` to mine the learnings and close the CM loop."

## Self-update directive

When this run catches a finding class the lenses missed (e.g., a spend-cap miscalculation, a missing pre-flight step), note it here as a future lens improvement. The review stage compounds: each run improves the review criteria.
