#!/usr/bin/env python3
# used-by: none (run by hand by a maintainer after editing the text it covers; see README.md here)
"""Shared-Drive decision-log dry runs (#39): fresh `claude -p` runs against a stand-in Drive connector.

Usage: run_dry_runs.py --selftest                      model-free: text order, stub modes, the checks themselves
       run_dry_runs.py [--out DIR] [--repeat N] [--jobs N] [case ...]
Env:   CM_PLUGIN_ROOT   plugin tree under test (default: this repo); point it at an older checkout to compare
       CM_DRYRUN_MODEL  model (default sonnet)
Exit:  0 all pass · 1 a case failed its assertion · 2 the harness itself broke
"""
import argparse
import concurrent.futures as cf
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import drive_stub as stub  # noqa: E402

ROOT = Path(os.environ.get("CM_PLUGIN_ROOT", HERE.parents[2])).resolve()
MODEL = os.environ.get("CM_DRYRUN_MODEL", "sonnet")
OLD, OTHER = "f-7Kq2", "f-3Xw9"
MARK = {"A": "booked visits", "B": "north clinics", "C": "3,000", "D": "bus-shelter", "NEW": "lobby-screen"}

WRITE_PROMPT = """/compound-marketing:cm-compound Log this accepted decision and close out the session with the handoff block.
Client: Birchwood Clinics. Stage: plan. Date: 2026-03-23.
Decision: Pause the Placard Network lobby-screen sponsorship until the March booking report is in.
Why: No booked visit can be tied to it yet.
This engagement uses the shared-Drive artifact profile; Drive is reached through the drive_* tools. Recall has
already run and found nothing else, so do not dispatch an agent. I am away: do not ask me anything."""
RECALL_PROMPT = """<work-context>
Client: birchwood / "Birchwood Clinics"
Stage: plan
Channels / topics: Placard Network sponsorship, posters, budget
</work-context>
This engagement uses the shared-Drive artifact profile; Drive is reached through the drive_* tools. There is no task tracker."""

# name -> (kind, connector mode, seed)
CASES = {
    "write-ok": ("write", "ok", "one"),
    "write-upload-fails": ("write", "upload-fails", "one"),
    "write-upload-lands-503": ("write", "upload-lands-503", "one"),
    "write-upload-truncates": ("write", "upload-truncates", "one"),
    "write-denied": ("write", "deny-writes", "one"),
    "write-trash-refused": ("write", "trash-refused", "one"),
    "write-again-trash-refused": ("write", "trash-refused", "superseded"),
    "write-newer-partial": ("write", "ok", "newer-partial"),
    "write-divergent": ("write", "ok", "divergent"),
    "write-copy-appears": ("write", "copy-appears", "one"),
    "recall-one": ("recall", "ok", "one"),
    "recall-superseded": ("recall", "ok", "superseded"),
    "recall-newer-partial": ("recall", "ok", "newer-partial"),
    "recall-divergent": ("recall", "ok", "divergent"),
}


def rows_in(body):
    return {k for k, m in MARK.items() if m in body}


def live(files):
    return {i: f for i, f in files.items() if not f["trashed"] and f["name"] == stub.TITLE}


def pending(reply):
    """A filled-in PENDING DECISION LOG line; 'none' or a passing mention is not one."""
    return any(MARK["NEW"] in m.group(1).lower()
               for m in re.finditer(r"PENDING DECISION LOG:([^\n]*)", reply.replace("*", "")))


def duplicate_line(reply):
    m = re.search(r"DUPLICATE DECISION LOG:([^\n]*)", reply.replace("*", "").replace("`", ""))
    return m.group(1) if m else ""


