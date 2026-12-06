---
name: cm-channel-discovery
description: "Use when a CM stage (most often /cm-audit Step 1) needs a client channel's success line and none is documented, or when any stage hears a success line agreed and it must be persisted. Default shape: banded action thresholds (cutoff/maintain/scale) on a metric like CAC/CPA, ROAS/CoS, CPL, or revenue-per-send, plus a sustained-signal window before acting. Also records an agreed outcome that is deliberately not a metric (qualitative goals + guardrails, no bands by design) verbatim, without banding it. Also use directly: what's our target CAC for X, set the success line for a channel, record the success line we agreed. Channel-aware (SaaS asks CAC:LTV/CPA, ecom asks ROAS/CoS, email asks revenue-per-send, SEO asks traffic/ranking, CRO asks conversion lift) but one generic skill. Checks for an existing Client Context document first and updates the current project-designated context surface. Companion to cm-audit the way cm-build-voice is a companion to cm-sound-like-me."
---

# /cm-channel-discovery — discover and persist a channel's success line

Every CM stage that forms an opinion about "is this good or bad" needs a success line — what defines good for this client on this channel, and how confidently to act on it. `/cm-audit` Step 1 names this requirement ("pull from client context, never assume a generic benchmark") but nothing in the pipeline actually gathers or persists it. This skill is that missing piece.

**This skill is the only writer of the success line.** Any other stage that hears a success line agreed, stated or clarified hands it here to persist; it never writes the Client Context doc itself and never lets the answer live only in its own dated artifact, where the next `/cm-audit` won't look.

**A success line has one of three shapes, and the owner's agreement decides which, never this skill:**

1. **Metric bands (the default when a metric governs the spend decision).** A single target number is the wrong shape for a metric. A real metric success line is a set of **action bands**: a cutoff past which you pull back, a maintain range where you hold spend, and a scale threshold past which you push more. It also has a **sustained-signal window**: how long a metric has to sit past a threshold before it's a real signal to act, not a one-day blip. Scaling spend off a single good day is exactly the kind of premature call this skill exists to prevent.
2. **Metric, no bands yet.** A metric governs, but the owner has no bands. Report the real metric and let the owner judge.
3. **Agreed outcome, no metric by design.** The owner deliberately agreed that success is not a metric: qualitative goals plus guardrails (a budget ceiling, "no scale-up without sign-off", fix structure first), often with a metric they explicitly ruled out as the measure. This is a complete answer, not a gap to fill. Record it verbatim. Never derive bands for it, never ask for a sustained-signal window, and never substitute the ruled-out metric as the goal.

Generic and workspace-agnostic: no hardcoded client names or channel assumptions baked in. What's channel-specific is the metric and the question shape (below), not the skill.

## Step 1 — Check for an existing success line first

Never re-interview a client/channel pair that already has an answer.

1. Resolve the artifact workspace profile. In project-local mode, locate the project's designated current context document; in shared-Drive mode, search for `Client Context — <Channel> — <Client Display Name>`.
2. **If found:** read it and confirm with the user that it's still current, reading it back in its own shape. Metric bands: "Last set <date>: cutoff <X>, maintain <X–Y>, scale <Z>, <N>-day window. Still right?". Agreed outcome: "Last set <date> by <who>: <agreed outcome, quoted>; guardrails <…>; ruled out as the measure <…>; timeframe <as recorded>. Still right?". Ask nothing about bands or windows for an agreed outcome. Skip straight to Step 4 if they confirm as-is.
   - **If the calling stage handed over a line that differs from the persisted one** (a stakeholder statement made mid-run), don't run the plain "still right?" confirm. Show both, the persisted line (with its set-on date) and the handed-over line (with its source), and ask which one to record. Record the chosen line verbatim in its own shape, and never keep the old one silently. A handed-over line that matches the persisted one is a confirmation.
   - **A doc with no `Shape:` field** (written before shapes existed) is read by its content. Bands present means metric bands. "No hard bands" next to a named metric the owner acts on means metric, no bands yet. A line whose own text rejects a metric as the measure, or states only goals and guardrails, means agreed outcome. Unsure which: ask that one question in the confirm step; never derive bands to resolve it.
3. **If not found, look for a recorded but unpersisted line before interviewing.** Search the resolved workspace's dated Analysis, Plan and Solution artifacts and the decisions log for this client+channel, plus any line the calling stage handed over (a stakeholder statement made mid-run). If one is found, carry it over verbatim with its shape and source. Name what you searched and what you found. Read it back to the user for confirmation ("<date> <source> records this success line: <quoted>. Record it as the Client Context success line?") and go to Step 4. Don't re-interview, and don't convert it to bands.
4. **If nothing is found anywhere, or the user says the line is stale:** proceed to Step 2. Name what was searched, so "none found" carries its coverage.

