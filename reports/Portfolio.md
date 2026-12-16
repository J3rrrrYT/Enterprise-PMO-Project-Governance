# Synthetic portfolio project · delivery notes

## Assurance

The [README](../README.md) records the ten table counts, calculated KPIs, build instructions and application checks. The [CSV report](validation.csv) records 60 passing structural checks, zero structural failures and six business exception groups. The working MySQL test used an isolated instance. The original server requires terminal authentication. The independent Excel tests covered 35 formulas, 126 project and workstream intersections, six category choices, eight chart references and ten cached headlines. Quick Look rendered all ten slides for inspection. No overlapping text or clipping was visible. Browser interactions in Excel Online and native PowerPoint rendering were not tested.

Tableau Public successfully opened the corrected package. Its local logs confirmed successful workbook loading, a Hyper connection and six visual models for delivery. A temporary copy differing only in the selected startup dashboard confirmed another six visual models and the second Hyper connection. Both extracts were reopened and reconciled against 20 delivery rows and 60 category-month rows. Dashboard filter clicks remain manual. The two README dashboard images are analytical illustrations. The slide screenshot comes from Quick Look. Follow the [Tableau guide](../dashboard/Tableau.md) for both dashboards.

The ten original views are vw_budget_variance, vw_milestone_performance, vw_raid_exposure, vw_product_adoption, vw_reference_data_quality, vw_uat_readiness, vw_roadmap_priority, vw_project_health, vw_monthly_product_trends and vw_requirements_traceability. The additions are vw_delivery and vw_product_operations.

## CV bullets

- Built a synthetic financial services portfolio model with 7,820 records across 10 MySQL tables and 12 analytical views.
- Developed a 17-sheet Excel dashboard with eight charts and three filters to assess 20 projects against INR 166.4m in simulated approvals.
- Traced 200 requirements to 400 UAT cases and identified 38 reference mismatches across 500 synthetic investment products.

## 60-second explanation

I built a synthetic investment platform review to answer a steering committee question. Could a portfolio that was only 0.28% over budget safely release its next set of changes? I generated 7,820 records and used MySQL to combine delivery, finance and test evidence at project level. I kept product activity separate so the monthly observations would never multiply project spending. I then built an Excel dashboard and checked the SQL exports against an independent calculation. The key finding was that one project alone exceeded its budget by more than the net portfolio overrun. Only 71.5% of planned tests had passed, and 38 product currencies disagreed with the incoming feed. I recommended holding the release, retesting high-severity failures and assigning the currency exceptions to stewards. The project shows how I turn data checks into specific decisions and measurable conditions for approval.

## Interview questions

**How did you prevent double counting?** I aggregated budgets, milestones, risks and tests to project level before joining. I compared the resulting planned total with approved funding to the paisa.

**Why use 71.5% for readiness?** All 400 planned cases matter to release confidence. The 286 passes represent 86.67% of executed cases, which leaves 70 unrun cases outside that denominator.

**How can a clean validation report coexist with 38 discrepancies?** The comparison rules worked correctly. The incoming currencies were deliberately different and every affected record was flagged for review.

**How did you prioritise tied initiatives?** Initiatives 51 and 28 each scored nine. I favoured continuing 51 because its project was green while the project behind 28 had six overdue milestones. Release still requires testing.

**What would you improve with real data?** I would collect dated product-stage changes, survey response counts and anonymised cohort identifiers to measure lifecycle compliance, weight ratings by responses and test onboarding changes against a holdout.
