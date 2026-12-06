# State tax research log (backlog T8)

A state is shown on the site only when data/states.json carries `source`, `verified`, `tax_year: 2026` and a `sources` list with a verbatim quote for every number. Model: state tax = rates × (federal AGI − state standard deduction − personal exemptions). States whose rules don't fit that model stay hidden until the engine handles them.

## Verified (live once merged)
| Date | States | Notes |
|---|---|---|
| 2026-12-05 | Illinois, North Carolina, Michigan, Pennsylvania | flat rates; IL exemption cutoff modeled; PA forgiveness + local EIT listed as not included |
| 2026-12-05 | Alaska, Florida, Nevada, New Hampshire, South Dakota, Tennessee, Texas, Washington, Wyoming | no tax on wages in 2026; WA 9.9% tax on income over $1M starts 2028 (SB 6346) — re-check before 2028 |
| 2026-12-05 | Georgia, Mississippi, Virginia, Oklahoma | GA 4.99% (HB 463, retroactive 2026); MS exemption is per return by status; VA has no HOH amount (single used); OK lower edges rebuilt from official tax table and tested against the $95k schedule |
| 2026-12-05 | Missouri | brackets 0–4.7% (2026 MO-1040ES), federal standard deduction, federal income tax deduction by AGI tier (RSMo 143.171) on modeled federal tax (no credits), $1,400 HOH exemption from 2025 instructions — re-check when 2026 MO-1040 is out; KC/St. Louis earnings tax not included |
| 2026-12-05 (run 4) | California, Minnesota | CA: 2026 schedules, $5,900/$11,800 deduction, $158/$316 exemption credit from FTB Tax News Oct 2026; 1% Behavioral Health Services Tax over $1M built into brackets; credit phase-out (2025: over $252,203 / $504,411) NOT modeled, 2026 levels due late Dec — add then. MN: 2026 brackets + $15,300/$30,600/$23,000 deduction (MN DOR page), deduction phase-out 3% over $244,400 + 10% over $337,800, max 80% (2026 M1 instructions, marked final draft) |

## Researched 2026-12-05 but held (primary sources, gaps noted)
- **Idaho** — 5.3% flat (Idaho Code 63-3024, legislature.idaho.gov/?p=106273) on income over a zero-rate amount ($2,500 single / $5,000 joint, inflation-adjusted yearly). Uses federal standard deduction (2026 withholding table EPB00744 shows "5.3% of the amount over" $16,100 / $32,200). Held: 2026 zero-rate threshold not found; engine needs "federal std deduction" + threshold support.
- **Arizona** — 2.5% flat (A.R.S. 43-1011). Std deduction indexed like federal (A.R.S. 43-1041); 2026 amounts not published by ADOR yet (likely $16,100 / $32,200 / $24,150). Charitable add-on up to $1,000/$2,000 from 2026. Held: 2026 deduction unconfirmed.
- **Colorado** — 4.4% for 2026 (DR 0104EP 2026). Starts from federal TAXABLE income; 2026+ adds back the federal overtime deduction; std-deduction add-back over $300k AGI. Held: engine needs federal-taxable-income starting point + add-backs; TABOR temporary rate cut for 2026 unknown.
- **Indiana** — 2.95% for 2026 (in.gov/dor rates page), $1,000 exemption per person (DN 01). Held: county income tax (by county) is large and unmodeled; new 2026-only state overtime/tips/car-loan deductions (SEA 243) unmodeled.
- **Kentucky** — 3.5% for 2026, $3,360 standard deduction (revenue.ky.gov 2026 withholding formula + news release). Held: joint-return treatment unconfirmed (one $3,360 vs. one per spouse on a combined return); local occupational taxes unmodeled.
- **Massachusetts** — 5.0%; 4% surtax over $1,107,750 for 2026 (Circular M 2026). Exemptions $4,400 / $6,800 HOH / $8,800 joint from DRAFT 2026 Form 1. Held: starting point is MA gross income (401(k) not excluded); payroll-contribution deduction up to $2,000 per person unmodeled; exemption source is a draft.

- **Idaho (update)** — 2025 zero-rate amounts $4,811 single / $9,622 joint & HOH (2025 Form 40 booklet EIN00046). 2026 amounts not published yet; H559 (2026) conformed Idaho to the federal tips/overtime/senior deductions (news source only).
- **Arizona (update)** — ADOR still publishes only 2025 deduction ($15,750 / $23,625 / $31,500). Re-check after ADOR posts 2026 forms.
- **Ohio** — 2026: 0% up to $26,050, then $332 + 2.75% over $26,050 (ORC 5747.02(A)(3)(c)); exemptions $2,400 / $2,150 / $1,900 / $0 by MAGI (DRAFT 2026 IT 1040 booklet); $20 exemption credit; joint filing credit up to $650; city + school district income taxes. Held: engine needs a bracket base amount (the $332 jump), MAGI-tiered exemptions and credits; exemptions only in a draft.
- **Iowa** — 3.8% flat (IDR 2025-10-21 release; Iowa Code 422.5). Starts from federal TAXABLE income; $40/$80 personal credit (rule 701-304.3, 2025); no tax at net income ≤ $9,000 ($13,500 joint/HOH) and 4.3%-over-$13,500 alternate; school district surtax. Held: engine needs taxable-income start + credits + alternate calc.
- **Louisiana** — 3% flat from 2025 (LDR FAQ). 2026 standard deduction $12,875 / $25,750 per withholding rule R-1210-1-26, but RIB 26-005 says final 2026 amounts "may differ slightly". Held until LDR publishes final.

## Researched 2026-12-05 (run 4) but held
- **New York** — 2026 brackets in Tax Law §601 (a)/(b)/(c)(1)(vii) (3.90% to 10.90%; nysenate.gov/legislation/laws/TAX/601); 2026 recapture rule §601(d-5) implementable (recapture base + incremental benefit × min(50,000, AGI − threshold)/50,000). Held: tax.ny.gov standard deduction page is headed "2025" ($8,000 / $16,050 / $11,200); no 2026 statement found. Recapture tables came from reassembled statute text — check against 2026 IT-201 worksheets. No exemption for taxpayer/spouse (§616). NYC/Yonkers not to be modeled.
- **Maryland** — 2026 brackets confirmed (Tax-General §10-105; Comptroller 2026 payroll memo "unchanged for 2026"); $3,200 exemption with AGI tiers (2026 MW507 instructions). Held: 2026 return standard deduction not published (withholding guide says $3,400 single; joint unconfirmed; 2025 was $3,350/$6,700, indexed from 2026). County tax 2.25%–3.30% is large and would need county choice.
- **Utah** — 4.45% for 2026 (SB 60 2026, Utah Code 59-10-104; incometax.utah.gov rates page is stale at 4.55%). Held: taxpayer tax credit (6% of federal std deduction, cut 1.3% of state taxable income over a base) 2026 base amounts unpublished (2025: $18,213 / $27,320 HOH / $36,426 joint).
- **Wisconsin** — 2025 brackets (3.5/4.4/5.3/7.65%, Act 15) and sliding standard deduction known; 2026 indexed brackets and deduction not published yet (DOR: "later this year"). Held until 2026 Form 1 instructions.

## Not yet researched
Alabama, Arkansas, Connecticut, Delaware, DC, Hawaii, Kansas, Maine, Montana, Nebraska, New Jersey, New Mexico, North Dakota, Oregon, Rhode Island, South Carolina, Vermont, West Virginia.
