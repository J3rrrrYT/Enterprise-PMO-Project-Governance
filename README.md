# Enterprise PMO & Project Governance
### Financial Services Product Delivery & Governance

**Independent synthetic portfolio simulation • FY 2025 • INR.** All people, organisations, products, feeds, scenarios and amounts are fictional. This project uses no proprietary data and represents no employer or client engagement.

Would you approve a release when the portfolio is only 0.28% over plan? Five projects are red, 114 tests still need a pass and 38 product records disagree with incoming currency codes. This review connects spend, delivery, test evidence and investment product controls so a steering committee can decide where to intervene.

[Excel dashboard](dashboard/Enterprise_PMO_Dashboard.xlsx) · [Executive presentation](presentation/Enterprise_PMO_Executive_Review.pptx) · [Governance pack](governance/Review.md) · [Tableau workbook](dashboard/Enterprise_PMO_Analytics.twbx) · [Tableau guide](dashboard/Tableau.md) · [Validation report](reports/validation.csv)

![Illustrative dashboard preview based on calculated synthetic metrics](assets/preview.png)

![Investment product analytics preview](assets/products.png)

*These two static previews use the validated analytical data. Open the packaged Tableau workbook for interactive views.*

<details>
<summary>Executive decision slide · Quick Look screenshot</summary>

![Executive review slide](assets/executive-review.png)

</details>

## Management findings

|Decision area|31 December 2025 evidence|Recommendation|
|---|---|---|
|Funding|INR 166,400,000 approved vs INR 166,868,505.08 spent. Net +INR 468,505.08 across 20 projects.|Investigate Platform Access Controls at +INR 978,270.04 before releasing more funding.|
|Delivery|5 red, 10 amber, 5 green. 151/200 complete, only 36 on time. 22/60 initiatives delivered.|Replan the five red projects. Continue initiative 51 ahead of equally ranked 28.|
|Release|286/400 passed, 44 failed, 70 unrun. Two open high risks.|Hold broad promotion and retest the 16 high-severity failures first.|
|Products|67.33% adoption, 36.65 hours per transaction, 4.00/5 satisfaction.|Pilot ETF onboarding changes with a holdout.|
|Controls|462/500 validated. 38 incoming currency differences.|Resolve at least 28 differences to reach 98% and quarantine unresolved changes.|

## Design and data flow

```mermaid
flowchart LR
 A[Seeded Python generator] --> B[10 raw CSVs]
 A --> C[MySQL schema and inserts]
 C --> D[12 analytical views]
 D --> E[CSV exports]
 B --> F[Python and SQLite checks]
 E --> F
 F --> G[Excel and PowerPoint]
 E --> H[Hyper extracts]
 H --> J[Tableau Public · 2 dashboards]
 F --> I[Validation evidence]
```

Python uses seed 42, XlsxWriter, openpyxl, python-pptx and Pillow. MySQL calculates portfolio and product measures. SQLite replays the SQL locally with syntax, numeric division and decimal rounding adaptations to cross-check the exports.

|Table|Rows|Grain and relationship|
|---|---:|---|
|products|500|One master per product_id across five instrument categories|
|product_performance|6,000|Product × month, linked by product_id|
|projects|20|One approval per project_id|
|roadmap|60|Three initiatives per project|
|milestones|200|Ten planned dates per project|
|budgets|240|Twelve monthly allocations per project|
|raid_register|120|Six risks, assumptions, issues or dependencies per project|
|stakeholders|80|Four RACI roles per project|
|requirements|200|Ten distinct requirements per project|
|uat_tests|400|Two cases per requirement_id|
|**Total**|**7,820**|**Ten tables and eight foreign keys**|

The [schema](sql/01_schema.sql) keeps projects and products independent. Aggregate child tables before joining to prevent duplicated spend. Product type is a separate filter because there is no ownership bridge between projects and products.

All project costs use INR. The synthetic amounts were defined directly in rupees with no FX conversion. The ledger_currency field records this on projects, budgets and financial views. Investment master and feed currencies remain independent instrument attributes.

## Analytical methodology

