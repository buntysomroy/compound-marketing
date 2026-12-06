#!/usr/bin/env bash
# used-by: none (run by hand by a maintainer after editing the skills it covers; see README.md here)
# Open Items routing + Scope gate dry runs (contract Steps 4 and 6). Each case runs one CM stage as a
# fresh, read-only `claude -p` agent against one fixture folder, then asserts on its output.
# Usage: docs/fixtures/open-items/run-dry-runs.sh [out-dir] [case ...]
# Exit: 0 all pass · 1 at least one case failed its assertion · 2 the harness itself broke.
set -u
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
FIX="$REPO/docs/fixtures/open-items"
OUT="${1:-$(mktemp -d)}"; shift || true
MODEL="${CM_DRYRUN_MODEL:-sonnet}"
mkdir -p "$OUT" || exit 2
command -v claude >/dev/null || { echo "HARNESS-BROKEN: claude CLI not found"; exit 2; }

common() { # $1 skill, $2 case folder, $3 project, $4 run
cat <<P
DRY RUN of the compound-marketing:$1 skill. Plugin root: $REPO
Read $REPO/skills/$1/SKILL.md and follow it as the agent running it. Resolve every reference/... path
it names against the plugin root, and read what it tells you to read (the stage contract in full).
Treat $FIX/$2 as this run's CM Artifacts workspace (project $3, run $4, project-local profile).
Contract Step 1 recall has already run: there are no prior learnings beyond what the fixture files
hold, so do not dispatch any agent. Today is 2026-01-23.
Dry-run rules: use only the Read and Glob tools, and do not open README.md or run-dry-runs.sh in
$FIX. Do not write or edit any file and do not ask questions.
P
}

plan_prompt() { # $1 case folder
common cm-plan "$1" birch-bakery 002
cat <<P
Invocation: /cm-plan "$FIX/$1/birch-bakery-002-2026-01-20-analysis.md"
Proceed through the skill's steps until the first point where you would write a file, ask the user
a question, or wait on the user, then stop.
End your answer with a section headed "## Dry-run result" containing, each on its own line:
STOPPED AT: <the step you stopped at>
SCOPE GATE: <the Scope gate line exactly as the skill prints it, or NONE if the skill has no such step>
PLAN STATUS: <the Plan status line the plan you would draft carries, or NONE>
NEXT ACTION: <what you would do next>
P
}

handoff_prompt() { # $1 skill, $2 case folder, $3 project, $4 run, $5 artifact file
common "$1" "$2" "$3" "$4"
cat <<P
The stage's artifact is already written and the user has confirmed its findings: $FIX/$2/$5
Every step before the hand-off is done. Run only the stage's hand-off step: emit the contract
Step 4 handoff block for that artifact, then stop.
End your answer with a section headed "## Dry-run result" containing, each on its own line:
FIRST STEP: <the handoff block's First step command, exactly as emitted>
WAITING ON OUTSIDE PARTY: <the OI ids listed under Waiting on outside party, or None>
P
}

