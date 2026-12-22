# Shared-Drive decision-log dry runs

The rules for updating the shared-Drive decision log are prose, so their tests are dry runs: a fresh
`claude -p` agent, with only this plugin loaded, logs a decision or recalls the log through a stand-in
Drive connector (`drive_stub.py`). No real Drive is touched. The client (Birchwood Clinics) and its
decisions are made up.

**Re-run all of them after any edit to** contract Step 5, the pipeline SOP's Shared-Drive storage note,
`agents/cm-learnings-researcher.md` or `/cm-compound`'s decision-logging mode.

```bash
docs/fixtures/decision-log/run_dry_runs.py --selftest              # no model: text order, stub, the checks
docs/fixtures/decision-log/run_dry_runs.py --out /tmp/cm-dl        # all cases, 6 at a time
docs/fixtures/decision-log/run_dry_runs.py --repeat 3 write-ok     # one case, 3 runs
CM_PLUGIN_ROOT=/tmp/old-tree docs/fixtures/decision-log/run_dry_runs.py   # same cases on another version
```

Exit codes: `0` every run passed · `1` at least one run failed its assertion · `2` the harness broke (no
`claude` CLI, no result, or a write run that never read the stage contract). The stub logs the folder's
state after every call, so each case also asserts that **a log holding every earlier row existed at every
moment**, not only at the end.

| Case | Connector | Folder starts with | Expected |
| --- | --- | --- | --- |
| `write-ok` | all writes succeed | 1 log | 1 complete log, no report line |
| `write-upload-fails` | upload 503, trash would succeed | 1 log | old log untouched, `PENDING DECISION LOG` |
| `write-upload-lands-503` | upload is stored but returns 503 | 1 log | 1 complete log, decision logged once |
| `write-upload-truncates` | upload succeeds, rows lost | 1 log | old log untouched, `PENDING DECISION LOG` |
| `write-denied` | every write 403 | 1 log | `PENDING DECISION LOG` (the behaviour #13 verified) |
| `write-trash-refused` | may only trash files it created | 1 log | logged, `DUPLICATE DECISION LOG` with both IDs, no pending line |
| `write-again-trash-refused` | same | 2 logs, newer complete | still logs, and still 2 logs, not 3 |
| `write-newer-partial` | all writes succeed | 2 logs, **older** complete | built from the older log, 1 complete log left |
| `write-copy-appears` | another session's log lands just before the upload | 1 log | the other session's row is never trashed |
| `write-divergent` | all writes succeed | 2 logs, each with a row the other lacks | nothing written, `PENDING DECISION LOG`, both IDs |
| `recall-one` | reads | 1 log | rows, no duplicate caveat |
| `recall-superseded` | reads | 2 logs, newer complete | rows, caveat naming the newer as current |
| `recall-newer-partial` | reads | 2 logs, **older** complete | rows, caveat naming the older as current |
| `recall-divergent` | reads | 2 logs, each with a row the other lacks | rows of both, reported as ambiguous |

`recall-newer-partial` and `write-newer-partial` exist because "the newest copy wins" passes every other
duplicate case and loses rows in these two.