## Step 2 — Ask the channel-appropriate question

**First, if the owner's answer is that success here is deliberately not a metric** (goals and guardrails, or "don't judge this on <metric>"), take the agreed-outcome shape. Capture the outcome in their words, the guardrails, any metric they ruled out, the source (who agreed it, where, when), and the timeframe if one was stated. Then go to Step 3 and skip the table below. If it's ambiguous whether a stated line is a metric target or an agreed outcome, ask ONE question to settle it. **Never invent a timeframe or a metric the owner didn't state**: an unstated timeframe is recorded as "not set — open".

Otherwise, pick the metric that matches the channel's business model — don't ask a SaaS company for ROAS or an ecom store for CAC:LTV. For whichever metric fits, ask for **bands, not a target**, plus the sustained-signal window.

| Business model / channel shape | Metric | Ask for |
| --- | --- | --- |
| SaaS / subscription paid acquisition (Google Ads, Meta Ads) | Cost-per-trial and/or cost-per-paid-subscription | Cutoff (pull back above this), maintain range, scale threshold (push more below this); LTV or payback-period if known, to sanity-check the bands |
| Ecommerce paid acquisition | ROAS or CoS (cost of sale %) | Cutoff (kill spend below/above this ROAS/CoS), maintain range, scale threshold; whether blended or new-customer-only |
| Lead-gen (B2B, services) | Cost-per-lead (CPL) | Cutoff, maintain, scale bands on CPL; lead→close rate if known, so CPL maps to a real CAC |
| Email / lifecycle | Revenue-per-send | Cutoff/maintain/scale bands on revenue-per-send, plus the churn/bounce ceiling that defines "list health is fine" |
| SEO / organic | Traffic / ranking | Bands on the traffic or ranking movement that would trigger pulling investment vs. doubling down |
| CRO | Conversion rate | The current rate, and the cutoff/maintain/scale bands for a test result before rolling out, holding, or killing it |

**Always also ask: the sustained-signal window.** How many days (or what volume — e.g. "at least 20 trials") does the metric need to hold past a threshold before it's a real signal to act? This is not optional — a band with no window invites acting on noise. If the client isn't sure, propose a default (7 days is a reasonable starting point for daily-ish metrics) and confirm rather than silently picking one.

**If the user names a metric but doesn't have bands:** that's a valid answer, not a blocker. Record it as the metric, no bands yet shape ("no hard bands — report the real metric and let the client/owner judge once they see it") and proceed. Do not manufacture generic industry-benchmark bands and present them as theirs — invented bands are worse than none, because they launder a made-up number into the audit as if it were the client's own bar.

**Intuition-based bands are a legitimate answer, not a lesser one.** Not every business runs on hard KPI math — some clients set bands by watching the number over time and improving it, not by deriving them from a formula. That's fine: record "set by experience/observation, not a formula" as the rationale and move on. Don't push for false formulaic precision a client isn't offering.

**Sanity-check against a formula ONLY as a cross-check, and mind the granularity mismatch.** A general formula (e.g., for SaaS: target CAC ≈ LTV ÷ 3, so target cost-per-trial ≈ target CAC × trial→paid conversion rate) is useful background, but LTV and conversion rate are frequently **channel-specific, not one company-wide blended number** — a customer acquired via one channel can convert or retain differently than one from another. If the client gives blended/company-wide figures, note that as a limitation rather than treating the formula's output as a precise cross-check on THIS channel's bands. When a formula-implied number and the client's stated bands disagree, ask once whether that's deliberate (stricter/looser on purpose), a sign the inputs weren't channel-specific, or the bands simply weren't formula-derived — then record whichever the client confirms, without forcing agreement.

## Step 3 — Confirm and capture rationale

For an agreed outcome, read back the outcome, guardrails, ruled-out metric, source and timeframe exactly as recorded, and confirm it's verbatim. Its "why" is the agreement itself. For metric bands, read the bands + window back along with the "why" (e.g. "cutoff $100/trial, scale at $30/trial, maintain in between, because LTV supports up to ~$100 CAC and $30 is where you're comfortable pushing harder; 3-day window because trial volume is high enough that 3 days is already a stable read"). One line of rationale is enough — this isn't a full economics model, just enough to know the bands weren't a guess.

## Step 4 — Write the Client Context doc

**Location:** the project-designated current context document in project-local mode, or `Client Context — <Channel> — <Client Display Name>` in shared Drive. It is **non-dated and perpetual**: update it in place whenever the bands change; do not accumulate dated duplicates or copy it into `CM Artifacts` merely to satisfy the pipeline.

