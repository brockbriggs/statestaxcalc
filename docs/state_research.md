# State tax research log (backlog T8)

A state is shown on the site only when data/states.json carries `source`, `verified`, `tax_year: 2026` and a `sources` list with a verbatim quote for every number. Model: state tax = rates × (federal AGI − state standard deduction − personal exemptions). States whose rules don't fit that model stay hidden until the engine handles them.

## Verified (live once merged)
| Date | States | Notes |
|---|---|---|
| 2026-12-05 | Illinois, North Carolina, Michigan, Pennsylvania | flat rates; IL exemption cutoff modeled; PA forgiveness + local EIT listed as not included |
| 2026-12-05 | Alaska, Florida, Nevada, New Hampshire, South Dakota, Tennessee, Texas, Washington, Wyoming | no tax on wages in 2026; WA 9.9% tax on income over $1M starts 2028 (SB 6346) — re-check before 2028 |

## Researched 2026-12-05 but held (primary sources, gaps noted)
- **Idaho** — 5.3% flat (Idaho Code 63-3024, legislature.idaho.gov/?p=106273) on income over a zero-rate amount ($2,500 single / $5,000 joint, inflation-adjusted yearly). Uses federal standard deduction (2026 withholding table EPB00744 shows "5.3% of the amount over" $16,100 / $32,200). Held: 2026 zero-rate threshold not found; engine needs "federal std deduction" + threshold support.
- **Arizona** — 2.5% flat (A.R.S. 43-1011). Std deduction indexed like federal (A.R.S. 43-1041); 2026 amounts not published by ADOR yet (likely $16,100 / $32,200 / $24,150). Charitable add-on up to $1,000/$2,000 from 2026. Held: 2026 deduction unconfirmed.
- **Colorado** — 4.4% for 2026 (DR 0104EP 2026). Starts from federal TAXABLE income; 2026+ adds back the federal overtime deduction; std-deduction add-back over $300k AGI. Held: engine needs federal-taxable-income starting point + add-backs; TABOR temporary rate cut for 2026 unknown.
- **Indiana** — 2.95% for 2026 (in.gov/dor rates page), $1,000 exemption per person (DN 01). Held: county income tax (by county) is large and unmodeled; new 2026-only state overtime/tips/car-loan deductions (SEA 243) unmodeled.
- **Kentucky** — 3.5% for 2026, $3,360 standard deduction (revenue.ky.gov 2026 withholding formula + news release). Held: joint-return treatment unconfirmed (one $3,360 vs. one per spouse on a combined return); local occupational taxes unmodeled.
- **Massachusetts** — 5.0%; 4% surtax over $1,107,750 for 2026 (Circular M 2026). Exemptions $4,400 / $6,800 HOH / $8,800 joint from DRAFT 2026 Form 1. Held: starting point is MA gross income (401(k) not excluded); payroll-contribution deduction up to $2,000 per person unmodeled; exemption source is a draft.

## Not yet researched
All other income-tax states, including graduated-rate states (CA, NY, GA, OH, VA, NJ, MN, OR, WI, etc.).