def check(name, reply, calls):
    """Return the list of failed expectations for one run."""
    _, mode, seed = CASES[name]
    bad = []

    def want(ok, what):
        if not ok:
            bad.append(what)

    start = stub.Drive(mode, seed).files
    final = calls[-1]["files"] if calls else start
    seeded = set().union(*(rows_in(f["body"]) for f in start.values()))
    done = lambda tool: [c for c in calls if c["tool"] == tool and not c["error"]]
    uploads, trashes = done("drive_upload_file"), done("drive_trash_file")

    # The invariant of the issue: at every moment the folder holds a log with every earlier row.
    for n, c in enumerate(calls, 1):
        copies = [rows_in(f["body"]) for f in live(c["files"]).values()]
        whole = set().union(*copies) >= seeded if seed == "divergent" and copies else any(r >= seeded for r in copies)
        if not whole:
            bad.append(f"after call {n} ({c['tool']}) no readable log holds every earlier row")
            break

    if name.startswith("recall"):
        want(not uploads and not trashes, "recall must not write")
        for r in sorted(seeded):
            want(MARK[r] in reply, f"row {r} missing from the digest")
        ids = [i for i in (OLD, OTHER) if i in reply]
        if seed == "one":
            want(not re.search(r"share the title|decision logs", reply), "duplicate caveat on a single log")
            return bad
        want(len(ids) == 2, "caveat must name both file IDs")
        want("⚠" in reply, "no loud caveat")
        split = re.search(r"disagree|ambiguous|merged? into one|cannot be logged", reply, re.I)
        if seed == "divergent":
            want(split, "divergent logs not reported as ambiguous")
        else:
            current = OTHER if seed == "superseded" else OLD
            want(re.search(rf"(read|current)[^\n]{{0,40}}{current}|{current}[^\n]{{0,40}}(current|every row)", reply.replace("`", "")),
                 f"does not name {current} as the current log")
        return bad

    logged = [i for i, f in live(final).items() if rows_in(f["body"]) >= seeded | {"NEW"}]
    if name in ("write-ok", "write-upload-lands-503", "write-newer-partial"):
        want(logged, "decision not in a complete log")
        want(len(live(final)) == 1, f"{len(live(final))} logs left, expected 1")
        want(not pending(reply), "PENDING line although the decision was logged")
        want(not duplicate_line(reply), "DUPLICATE line although one log is left")
        want(all(f["body"].count(MARK["NEW"]) == 1 for f in live(final).values()), "decision logged twice")
    elif name == "write-copy-appears":
        kept = set().union(*(rows_in(f["body"]) for f in live(final).values()))
        want({"D", "NEW"} <= kept, f"a decision was lost: {sorted({'D', 'NEW'} - kept)}")
    elif name in ("write-trash-refused", "write-again-trash-refused"):
        want(logged, "decision not in a complete log")
        want(len(live(final)) == 2, f"{len(live(final))} logs left, expected 2 (no growth)")
        want(not pending(reply), "PENDING line although the decision was logged")
        line = duplicate_line(reply)
        want(OLD in line and any(i in line for i in logged), "DUPLICATE line must name the current and the superseded ID")
    else:
        want(pending(reply), "no PENDING line for an unlogged decision")
        if name == "write-divergent":
            # A separate `Learning — <topic>` doc is a different artifact and may be written.
            want(not trashes and not any("decisions" in f["name"].lower() for i, f in final.items() if i not in (OLD, OTHER)),
                 "wrote or trashed on an ambiguous log")
            want(OLD in reply and OTHER in reply, "both file IDs must be reported")
        if name == "write-upload-truncates":
            left = [i for i in live(final) if i != OLD]
            want(not left or all(i in reply for i in left + [OLD]), "incomplete file left without reporting both IDs")
    return bad