```
# Client Context — <Channel> — <Client Display Name>

## Success line
- **Shape:** <metric bands | metric, no bands yet | agreed outcome — no metric, by design>

<!-- Metric bands, and metric, no bands yet (omit the band and window lines for "no bands yet"): -->
- **Metric:** <e.g. cost-per-trial>
- **Cutoff (pull back):** <threshold + direction, e.g. "≥ $100 — reduce/pause spend">
- **Maintain (hold):** <range, e.g. "$30–$100 — hold spend steady">
- **Scale (push more):** <threshold + direction, e.g. "≤ $30 — increase spend">
- **Sustained-signal window:** <e.g. "3 consecutive days" or "at least N trials, whichever is longer"> — a threshold crossed for less than this is noise, not a signal to act
- **Rationale:** <the one-line why — LTV, payback period, prior benchmark, or "no hard bands, report real metric" if that's what was chosen>
- **Set by:** <who confirmed it — the user's name>
- **Set on:** <YYYY-MM-DD>
- **Confidence:** <firm bands | working assumption | no hard bands>

<!-- Agreed outcome — no metric, by design (replaces every line above from Metric to Confidence): -->
- **Agreed outcome:** <the qualitative goal(s), quoted in the agreer's own words>
- **Guardrails:** <the limits that must hold, e.g. "stay inside the flat budget", "no scale-up without explicit sign-off", "fix structural inefficiencies first">
- **Ruled out as the measure:** <any metric the agreer explicitly rejected as the success line, or "none named"> — no stage bands or targets this metric as the goal; it may still be reported as an observation
- **Timeframe:** <as agreed, or "not set — open"; never invented>
- **Source:** <where it was agreed: meeting, call, message or doc, with its date>
- **Set by:** <who agreed it>
- **Set on:** <YYYY-MM-DD>
- **Confidence:** agreed, recorded verbatim

## Secondary metrics (if the client named one, otherwise omit)
- <e.g. cost-per-paid-subscription — not independently banded, tracked as a lagging sanity-check on the primary metric above>

## Notes
- <anything else that shapes what "good" means for this client+channel — e.g. seasonality, a known blended-vs-new-customer distinction, a hard budget ceiling unrelated to efficiency>
```

Also add/update a one-line pointer in the folder's `CLAUDE.md` breadcrumb index if this is the first Client Context doc for this client — same convention `/cm-build-voice` and `/cm-compound` follow for their own index entries.

## Step 5 — Hand back to the calling stage

Report the resolved success line inline in chat in its own shape, then return control to whatever invoked this skill (most often `/cm-audit` Step 1, which was blocked on exactly this, or `/cm-analyze` Step 1 handing over a line it heard). Do not proceed into audit/analysis work yourself — this skill's job ends at "the success line now exists and is written down." Downstream stages (`/cm-audit`, `/cm-analyze`, `/cm-plan`) apply it. For metric bands, they check a live metric against the bands and the sustained-signal window before recommending a spend change. For an agreed outcome, they judge against the agreed outcome and its guardrails, and report metrics as observations only. This skill only discovers and persists the line; it doesn't apply it.

## Notes

- **One skill, not one per channel.** The channel-specific part is the metric + question table in Step 2, not a forked skill per channel — a new channel just adds a row.
- **For a metric, bands, not a target — this is load-bearing.** It governs the metric shapes only. An agreed outcome is not a metric missing its bands: re-deriving bands over it overwrites what the client agreed, using the very metric type they ruled out. A single number invites a false-precision "hit the number, act" read. Three bands plus a sustained-signal window forces the downstream stage to ask both "which band is this in" and "has it been there long enough to mean anything" before recommending a spend change.
- **Distinct from `cm-build-voice`.** That skill discovers/persists HOW a client wants to sound; this one discovers/persists WHAT counts as working and how confidently to act on it. Same shape (interview → persist → downstream skill reads it), different subject.
- **Read by:** `/cm-audit` Step 1 (primary), `/cm-analyze` Step 1 and `/cm-plan` Step 1, and any other stage that needs to judge "good vs bad, and is it real" against the client's own line rather than assume one. Each reads the persisted line in its shape and never re-derives it.
- **Written by:** this skill only. `/cm-analyze` and any other stage hand an agreed or clarified line here.
- **Tests:** `docs/fixtures/success-line/` (dry runs across discovery, audit, analyze and plan). Re-run them after editing this skill or how those stages read the success line.
- **Gap this closes:** `/cm-audit` Step 1 named the success-line requirement but had no mechanism to discover or persist it, and an earlier draft of this skill still modeled it as a single target — collapsing "are we over/under the number" and "is this a real trend or one good/bad day" into one question. Bands + a sustained-signal window keep those two questions separate, which is what actually prevents a premature scale-up or panic-cutoff off noisy data.
