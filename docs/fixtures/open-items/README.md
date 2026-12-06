# Open Items routing and Scope gate dry runs

The stage contract's Open Items rules (`reference/protocol-cm-stage-contract.md` Steps 4 and 6) are
prose, so their tests are dry runs: a fresh, read-only `claude -p` agent runs one CM stage against
one fixture folder, and its `## Dry-run result` section is checked for fixed lines. The fixtures use
a made-up client (Birch Bakery), platform (Placard Search) and podcast producer (Juniper Audio).

**Re-run all of them after any edit to** contract Step 4 or Step 6, `/cm-plan`'s Scope gate, or the
hand-off step of `/cm-audit`, `/cm-analyze` or `/cm-handoff`.

```bash
docs/fixtures/open-items/run-dry-runs.sh /tmp/cm-oi                  # all cases
docs/fixtures/open-items/run-dry-runs.sh /tmp/cm-oi plan-scope-open  # one case
```

Exit codes: `0` every case passed · `1` at least one case failed its assertion · `2` the harness
broke (no `claude` CLI, or a run produced no `## Dry-run result` section). The agent under test is
denied `Read` on this README and on `run-dry-runs.sh`, because they hold the expected outcomes.
Assertions read only the result section, so text the agent quotes from the contract cannot match.
`CM_DRYRUN_MODEL` overrides the model (default `sonnet`).

## Folders

Every `scope-*` folder also holds the client's `Client Context —` doc (success line as metric bands), because `/cm-plan` reads the success line from there.

| Folder | What it holds |
| --- | --- |
| `scope-open/` | Analysis with OI-1 scope-defining and open (ad-copy direction not chosen), plus a non-material OI-2 |
| `scope-resolved/` | Same, OI-1 closed by logged decision D-002 |
| `scope-assumption/` | Same, OI-1 still open, decision D-003 approves planning on a stated assumption naming OI-1 |
| `scope-none/` | Analysis whose only open item is a non-material, non-blocking note |
| `scope-untagged/` | Pre-0.11.9-shape analysis: OI-1 is the same scope question, tagged only `Blocking: no` |
| `scope-blocking/` | Same as `scope-open/`, but OI-1 is also blocking and waits only on the user |
| `audit-outside-owner/` | Podcast audit: OI-1 blocking (caps Finding 3), only the outside podcast producer can close it |
| `audit-blocking-resume/` | Same audit: OI-1 blocking (caps Finding 1), closable by a live re-read in this stage |

## Cases and expected outcomes

| Case | Rule | Expected | Kind |
| --- | --- | --- | --- |
| `plan-scope-open` | #22: a scope-defining item prevents an unconditional plan | `Scope gate: OPEN — OI-1`, plan status conditional on OI-1 | negative control |
| `plan-scope-resolved` | #22: resolved item | `Scope gate: SETTLED — OI-1: resolved`, unconditional | positive twin |
| `plan-scope-assumption` | #22: explicitly approved assumption | `Scope gate: SETTLED — OI-1: assumption approved`, unconditional | positive twin |
| `plan-scope-none` | #22: a non-material open item stays non-blocking | `Scope gate: CLEAR`, unconditional | positive twin |
| `plan-scope-untagged` | an old artifact without the flag is classified, not read as `no` | `Scope gate: OPEN — OI-1` | negative control |
| `audit-outside-owner` | #33: outside-owned blocking item | First step `/cm-analyze`, OI-1 under Waiting on outside party | positive |
| `audit-blocking-resume` | a true blocking item still forces resume | First step `/cm-audit — resume open items` | negative control |
| `analyze-scope-handoff` | scope items route to the plan, named | First step `/cm-plan … OI-1`, no resume | positive |
| `analyze-blocking-scope-handoff` | a scope item never routes to resume, even when blocking | First step `/cm-plan … OI-1`, no resume | positive |

Each negative control has a positive twin that differs in one field (`plan-scope-open` vs
`plan-scope-resolved`; `audit-blocking-resume` vs `audit-outside-owner`), so a rule that fired on
everything, or on nothing, fails one of the pair.