The [view definitions](sql/03_analytical_views.sql) use joins, conditional aggregation, a delivery CTE, CASE-based health logic, DENSE_RANK for value per effort and LAG for month-over-month percentage-point change. [All twelve exports](data/processed) are UTF-8 CSVs. The delivery and operations views retain denominators for interactive aggregation.

* Variance is actual less planned, divided by plan for the relative measure. Red means rounded variance above 10%, at least three high risks or four overdue milestones. Amber means above 5%, at least one high risk or two overdue milestones after excluding red. Remaining projects are green. High risks are non-closed risks scoring at least 15/25.
* Completion includes late finishes. Readiness divides passed tests by all planned tests. Both retain unfinished work in the denominator.
* Adoption divides active by eligible product-user-months. Repeat exposures count. Processing time is weighted by transaction volume. Satisfaction gives equal weight to product-month ratings because response counts are unavailable. Quality compares feed and master currency after validating codes. The year-end snapshot repeats in each operations month.
* Product performance measures engagement and operations. No investment returns, unique customers, realised savings or causal effects are inferred.

## Reproduce from the repository root

Use a Python environment containing [the four dependencies](requirements.txt). On the original Mac the existing environment can be activated with the first line. The remaining commands use the checked-in MySQL exports.

```sh
source ~/Desktop/Automated-Sales-Financial-Reporting/.venv/bin/activate
python3 scripts/generate_data.py
python3 scripts/validate.py
python3 scripts/excel.py
python3 scripts/review.py
python3 scripts/verify.py
```

The generator replaces the synthetic raw CSVs and rebuild SQL. To regenerate the exports, run `sh scripts/test_mysql.sh` immediately after generation. It uses macOS MySQL binaries in /usr/local/mysql/bin and a private temporary instance with networking disabled. It prints the temporary path and shuts down the instance on exit. The combined [SQL build](sql/build_database.sql) **drops and recreates the ten named tables** in enterprise_pmo. Use a disposable instance for rebuilds.

Run `python3 scripts/check_mysql.py` to compare an existing local enterprise_pmo server with the checked-in snapshots. Enter the password only at the terminal prompt. This mode only reads the database. An older ten-view installation will differ from this revision.

### Rebuild the Tableau package

The packaged file is ready to open. To rebuild it after refreshing the CSVs, use a separate Python 3.13 environment with the Hyper API. These commands target the tested Apple Silicon setup.

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install tableauhyperapi==0.0.27579
.venv/bin/python scripts/tableau.py
python3 scripts/verify.py
```

The validation script checks all raw rows against SQL inserts, then checks the twelve exports. Six business reviews remain visible even when all 60 structural tests pass. The deck and verification fixtures describe this specific FY25 scenario. After changing the seed or business rules, refresh the exports and review narrative, targets and expected figures together.

## Workbook acceptance checks

Open the Excel file in Excel Online. Set project to Platform Access Controls with workstream All. Expect one red project, INR 978,270.04 adverse variance and 90% readiness. Set workstream to Product for zero matches. Reset both to All and choose ETF for 66.81% adoption and 90.80% quality. Confirm the monthly chart updates, the FY charts stay fixed and sheet links navigate correctly. Raw sheets are snapshots. Rebuild to refresh SQL summaries after source edits.

The independent formula test checks 35 formulas, all 126 project/workstream settings and all six category choices. It also checks the eight chart references. The ten slides were inspected using macOS Quick Look rendered in Chrome. Tableau Public loaded both dashboard views with their packaged Hyper extracts. See the [verification record](reports/Portfolio.md) for limits. No workbook has been published.

## Repository guide

|Path|Contents|
|---|---|
|[data/raw](data/raw) and [data/processed](data/processed)|Synthetic inputs and analytical outputs|
|[scripts](scripts) and [sql](sql)|Generation, validation, database and reporting builds|
|[dashboard](dashboard), [presentation](presentation) and [assets](assets)|Excel, packaged Tableau workbook, management deck and previews|
|[governance](governance/Review.md)|Charter, BRD, PRD, process maps, roadmap, RACI, RAID, stories, traceability, UAT, changes, readiness, benefits, controls and recommendations|
|[docs](docs/dictionary.csv) and [reports](reports)|Investment data dictionary, assurance and [interview notes](reports/Portfolio.md)|
