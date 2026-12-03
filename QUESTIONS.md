# QUESTIONS
Agent logs anything that needs Brock here instead of stopping. Brock answers inline on `A:`; the next run applies the answer.
Newest at the bottom.

<!-- Format:
## YYYY-MM-DD — <task>
Q: <question>
Assumed: <what the agent did meanwhile>
A:
-->

## 2026-12-03 — T3 overtime page: phase-out rounding not re-verified
Q: rules_2026.json assumes the overtime phase-out rounds excess MAGI down to whole $1,000s (same as tips, Schedule 1-A line 11). This run could not open law.cornell.edu or irs.gov (fetch permission unanswered in unattended mode; shell proxy returns 403), so it could not check the final Schedule 1-A Part III wording. Can you confirm, or allow web fetch for irs.gov / law.cornell.edu in unattended runs?
Assumed: kept the existing rule. It only matters for MAGI between $150k and $275k single ($300k–$550k joint) and moves the deduction by at most $100. The page states "$100 per full $1,000 over".
A:

## 2026-12-03 — Source checks blocked in unattended runs
Q: WebFetch to primary sources (IRS, Cornell LII) needs an approval that nobody answers overnight. That blocks T8 (re-sourcing states.json) and any new number. Can you pre-approve these hosts for scheduled runs: irs.gov, law.cornell.edu, ssa.gov, and the state revenue sites?
Assumed: T4 (tips + senior) still uses only numbers already sourced in rules_2026.json. T8 stays blocked until fetch works.
A:

## 2026-12-03 — T4 split: senior deduction calculator blocked
Q: A correct senior page needs three things the engine doesn't have: (1) retirement income that isn't charged FICA (today every dollar is treated as wages), (2) the 2026 additional standard deduction for age 65+ (26 USC 63(f), Rev. Proc. 2025-32), and (3) how much Social Security is taxable (26 USC 86: 50%/85% tiers, $25k/$32k base amounts). Without them the page would overstate tax and misstate savings for most retirees. OK to build these into taxcalc.py once the sources can be fetched?
Assumed: shipped the tips calculator as T4a. Senior is T4b, marked blocked in BACKLOG. The next run that can reach irs.gov adds the sourced numbers and builds it.
A:
