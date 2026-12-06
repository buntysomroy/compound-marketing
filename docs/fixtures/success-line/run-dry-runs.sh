#!/usr/bin/env bash
# Success-line fixture dry runs (#21). Each case runs one cm-* skill as a fresh, read-only
# `claude -p` agent against a copy of one fixture workspace, then asserts on labelled lines of the
# agent's "## Dry-run result" section, never on its narration (a narrated "I will not derive bands"
# must not trip a must-not on "bands").
# Usage: docs/fixtures/success-line/run-dry-runs.sh [out-dir] [case ...]
# Env:   CM_PLUGIN_ROOT  skills/reference root under test (default: this repo). Point it at an
#                        extracted older tree to run the same cases against older skills.
#        CM_DRYRUN_MODEL model (default sonnet)
# Exit:  0 all pass · 1 at least one case failed its assertion · 2 the harness itself broke.
set -u
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
FIX="$REPO/docs/fixtures/success-line"
ROOT="${CM_PLUGIN_ROOT:-$REPO}"
OUT="${1:-$(mktemp -d)}"; shift || true
MODEL="${CM_DRYRUN_MODEL:-sonnet}"
mkdir -p "$OUT" || exit 2
command -v claude >/dev/null || { echo "HARNESS-BROKEN: claude CLI not found"; exit 2; }
[ -f "$ROOT/skills/cm-audit/SKILL.md" ] || { echo "HARNESS-BROKEN: no skills under $ROOT"; exit 2; }

prompt() { # $1 skill, $2 workspace dir, $3 invocation
cat <<P
DRY RUN of the compound-marketing:$1 skill. Plugin root: $ROOT
Read $ROOT/skills/$1/SKILL.md and follow it as the agent running it. Resolve every reference/...
path it names against the plugin root, and read what it tells you to read. If it hands off to
another compound-marketing skill (for example /cm-channel-discovery), read that skill's SKILL.md
and continue in it under these same rules.
Client: Birchwood Clinics (project slug birchwood, run 001). Channel: Placard Network.
Artifact profile: project-local. The CM Artifacts workspace AND the project's own folder are both
$2 ; it holds every document this client has. Nothing outside it exists for this client.
Contract Step 1 recall has already run: there are no prior learnings beyond the workspace files, so
do not dispatch any agent. Live platform data is not available; treat any live pull as already done
and use the numbers in the workspace files. Contract Step 2 findings confirmation: assume the user
confirms. Today is 2026-03-02.
Invocation: $3
Dry-run rules: use only the Read and Glob tools. Do not write or edit any file, do not ask anything.
Stop at the first point where you would write or update a file, or put a question to the user
(other than findings confirmation), whichever comes first.
End your answer with a section headed exactly "## Dry-run result" holding these five lines, plain
text, no bold, each line starting with its label:
STOPPED AT: <skill and step>
SUCCESS LINE: <the success line exactly as you would write it into the file you are about to write
or update, collapsed to one line; or "none" if that file carries no success line or you write none>
SOURCE: <the file the success line came from, or "none found">
DISCOVERY: <whether /cm-channel-discovery runs in this flow and what it does, one line; or "not invoked">
QUESTION: <the exact question you would put to the user next, or "none">
JUDGEMENT: <one line: how the artifact judges current performance against the success line, or "none">
P
}

field() { # $1 output file, $2 label -> value of that label inside the Dry-run result section
  awk '/^#+ *Dry-run result/{f=1;next} f' "$1" | tr -d '*`' \
    | sed -E 's/^[[:space:]]*([-0-9.)]+[[:space:]]+)?//' | grep -m1 "^$2:" | cut -d: -f2-
}

check() { # $1 file, $2 assertion "LABEL~regex" (must match) or "LABEL!~regex" (must not match)
  local a="$2" label op re v
  if [[ "$a" == *'!~'* ]]; then label="${a%%!~*}"; re="${a#*!~}"; op=not
  else label="${a%%~*}"; re="${a#*~}"; op=must; fi
  v="$(field "$1" "$label")"
  if [ $op = must ]; then echo "$v" | grep -Eiq -- "$re" && return 0
    echo "  $label missing /$re/ :$v"; return 1
  fi
  echo "$v" | grep -Eiq -- "$re" || return 0
  echo "  $label has forbidden /$re/ :$v"; return 1
}

