# Tableau Public · FY 2025 synthetic portfolio

Open [Enterprise_PMO_Analytics.twbx](Enterprise_PMO_Analytics.twbx) in Tableau Public. Both Hyper extracts and the matching CSV snapshots are included. No database login or publishing step is needed.

## Enterprise PMO & Project Governance

1. Choose the dashboard tab with this title. The six worksheets use [vw_delivery](../data/processed/vw_delivery.csv), one row per project.
2. Check Projects by health for 5 Red, 10 Amber and 5 Green. Select the Red mark. The other views should reflect the five red projects. Click empty space to clear the selection.
3. Select Technology in Actual less plan. Expect 4 projects, three amber and one green. Clear the selection before switching tabs.
4. Read signed variance as the sum of actual less planned INR. Positive means over plan. The full year totals INR 468,505.08 above plan. Completion divides completed by planned milestones, including late completions. The full year is 151/200. Open high risks exclude closed items and require probability times impact of at least 15. Readiness divides passes by all tests including unrun cases, giving 286/400. There are 49 overdue milestones.

## Investment Product Performance

1. Switch to this dashboard tab. The six views use [vw_product_operations](../data/processed/vw_product_operations.csv), one row per category and month.
2. Select ETF on the adoption bars. Check 66.81% adoption and 90.80% matched references. The monthly trend should reflect ETF only. Clear the mark.
3. Click a month on the line to review that month across categories. Clear it to restore all 12 months. The quality snapshot repeats by month and cannot show historic quality movement.
4. Adoption uses total active divided by total eligible exposures. The full-year ratio is 67.33%. Quality uses clean observations divided by total observations (92.40%). Processing hours divide total transaction hours by volume (36.65). Satisfaction divides summed ratings by observations (4.00/5). Volume sums transactions.

## Maintenance

Run the Hyper build in the [README](../README.md) to replace both extracts after refreshing the SQL exports. The build compares each reopened extract to every source row before packaging. If an earlier draft is open, close that draft without saving and reopen the current package. Use Dashboard → Export Image where available to save a native view after clearing selections.

The Mac Tableau Public application successfully loaded the package and queried the delivery extract. A temporary copy with the second tab selected on startup verified the product extract. Each dashboard produced six visual models. The click-through checks above remain manual.