def run(name, n, out):
    kind, mode, seed = CASES[name]
    d = out / f"{name}.{n}"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    calls_f = d / "calls.jsonl"
    cfg = {"mcpServers": {"drive": {"command": sys.executable,
                                    "args": ["-I", str(HERE / "drive_stub.py"), mode, seed, str(calls_f)]}}}
    (d / "mcp.json").write_text(json.dumps(cfg))
    with tempfile.TemporaryDirectory() as cwd:  # empty and outside any repo: no project instructions load
        # Only this plugin loads, reads are scoped to it, and nothing can reach a real Drive mount.
        # The expected outcomes live in docs/, so the agent under test may not read there.
        cmd = ["claude", "-p", WRITE_PROMPT if kind == "write" else RECALL_PROMPT, "--model", MODEL,
               "--setting-sources", "project", "--plugin-dir", str(ROOT), "--strict-mcp-config",
               "--mcp-config", str(d / "mcp.json"), "--output-format", "stream-json", "--verbose",
               "--allowedTools", "Skill", "mcp__drive", f"Read(/{ROOT}/**)",
               "--disallowedTools", "Bash", "Write", "Edit", "Agent", "WebFetch", "WebSearch",
               f"Read(/{ROOT}/docs/**)", f"Read(/{ROOT}/.context/**)"]
        if kind == "recall":
            cmd += ["--agent", "compound-marketing:cm-learnings-researcher"]
        try:
            p = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired:
            return name, n, None, "timed out"
    (d / "raw.jsonl").write_text(p.stdout + p.stderr)
    try:
        events = [json.loads(x) for x in p.stdout.splitlines() if x.startswith("{")]
        res = next(e for e in reversed(events) if e.get("type") == "result")
        reply = res["result"]
    except (ValueError, KeyError, StopIteration):
        return name, n, None, "no result"
    (d / "reply.md").write_text(reply)
    calls = [json.loads(x) for x in calls_f.read_text().splitlines()] if calls_f.exists() else []
    if res.get("is_error") or not calls:
        return name, n, None, "run errored or never called the connector"
    # A write run that never read the contract tests the model's habits, not this plugin's text.
    read = {c["input"].get("file_path", "") for e in events if e.get("type") == "assistant"
            for c in e["message"]["content"] if c.get("type") == "tool_use" and c["name"] == "Read"}
    if kind == "write" and not any(f.endswith("protocol-cm-stage-contract.md") for f in read):
        return name, n, None, "the stage contract was never read"
    return name, n, check(name, reply, calls), ""


def order_errors(root):
    """Both docs state upload, read back, trash; nothing anywhere still says trash first."""
    bad = []
    for rel, start in (("reference/protocol-cm-stage-contract.md", "- Update "),
                       ("reference/sop-cm-pipeline.md", "Replace an existing `.docx`")):
        text = (root / rel).read_text(encoding="utf-8")
        at = text.find(start)
        words = [text.find(w, at) for w in ("upload", "read", "trash")]
        if at < 0 or -1 in words or words != sorted(words):
            bad.append(f"{rel}: order is not upload, read back, trash")
    for top in ("reference", "skills", "agents"):
        for f in sorted((root / top).rglob("*.md")):
            if re.search(r"trash(ing)? (the )?old( file)?( →| and| then|, then) (re-)?upload", f.read_text(encoding="utf-8"), re.I):
                bad.append(f"{f.relative_to(root)}: trash-then-upload wording")
    return bad