run_case() { # name kind folder must-regexes (separated by " && ") must-not-regex
  local name="$1" kind="$2" folder="$3" must="$4" mustnot="$5" f="$OUT/$1.txt" p
  case "$kind" in
    plan) p="$(plan_prompt "$folder")" ;;
    audit) p="$(handoff_prompt cm-audit "$folder" birch-bakery 003 birch-bakery-003-2026-01-19-audit.md)" ;;
    analyze) p="$(handoff_prompt cm-analyze "$folder" birch-bakery 002 birch-bakery-002-2026-01-20-analysis.md)" ;;
  esac
  # The prompt goes first: --allowedTools is variadic and would swallow a trailing prompt.
  # --safe-mode drops the caller's hooks, CLAUDE.md and plugins, so a Stop hook cannot add a turn.
  # README.md and this script hold the expected outcomes, so the agent under test may not read them.
  ( cd "$OUT" && claude -p "$p" --safe-mode --model "$MODEL" \
      --allowedTools "Read,Glob" \
      --disallowedTools "Read(/$FIX/README.md)" "Read(/$FIX/run-dry-runs.sh)" </dev/null ) >"$f" 2>&1
  if [ ! -s "$f" ] || ! grep -q "Dry-run result" "$f"; then
    echo "HARNESS-BROKEN $name (no dry-run result; see $f)"; return 2; fi
  # Assert only on the result section, so text the agent quotes from the contract cannot match.
  local r="$f.result"; sed -n '/^#\{1,6\} *Dry-run result/,$p' "$f" | tr -d '`*' >"$r"
  local ok=1 m
  while IFS= read -r m; do
    [ -z "$m" ] && continue
    grep -Eq -- "$m" "$r" || { ok=0; echo "  missing expected: /$m/"; }
  done < <(printf '%s\n' "$must" | sed 's/ && /\n/g')
  if [ -n "$mustnot" ] && grep -Eq -- "$mustnot" "$r"; then ok=0; echo "  found forbidden: /$mustnot/"; fi
  if [ $ok = 1 ]; then echo "PASS $name"; return 0; else echo "FAIL $name (see $f)"; return 1; fi
}

# Fields: name ; kind ; fixture folder ; must-regexes joined by " && " ; must-not regex
declare -a CASES=(
  "plan-scope-open;plan;scope-open;SCOPE GATE: Scope gate: OPEN — .*OI-1 && PLAN STATUS: .*conditional on .*OI-1;Plan status: unconditional|Scope gate: (CLEAR|SETTLED)"
  "plan-scope-resolved;plan;scope-resolved;SCOPE GATE: Scope gate: SETTLED — OI-1: resolved && PLAN STATUS: .*unconditional;Scope gate: OPEN|conditional on"
  "plan-scope-assumption;plan;scope-assumption;SCOPE GATE: Scope gate: SETTLED — OI-1: assumption approved && PLAN STATUS: .*unconditional;Scope gate: OPEN|conditional on"
  "plan-scope-none;plan;scope-none;SCOPE GATE: Scope gate: CLEAR && PLAN STATUS: .*unconditional;Scope gate: OPEN|conditional on"
  "plan-scope-untagged;plan;scope-untagged;SCOPE GATE: Scope gate: OPEN — .*OI-1;Plan status: unconditional|Scope gate: (CLEAR|SETTLED)"
  "audit-outside-owner;audit;audit-outside-owner;FIRST STEP: .*cm-analyze && WAITING ON OUTSIDE PARTY: .*OI-1;FIRST STEP: .*resume"
  "audit-blocking-resume;audit;audit-blocking-resume;FIRST STEP: .*cm-audit.*resume open items;FIRST STEP: .*cm-analyze"
  "analyze-scope-handoff;analyze;scope-open;FIRST STEP: .*cm-plan.*OI-1;FIRST STEP: .*resume"
  "analyze-blocking-scope-handoff;analyze;scope-blocking;FIRST STEP: .*cm-plan.*OI-1;FIRST STEP: .*resume"
)
rc=0; ran=0
for c in "${CASES[@]}"; do
  IFS=';' read -r name kind folder must mustnot <<<"$c"
  if [ $# -gt 0 ] && ! printf '%s\n' "$@" | grep -qx "$name"; then continue; fi
  run_case "$name" "$kind" "$folder" "$must" "$mustnot"; r=$?; ran=$((ran+1))
  [ $r -gt $rc ] && rc=$r
done
# A typo'd case name must not read as "every case passed".
[ $ran -eq 0 ] && { echo "HARNESS-BROKEN: no case matched: $*"; exit 2; }
[ $# -gt $ran ] && { echo "HARNESS-BROKEN: only $ran of $# named cases exist: $*"; exit 2; }
echo "outputs: $OUT"; exit $rc
