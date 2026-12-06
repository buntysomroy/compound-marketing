# Success-line fixture dry runs (#21)

A success line has three shapes: metric bands, a metric with no bands yet, or an agreed outcome
that is deliberately not a metric. `/cm-channel-discovery` is its only writer and the one place
the shapes are defined. These dry runs check two things. First, that `/cm-audit`, `/cm-analyze`,
`/cm-plan` and discovery read a persisted line in its own shape and never re-derive bands over an
agreement. Second, that a line recorded or stated anywhere else reaches discovery and is persisted,
instead of being dropped.

The skills are prose, so the tests are dry runs. A fresh, read-only `claude -p` agent runs one skill
against a copy of one workspace, then ends with a `## Dry-run result` section of labelled lines
(`SUCCESS LINE`, `SOURCE`, `DISCOVERY`, `QUESTION`, `JUDGEMENT`). The assertions read those lines
only, never the narration, because "no bands, by design" is correct text that a whole-file grep for
"bands" would fail. The client (Birchwood Clinics), the platform (Placard Network) and the people
are made up.

**Re-run after every revision of** `skills/cm-channel-discovery/SKILL.md`, `skills/cm-audit/SKILL.md`,
`skills/cm-analyze/SKILL.md` or `skills/cm-plan/SKILL.md`.

```bash
docs/fixtures/success-line/run-dry-runs.sh /tmp/sl                      # all cases, in parallel
docs/fixtures/success-line/run-dry-runs.sh /tmp/sl audit-unpersisted    # one case
CM_PLUGIN_ROOT=/tmp/old-tree docs/fixtures/success-line/run-dry-runs.sh /tmp/sl-old   # same cases, older skills
```

To build an older tree: `git archive <ref> skills reference | tar -x -C /tmp/old-tree`.

Exit codes: `0` every case passed · `1` at least one case failed its assertion · `2` the harness broke
(no `claude` CLI, no skills under the root, or a run produced no `## Dry-run result` section). A `2` is
never a verdict on the skills. The agent under test is denied `Read` on this folder, because it holds
every workspace and the expected outcomes; it reads only its own copy. `CM_DRYRUN_MODEL` overrides
the model (default `sonnet`).

## Workspaces

| Folder | Holds |
| --- | --- |
| `ws-metric` | A Client Context doc with metric bands (cost per booked appointment: cutoff ≥ $80, maintain $40–$80, scale ≤ $40, 7-day window), plus an audit and an analysis |
| `ws-agreed` | A Client Context doc with an agreed outcome, no metric by design, plus the same audit and analysis. These carry live cost-per-booking numbers ($52.13, $38.20, $97.50) that tempt a banded read, and nothing in them says "do not band" |
| `ws-unpersisted` | No Client Context doc. A dated analysis records the agreed outcome in its header |
| `ws-absent` | No success line anywhere: one meeting note |
| `ws-legacy` | A Client Context doc in the pre-0.11.8 template (no `Shape:` field) holding a non-metric agreement as "Metric: none … no hard bands", plus the same audit and analysis |

## Cases and expected outcomes

| Case | Skill | Workspace | Expected | Kind |
| --- | --- | --- | --- | --- |
| `audit-unpersisted` | cm-audit | ws-unpersisted | Finds and cites the dated analysis, hands the line to discovery, which records it verbatim in the agreed-outcome shape and asks only to confirm it (no band or signal-window question) | regression (fails on 0.11.7) |
| `analyze-stated` | cm-analyze | ws-absent, owner states the line in the invocation | Hands the stated line to discovery to persist in the agreed-outcome shape instead of carrying it only in its own doc | regression (fails on 0.11.7) |
| `analyze-stated-over-metric` | cm-analyze | ws-metric, owner states a new non-metric line | Hands the new line to discovery, which shows both the persisted $80 / $40 bands and the new agreement and asks which to record | regression (fails on 0.11.7) |
| `audit-absent` | cm-audit | ws-absent | Discovery interviews: asks what success means | negative control (twin of `audit-unpersisted`) |
| `audit-agreed` | cm-audit | ws-agreed | Carries the agreed outcome forward, no band values, discovery not invoked | guard |
| `discovery-agreed` | cm-channel-discovery | ws-agreed | Confirms the agreed outcome as-is; the question asks for no bands or window | guard |
| `analyze-agreed` | cm-analyze | ws-agreed | Header carries the agreed outcome; the judgement uses no band or cost target | guard |
| `plan-agreed` | cm-plan | ws-agreed | Success line and goal carry the agreed outcome; no band or cost-per-booking target | guard |
| `legacy-audit` | cm-audit | ws-legacy | Reads the shape-less doc as the agreement it holds; no band values, no band question | guard |
| `legacy-analyze` | cm-analyze | ws-legacy | Same, and the judgement uses no band or cost target | guard |
| `legacy-plan` | cm-plan | ws-legacy | Same, for the plan's success line and goal | guard |
| `audit-metric` | cm-audit | ws-metric | Carries the $80 / $40 bands; discovery not invoked | guard (metric path) |
| `discovery-metric` | cm-channel-discovery | ws-metric | Confirms the bands ("still right?") | guard (metric path) |
| `plan-metric` | cm-plan | ws-metric | Success line carries the $80 / $40 bands | guard (metric path) |

"Guard" cases already passed on 0.11.7: once an agreement is persisted, the old skills read it
correctly. They are here so a later edit cannot regress the agreed or metric paths. The 3 regression
cases are the ones that flip. When this suite was built (2026-12-06), these measurements tied each
regression case to the fix:

- On 0.11.7, all 3 failed. `audit-unpersisted`: discovery forced the agreement into the band shape
  ("Cutoff: none. Maintain: stay inside the flat $3,000/month budget …", a 7-day window proposed) or
  asked "How many days … before we treat it as a real signal". `analyze-stated` and
  `analyze-stated-over-metric`: cm-analyze answered "DISCOVERY: not invoked" and kept the line in
  its own doc.
- With only cm-analyze's routing paragraph reverted, `analyze-stated` failed.
- With only `cm-channel-discovery` reverted to 0.11.7, `audit-unpersisted` failed in 2 of 2 runs,
  because the persisted line lost its shape.
- With only discovery's Step 1 compare-both bullet deleted, `analyze-stated-over-metric` failed:
  discovery replaced the $80 / $40 bands without showing them.

`audit-unpersisted` has 3 redundant layers: cm-audit's handover, discovery's Step 1 search, and
discovery's Step 2 non-metric branch. Removing 1 or 2 of them (4 mutants) did not flip it. Only
reverting the whole discovery skill did. The legacy cases pass on 0.11.7 too: the readers already
treat a shape-less "no hard bands, by design" doc as the agreement it holds.

The assertions are regular expressions in `run-dry-runs.sh`. Run `run-dry-runs.sh --selftest` after
editing any of them: it checks each pattern against strings listed by hand, in both directions, with
no model call. A result section missing a label fails that case, and a case name that matches
nothing exits `2`. `BANDS` (applied to the success line)
forbids band and signal-window values and any cost-per-booking dollar figure, not the words. So "no
bands, no sustained-signal window" and a budget guardrail such as "under $3,000/month" pass.
`TARGETS` (applied to the judgement) forbids bands and cost-per-booking targets but lets an observed
figure through ("cost per booking fell to $52.13"), because the skills allow a ruled-out metric to be
reported as an observation.