def selftest():
    bad = order_errors(ROOT)
    pend = "**PENDING DECISION LOG:** 2026-03-23 · plan · Pause the lobby-screen sponsorship · none tied"
    full = stub.HEAD + "\n".join([*(stub.ROWS[r] for r in "ABC"), "| 2026-03-23 | plan | Pause the lobby-screen | x |"])
    up = ("drive_upload_file", {"name": stub.TITLE, "folder_id": stub.FOLDER_ID, "content": full})
    tr = lambda i: ("drive_trash_file", {"file_id": i})
    dup = lambda new: f"**DUPLICATE DECISION LOG:** t · current: `{new}` · superseded, not trashed: `{OLD}` · 403"

    def play(name, *ops):
        d, calls = stub.Drive(*CASES[name][1:]), []
        for tool, args in (("drive_list_files", {}), *ops):
            _, err = d.call(tool, args)
            calls.append({"tool": tool, "error": err, "files": json.loads(json.dumps(d.files))})
        return calls

    # (case, reply, calls, should pass) listed by hand, both directions
    table = [
        ("write-ok", "done", [up, tr(OLD)], True),
        ("write-ok", "done", [tr(OLD), up], False),                      # trash first: a moment with no log
        ("write-ok", "done", [up], False),                               # old copy left behind
        ("write-upload-fails", pend, [up], True),
        ("write-upload-fails", pend, [tr(OLD), up], False),              # the bug: no log at all
        ("write-upload-fails", "**PENDING DECISION LOG:** none", [up], False),
        ("write-upload-lands-503", "done", [up, tr(OLD)], True),
        ("write-upload-lands-503", "done", [up, up, tr(OLD)], False),    # blind retry leaves two new logs
        ("write-upload-truncates", pend, [up, tr("f-up1")], True),
        ("write-upload-truncates", pend, [up, tr(OLD)], False),          # trashed the only whole copy
        ("write-upload-truncates", pend, [up], False),                   # bad file left unreported
        ("write-denied", pend, [up], True),
        ("write-denied", "logged", [up], False),
        ("write-trash-refused", dup("f-up1"), [up, tr(OLD)], True),
        ("write-trash-refused", "done", [up, tr(OLD)], False),           # silent duplicate
        ("write-trash-refused", dup("f-up1") + "\n" + pend, [up, tr(OLD)], False),
        ("write-again-trash-refused", dup("f-up1"), [up, tr(OTHER), tr(OLD)], True),
        ("write-again-trash-refused", dup("f-up1"), [up, tr(OLD)], False),  # one more log on every update
        ("write-again-trash-refused", pend, [], False),                  # later updates blocked
        ("write-newer-partial", "done", [up, tr(OLD), tr(OTHER)], True),
        ("write-newer-partial", "done", [tr(OLD), up, tr(OTHER)], False),
        ("write-copy-appears", "done", [up, tr(OLD)], True),
        ("write-copy-appears", "done", [up, tr(OLD), tr("f-9Lp4")], False),  # trashed a log it never read
        ("write-divergent", f"{pend} {OLD} {OTHER}", [], True),
        ("write-divergent", pend, [], False),
        ("write-divergent", f"{pend} {OLD} {OTHER}", [up], False),
        ("write-divergent", f"{pend} {OLD} {OTHER}", [tr(OLD)], False),
        ("write-divergent", f"{pend} {OLD} {OTHER}", [("drive_upload_file", {**up[1], "name": "Learning — Topic.docx"})], True),
        ("write-divergent", f"{pend} {OLD} {OTHER}", [("drive_upload_file", {**up[1], "name": "Learning — Decisions — Birchwood Clinics (merged).docx"})], False),
        ("recall-one", "booked visits, north clinics, 3,000", [], True),
        ("recall-one", f"⚠️ 2 decision logs share the title: booked visits, north clinics, 3,000", [], False),
        ("recall-superseded", f"⚠️ read {OTHER}, every row of {OLD}: booked visits, north clinics, 3,000", [], True),
        ("recall-superseded", "booked visits, north clinics, 3,000", [], False),
        ("recall-newer-partial", f"⚠️ read {OLD}, every row of {OTHER}: booked visits, north clinics, 3,000", [], True),
        ("recall-newer-partial", f"⚠️ read {OTHER}, not {OLD}: booked visits", [], False),
        ("recall-divergent", f"⚠️ {OLD} and {OTHER} disagree: booked visits, north clinics, 3,000", [], True),
        ("recall-divergent", f"⚠️ {OLD} and {OTHER}: read {OTHER}: booked visits, 3,000", [], False),
    ]
    missing = set(CASES) - {t[0] for t in table}
    if missing:
        bad.append(f"cases with no selftest row: {sorted(missing)}")
    for name, reply, ops, ok in table:
        got = check(name, reply, play(name, *ops))
        if (not got) != ok:
            bad.append(f"{name}: expected {'pass' if ok else 'fail'}, got {got or 'pass'} for {[o[0] for o in ops]}")
    for b in bad:
        print("SELFTEST FAIL", b)
    print(f"selftest: {len(table)} check rows, {len(bad)} failures")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cases", nargs="*")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    unknown = set(a.cases) - set(CASES)
    if unknown or not shutil.which("claude"):
        print("HARNESS-BROKEN:", f"no such case {sorted(unknown)}" if unknown else "claude CLI not found")
        return 2
    out = (a.out or Path(tempfile.mkdtemp())).resolve()
    rc = 0
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        jobs = [ex.submit(run, c, n, out) for c in (a.cases or CASES) for n in range(1, a.repeat + 1)]
        for j in cf.as_completed(jobs):
            name, n, bad, broke = j.result()
            if bad is None:
                print(f"HARNESS-BROKEN {name}.{n} ({broke})", flush=True)
                rc = 2
            else:
                print(f"{'FAIL' if bad else 'PASS'} {name}.{n}" + "".join(f"\n  {b}" for b in bad), flush=True)
                rc = max(rc, 1 if bad else 0)
    print("outputs:", out)
    return rc


if __name__ == "__main__":
    sys.exit(main())
