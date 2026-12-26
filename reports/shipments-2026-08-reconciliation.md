# Shipments refresh: UNICEF/Gavi report as of end August 2026

Source: *Gavi Shipments 2026 Plan – Vaccines & Devices – All Regions, 2026 Plan
as of end August 2026* (UNICEF Supply Division), saved as
`sources/Gavi-shipments-August-2026.pdf`. Previous refresh: May 2026 report
(see `shipment-update-instructions.json`).

## What changed

The report lists every shipment in the 2026 plan, including ones already
delivered since January with their actual arrival dates. That means it replaces
the 2026-and-later part of `data/shipments.json` outright. Every record dated
2026-01-01 or later (110 records) was replaced by the report's 113 malaria
vaccine lines. Records dated before 2026 are untouched.

Mapping conventions are the same as in the May refresh:

- On PO with an arrival date → `Delivered`, on that date.
- On PO with only a planned month → `Purchased`, first of that month.
- Forecast → `Forecast`.
- A bare year ("2027") → 1 January of that year. (Changed on 26 December 2026 to
  31 December; see `docs/SHIPMENT-LABELS.md`.)

For 18 of the 25 countries in the report, total 2026+ doses are **identical**
to the May data. The changes are re-dating (planned → delivered, or delays) and
splitting or merging tranches. That near-exact agreement suggests the
replace-the-2026-window approach is sound.

Confirmed delivered doses (status `Delivered`) rise from 54.9M to 65.2M.

## Cross-check against UNICEF's headline figure

UNICEF said on 22 October 2026 that more than 74 million doses had been
procured and delivered to date. In the updated data:

| | Doses |
|---|---|
| Confirmed delivered (actual arrival date) up to 22 Oct 2026 | 65.2M |
| Pre-2026 records not confirmed as delivered (`Forecast`/`Purchased`, 2025 dates) | 8.9M |
| Sum | 74.1M |

So the 2025 forecast/purchase lines that never received an actual delivery date
in our data plausibly did arrive (in 2025, under the 2025 plan). This is not
proof: UNICEF's figure may count things differently, e.g. pilot doses.

## Uncertainties to adjudicate

1. **Uganda's two 813,200-dose lines (Oct 2026).** Resolved: they were
   separate tranches. The May report had five Gavi tranches of about 813k; August has
   five again (Jul delivered, Sep, Nov 772,252, Dec 854,100, 2027 813,348). Both
   sets total exactly 4,066,100.
2. **Burundi's two 17,300-dose co-financing lines (Nov 2026).** August shows
   only **one** (On PO, Dec 2026). The other was either cancelled or merged.
   Burundi's 2026+ total falls by exactly 17,300. The Gavi lines are
   unchanged in total (741,824 → 741,850, rounding) but re-split: 220,000 now
   On PO for Sep 2026, 521,850 forecast for 2027.
3. **Pre-2026 unconfirmed lines (8.9M doses).** Can't be checked against
   2026-plan reports. Largest: DRC (2.41M forecast Dec 2025, 2.0M purchased
   Oct 2025, 0.45M co-financing), South Sudan (1.08M forecast Jul 2025, 0.48M
   purchased Dec 2025), Sudan (0.59M purchased Oct 2025), Burkina Faso (0.8M
   purchased Oct 2025), Cameroon (0.41M forecast Jul 2025). **Needed: the 2025
   plan report as of end December 2025** (or the last 2025 report available),
   which should give actual arrival dates for these.
4. **Chad co-financing** revised 18,500 → 21,400 (forecast Nov 2026).
5. **Guinea 2027 Gavi forecast** rises from 536,150 (two lines) to 902,300 (one
   line).
6. **Malawi 2027 Gavi forecast** falls from 453,750 to 403,750.
7. **Mozambique:** the 2,879,200 Gavi line (planned Jul 2026) is now two POs:
   1,645,276 (Oct 2026) and 1,233,920 (Mar 2027). Total differs by 4 doses.
8. **DRC:** the 2M Gavi lines were re-cut. Delivered 1,470,628 (21 Jul) +
   529,372 (29 Aug) = 2.0M. Then 2.0M On PO for Dec 2026, 1.0M forecast Dec 2026
   and 2,904,500 forecast 2027. Same total as May.
9. **Sudan:** a 1,002,600 forecast for Nov 2026 is now 1,002,500 for 2027.
10. **Past-dated planned lines.** The report runs to end of August. Lines
    planned for September to December 2026 are dated on or before today
    (planned months are recorded as the 1st), so the model already counts them
    as delivered (`isDelivered()` in `engine.js`). That is 14.3M doses: 7.1M
    planned for September to November and 7.3M for December. The next UNICEF
    report will confirm or re-date them.

## Countries not in the August report

Any country with no 2026-plan malaria line keeps only its pre-2026 records.
Angola has no malaria vaccine line in this report or in our data.
