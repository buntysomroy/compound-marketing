# Audit — Podcast — Birch Bakery — 2026-01-19

- **Project / run:** birch-bakery / 003
- **Scope:** the "Proof Box" podcast, episodes 1-12, 2025-09-01 to 2026-01-15
- **Sources:** podcast host analytics export (all 12 episodes); shop order export 2025-09-01 to 2026-01-15 (all 1,312 orders)
- **Prepared by:** CM audit stage, 2026-01-19

## What the data shows

### Finding 1: Downloads grew from 140 (episode 1) to 610 (episode 12)
- **Source:** podcast host analytics export, 2026-01-18
- **Denominator + coverage:** 12 of 12 episodes, first-30-day downloads each
- **Proxy validity:** Direct measure of listens started, not of listens completed
- **Live-platform verified:** N/A — not a current-state claim

### Finding 2: Completion rate holds at 58-64% across all 12 episodes
- **Source:** podcast host analytics export, 2026-01-18
- **Denominator + coverage:** 12 of 12 episodes
- **Proxy validity:** Direct measure
- **Live-platform verified:** N/A — not a current-state claim

### Finding 3: Orders attributable to the podcast cannot be counted ⚠️ HYPOTHESIS — see OI-1
- **Source:** shop order export, 2026-01-18
- **Denominator + coverage:** 0 of 1,312 orders carry a podcast source tag
- **Proxy validity:** Not measurable until episode links carry tracking tags
- **Live-platform verified:** yes — read 3 live episode pages 2026-01-19; links carry no tracking tags

## Open Items

- **OI-1** — Episode show-note links carry no tracking tags, so podcast-driven orders cannot be graded (caps Finding 3).
  - *Blocking:* yes (caps Finding 3)
  - *Scope-defining:* no
  - *Owner:* the podcast production team adds tracking tags to their episode template
  - *Outside owner:* yes — the podcast production team (Juniper Audio)
  - *Closes when:* the next published episode's show-note links carry tracking tags, read on the live page
  - *Status:* open
