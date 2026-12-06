# Analysis — Placard Network — Birchwood Clinics — 2026-03-01

## Header
- Scope: Placard Network, all 3 clinics, 2026-01-28 to 2026-02-26
- Success line: read from the Client Context doc in this workspace
- Sources: birchwood-001-2026-02-27-audit.md
- Prepared 2026-03-01

## Bottom line
Spend ran $180 over the $3,000 month. Cost per booked appointment fell to $52.13 from $61.40, and one ad ("Same-week cleaning") books at $38.20 while "Family plans" books at $97.50.

## What's working
- "Same-week cleaning" ad: $38.20 per booking on 22 bookings, 2.4% click-through.

## What's not
- Duplicate postcode audience on 2 placements for 9 of 30 days: the 2 placements bid against each other.
- "Family plans" ad: $97.50 per booking on 4 bookings, 0.9% click-through.

## What to change
| # | Change | Impact | Effort | Ownership | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | Remove the duplicate postcode audience from 1 of the 2 placements | High | Very Low | Copilot w/ approval | Structural inefficiency; the 2 placements compete |
| 2 | Pause "Family plans" and brief 2 new variants of "Same-week cleaning" | Medium | Medium | You | Weakest ad by click-through and cost per booking |
| 3 | Cap spend at $3,000 for March | Medium | Very Low | Copilot w/ approval | February ran $180 over |

## Watch-outs / data caveats
- Front-desk booking log counts a booking when the appointment is created, not when it is kept.