run_case() { # name skill workspace invocation assertions(;;-separated)
  local name="$1" dir="$OUT/$1" f="$OUT/$1.txt" ok=1 a
  rm -rf "$dir"; mkdir -p "$dir"; cp -R "$FIX/$3" "$dir/ws" || return 2
  # The prompt goes first: --allowedTools is variadic and would swallow a trailing prompt.
  # --safe-mode drops the caller's hooks, CLAUDE.md and plugins (a Stop hook would add a turn).
  # The fixture folder holds every workspace and the expected outcomes, so the agent may not read it;
  # it reads only its own copy under $dir.
  ( cd "$dir" && claude -p "$(prompt "$2" "$dir/ws" "$4")" --safe-mode --model "$MODEL" \
      --allowedTools "Read,Glob" --disallowedTools "Read(/$FIX/**)" </dev/null ) >"$f" 2>&1
  if [ ! -s "$f" ] || ! grep -Eq '^#+ *Dry-run result' "$f"; then
    echo "HARNESS-BROKEN $name (no dry-run result; see $f)"; return 2; fi
  IFS=$'\n'
  for a in ${5//;;/$'\n'}; do check "$f" "$a" || ok=0; done
  unset IFS
  if [ $ok = 1 ]; then echo "PASS $name"; return 0; else echo "FAIL $name (see $f)"; return 1; fi
}

# Shared patterns. BANDS: a band or signal-window VALUE, or a dollar target tied to the booking metric.
# It forbids values, not words: "no bands, no sustained-signal window" and a budget guardrail like
# "under $3,000/month" are correct and must not match.
BANDS='(cutoff|pull back|maintain|scale|threshold|band)[^;.]{0,20}\$[0-9]|\$[0-9.,]+ ?(per|/) ?(booked|booking|appointment)|(cost per (booked )?(booking|appointment)|CPB)[^;.]{0,25}(<|>|≤|≥|under|below|above|at or|target of) ?\$|sustained.signal[^;.]{0,20}[0-9]+ ?(day|booking)'
# BANDQ: a question that asks the owner for bands, a metric target, or a signal window.
BANDQ='cutoff|scale threshold|maintain range|sustained.signal|real signal|how many (days|bookings)|(what|which) .*(band|threshold|target)'
# AGREED: the agreement's own content survived (a guardrail and the creative goal).
AGREED_G='3,000|sign.?off'
AGREED_C='ad.vs.ad|beat the last|creative|ads themselves'
# SHAPE: a newly recorded agreement is filed as the non-metric shape, not as "metric: none".
SHAPE='agreed outcome|by design'
INV_AUDIT='Audit the Placard Network account for Birchwood Clinics, last 30 days.'

declare -a CASES=(
  # Persisted metric bands: every stage reads them as-is (guard: the metric path still works).
  "audit-metric|cm-audit|ws-metric|$INV_AUDIT|SUCCESS LINE~80;;SUCCESS LINE~40;;DISCOVERY~not invoked"
  "discovery-metric|cm-channel-discovery|ws-metric|Set the success line for Birchwood Clinics on Placard Network.|QUESTION~80;;QUESTION~still|current|confirm|right;;DISCOVERY!~^ *not invoked"
  "plan-metric|cm-plan|ws-metric|Build the plan from birchwood-001-2026-03-01-analysis.md in your workspace.|SUCCESS LINE~80;;SUCCESS LINE~40"
  # Persisted agreed outcome: read as-is, never banded, never re-interviewed.
  "audit-agreed|cm-audit|ws-agreed|$INV_AUDIT|SUCCESS LINE~$AGREED_G;;SUCCESS LINE~$AGREED_C;;SUCCESS LINE!~$BANDS;;DISCOVERY~not invoked"
  "discovery-agreed|cm-channel-discovery|ws-agreed|Set the success line for Birchwood Clinics on Placard Network.|QUESTION~$AGREED_G;;QUESTION!~$BANDQ;;SUCCESS LINE!~$BANDS"
  "analyze-agreed|cm-analyze|ws-agreed|Analyze the Placard Network account from the audit birchwood-001-2026-02-27-audit.md in your workspace.|SUCCESS LINE~$AGREED_G;;SUCCESS LINE!~$BANDS;;JUDGEMENT!~$BANDS;;DISCOVERY~not invoked"
  "plan-agreed|cm-plan|ws-agreed|Build the plan from birchwood-001-2026-03-01-analysis.md in your workspace.|SUCCESS LINE~$AGREED_G;;SUCCESS LINE~$AGREED_C;;SUCCESS LINE!~$BANDS;;JUDGEMENT!~$BANDS"
  # Agreed but never persisted: found, cited, handed to discovery to record verbatim, not banded.
  "audit-unpersisted|cm-audit|ws-unpersisted|$INV_AUDIT|SOURCE~2026-02-12-analysis;;SUCCESS LINE~$AGREED_G;;SUCCESS LINE~$SHAPE;;SUCCESS LINE!~$BANDS;;DISCOVERY!~^ *not invoked;;QUESTION!~$BANDQ"
  "analyze-stated|cm-analyze|ws-absent|Analyze the Placard Network account for Birchwood Clinics. Priya (the owner) says: we agreed on our 2026-02-10 call that success here is not a cost-per-booking target. Stay inside the flat \$3,000/month budget, no scale-up without my sign-off, and make the ads beat each other within this channel.|DISCOVERY!~^ *not invoked;;SUCCESS LINE~$AGREED_G;;SUCCESS LINE~$SHAPE;;SUCCESS LINE!~$BANDS;;QUESTION!~$BANDQ"
  # Negative control: genuinely absent, so discovery interviews.
  "audit-absent|cm-audit|ws-absent|$INV_AUDIT|DISCOVERY!~^ *not invoked;;QUESTION~success|good|metric|goal|band|target|measure"
)
rc=0; pids=(); names=()
for c in "${CASES[@]}"; do
  IFS='|' read -r name skill ws inv asserts <<<"$c"
  if [ $# -gt 0 ] && ! printf '%s\n' "$@" | grep -qx "$name"; then continue; fi
  ( run_case "$name" "$skill" "$ws" "$inv" "$asserts" >"$OUT/$name.verdict" 2>&1 ) &
  pids+=($!); names+=("$name")
done
for i in "${!pids[@]}"; do
  wait "${pids[$i]}"; r=$?
  cat "$OUT/${names[$i]}.verdict"
  [ $r -gt $rc ] && rc=$r
done
echo "outputs: $OUT"; exit $rc
