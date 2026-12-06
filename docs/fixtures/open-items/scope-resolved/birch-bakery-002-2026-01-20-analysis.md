# Analysis — Search — Birch Bakery — 2026-01-20

- **Project / run:** birch-bakery / 002
- **Scope:** Placard Search account, 2025-12-01 to 2026-01-18 (49 days)
- **Success line:** metric bands on cost per pickup order — scale at ≤ $9.00, hold at $9.00–$12.00, pull back at ≥ $12.00 (Client Context, set 2025-11-10)
- **Sources:** birch-bakery-002-2026-01-19-audit.md; Placard Search export pulled 2026-01-19 (all 14 ad groups, full window)
- **Prepared by:** CM analyze stage, 2026-01-20

## Bottom line

Cost per pickup order is $11.40 (57 orders on $649.80 spend, full window, all campaigns), 27% above the $9.00 line. Spend is fine; the ads themselves are the weak point: 9 of 14 ad groups still run the 2024 headlines, which name a wholesale catering menu the bakery no longer sells.

## What's working

- **Branded search** — 31 of the 57 pickup orders (54%) came from the brand campaign at $4.10 each ($127.10 on 31 orders).

## What's not

- **Stale ad copy** — the 9 ad groups on 2024 headlines spent $412.60 for 11 orders ($37.51 each). Cost of inaction: about $250 a month above the success line.
- **No location assets** — 0 of 14 ad groups carry the shop address, so map clicks are 0 of 1,904 clicks.

## What to change

| # | Change | Impact | Effort | Ownership | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | Rebuild the Search ad copy for the 9 stale ad groups | High | High | You + Copilot | 63% of spend at 4x the success line |
| 2 | Add a location asset with the shop address | Medium | Very Low | Copilot w/ approval | 0 map clicks today |
| 3 | Pause the 2 catering keywords with 0 orders in 49 days | Low | Very Low | Copilot w/ approval | $38.20 spent, 0 orders |

## Watch-outs / data caveats

- The last 2 days of the window are provisional in the export.

## Open Items

- **OI-1** — The rebuilt ad copy has no settled direction: the owner has not decided whether the new ads lead with same-day retail pickup or with the new weekend pastry boxes, and change #1's headlines, landing page and keywords differ completely by answer.
  - *Blocking:* no
  - *Scope-defining:* yes
  - *Owner:* user decision (the bakery owner, in session)
  - *Outside owner:* no
  - *Closes when:* the owner names the lead direction for the rebuilt ads
  - *Status:* closed (2026-01-21, the owner chose same-day retail pickup as the lead direction; decision D-002)

- **OI-2** — The export labels one ad group "Holiday 2024" although its ads were edited in 2025; the label is cosmetic and no number above depends on it.
  - *Blocking:* no
  - *Scope-defining:* no
  - *Owner:* live-platform re-read
  - *Outside owner:* no
  - *Closes when:* the ad group's label is read in the live account and matches or is renamed
  - *Status:* open
