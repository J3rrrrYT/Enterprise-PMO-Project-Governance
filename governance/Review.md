# Investment platform governance pack
Synthetic scenario • 31 December 2025 • INR • proposed decisions only

## 1. Project charter

The steering committee sponsors a January recovery cycle across 20 projects. The PMO lead owns the review calendar. Product owns release scope. Technology supplies test evidence and Operations owns reconciliation. The committee must decide whether to promote the catalogue changes and whether to release more funds for access controls.

Use the existing INR 166.4m FY25 baseline for comparison only. January funding needs separate approval. Deliver a reconciled exception queue by day 14 and a release decision by day 30. The scope excludes trading, investment advice, live customer data and regulatory certification. Dependencies include an agreed code list, feed availability, test access and named approvers.

## 2. Business requirements document

A portfolio variance of +0.28% conceals 11 overspending projects. A green delivery status also conceals failed tests. A single project score would lead reviewers to approve incomplete work.

|ID|Business need and acceptance evidence|Owner|
|---|---|---|
|BR1|Reconcile every annual allocation to 12 periods to the paisa and show adverse deltas separately. Check project 18 against +INR 978,270.04.|Finance lead|
|BR2|Prevent silent currency replacement. Identify all 38 mismatches by stable code with one disposition per product.|Data steward|
|BR3|Expose incomplete coverage. Reconcile 400 cases to 200 requirements with no orphan or missing scenario.|Test lead|
|BR4|Compare uptake across categories. Reproduce 67.33% using the total exposure denominator.|Product analyst|

Assume a fixed calendar year, monthly account snapshots and a common INR project ledger. Product currencies describe instruments and have no role in project spending. Treat activity on retiring products as continuing service. No subscription-event history is available to prove closure controls.

## 3. Product requirements document

Target users are the product owner making a go/no-go decision, a steward resolving inbound differences and an analyst reviewing engagement. The first release must support project and workstream intersection, separate category selection, traceable case IDs and a downloadable exception list. Default to the full year. Zero matching projects should prompt a filter reset. Acceptance uses the Tableau and Excel checks in the README.

A subsequent operational release should persist old and new values, reviewer, timestamp and reason. Keep the previous approved snapshot available for rollback. Defer row-level permissions and automated case routing until a transactional application is selected. The current files model the evidence for these controls.

## 4. Product roadmap

Use the [ranked backlog](../data/processed/vw_roadmap_priority.csv). Quarter means original target. At year-end 22 of 60 are delivered. A delivered initiative is a component, independent of overall project sign-off. Rank by business value divided by effort, retaining ties and excluding delivered items when assigning capacity.

|Proposed window|Decision|Exit condition|
|---|---|---|
|Week 1|Continue initiative 51, Analytics reporting, value 9 / effort 1.|Demonstrate weighted adoption and document three project 17 failures.|
|Week 2|Keep equally ranked initiative 28 in discovery.|Project 10 has a revised plan for all six overdue milestones.|
|Weeks 3–4|Consider initiative 60, Enterprise reporting, score 8.|Clear project 20 test backlog and confirm capacity after 51.|

## 5. Process maps

The current process is a scenario assumption. The proposed flow separates failed input checks from valid business differences.

```mermaid
flowchart LR
 A[AS IS • Collect extracts] --> B[Compare summaries by hand] --> C[Review project colour] --> D[Request release]
```

```mermaid
flowchart TD
 A[TO BE • Stage monthly snapshot] --> B{Keys and totals valid?}
 B -->|No| C[Stop load and correct source]
 C --> A
 B -->|Yes| D{Currency matches?}
 D -->|No| E[Hold incoming row for steward and independent review]
 E --> A
 D -->|Yes| F[Reconcile tests and budget]
 F --> G{Release gates met?}
 G -->|No| H[Hold release and schedule retest]
 H --> F
 G -->|Yes| I[Record approval and monitor uptake]
```

## 6. Stakeholder RACI

The [80 assignments](../data/raw/stakeholders.csv) give each project one accountable Product stakeholder, one responsible Technology stakeholder, Operations consulted and Controls informed for delivery. For project 1 these are stakeholders 001 through 004 respectively. The following proposed task matrix distinguishes delivery from independent control approval.

|Activity|Product|Technology|Operations|Controls|
|---|---|---|---|---|
|Deliver project|A|R|C|I|
|Reconcile feed|A|C|R|C|
|Review control evidence|C|I|R|A|
|Authorise release|A|R|C|C|

## 7. RAID register

Review [120 entries](../data/raw/raid_register.csv) weekly. Risks need likelihood and impact assessment, issues need corrective action, assumptions need evidence and dependencies need a provider date. Only risks score toward the high-risk KPI. Include mitigating risks until closed.

|Risk|Exposure and owner|Response and closure evidence|
|---|---|---|
|38 · Advisory Platform|3 × 5, Operations Lead, overdue since 12 Sep|Escalate immediately. Require a replayed vendor batch with control totals and reviewer initials.|
|92 · Data Governance|4 × 4, Data Lead, due 2 Jan|Book an alternate approver before the due date. Attach signed stakeholder decision or escalate on expiry.|

## 8. User stories and acceptance criteria

* As a steward I need unmatched identifiers held so an incorrect product cannot overwrite the catalogue. Given an unmapped code, when the batch runs, retain the old row and create a review case. A known code proceeds to currency comparison (requirement 2).
* As an analyst I need adoption weighted by eligibility. Given segments with 1/2 and 9/10 active, display 10/12 or 83.33%. Suppress division when total eligibility is zero (requirement 3).
* As a release owner I need a reproducible block. Given one failed mandatory test, deny promotion and display the test ID. After retest, recalculate all gates before enabling approval (requirement 10).

## 9. Requirements traceability matrix

Join [requirements](../data/raw/requirements.csv) to the [matrix](../data/processed/vw_requirements_traceability.csv) and [tests](../data/raw/uat_tests.csv) by requirement_id. Each project applies ten distinct controls. Implemented denotes code availability. Formal test acceptance requires two passes.

|Business objective|Project 1 requirement|Positive / exception cases|
|---|---|---|
|BR1|9 · Reconcile spend|17 / 18|
|BR2|6 · Check currency|11 / 12|
|BR3|10 · Protect release|19 / 20|
|BR4|3 · Report adoption|5 / 6|

## 10. UAT test plan and results

Use a frozen synthetic snapshot. Require approved or implemented scope and known test data before execution. Keep draft cases unexecuted. For each rule, run one conforming and one invalid input against its acceptance criterion. A correctly rejected invalid input passes. Record actual output, build and reviewer in the proposed evidence log. Assign failures to Technology and retest both paths on the corrected build.

Of 400 planned cases, 286 passed, 44 failed and 70 remain unrun. Executed pass rate is 86.67% (286/330). Planned readiness is 71.50%. Sixteen failures carry high severity. First reproduce test 21 against requirement 11. Require at least 380 passes, zero high-severity failures and all mandatory cases passed. Reconcile remaining unrun cases with Product before sign-off.

## 11. Change requests and decision log

|ID and date|Proposed change or decision|Impact and reviewer|State|
|---|---|---|---|
|CR01 · Dec 31|Add independent currency approval|Steward reviews 38 rows. Controls estimates capacity by Jan 7.|Pending|
|CR02 · Dec 31|Reforecast access controls|Finance to explain +10.87% before any baseline revision.|Pending|
|D01 · Dec 31|Hold broad promotion|Product to revisit after retesting and data sign-off on Jan 30.|Recommended|
|D02 · Dec 31|Prioritise 51 over 28|PMO to confirm staffing and log the revised target for 28.|Recommended|

## 12. Implementation readiness checklist

- [x] Reconcile budget paise, parent keys and test coverage in the synthetic build.
- [ ] Test lead to resolve high-severity defects and meet UAT gates.
- [ ] Steward to reach 98% matches or better and quarantine every unresolved row.
- [ ] Operations to close or secure explicit acceptance of risks 38 and 92.
- [ ] Technology to rehearse restoration of the last approved master and reconcile row totals.
- [ ] Product and Controls to sign the evidence pack and schedule monitoring.

If a post-load control total differs, stop promotion, restore the previous master, reconcile identifiers and reopen the decision. No live migration is represented.

## 13. Adoption and benefits realisation

Pilot ETF onboarding guidance with comparable eligible cohorts. Use 66.81% annual ETF adoption as planning context. Collect a fresh four-week baseline and compare eight-week changes against a holdout. Product should expand only if the pilot gains two percentage points relative to control without a decline in satisfaction or higher processing defects. Cohort identifiers are absent from the current data and must be collected for that experiment.

Operations should track transaction-weighted processing time monthly against 36.65 hours. Target a 10% reduction to 32.99 hours within 90 days while maintaining mean satisfaction at 4.00/5 or above. These are targets. No causal uplift or realised savings are claimed.

## 14. Data governance and operational controls

Use the [product dictionary](../docs/dictionary.csv). Product owns classification. The steward maps codes to five approved types and compares each source snapshot to the master. Internal Master represents an internal comparison extract. Simulated Vendor A and B are fictional. Normalise to INV plus five digits. Compare currency after identifier validation. The synthetic incoming mismatch deliberately explains each review flag.

|Control and cadence|Evidence and action|
|---|---|
|Every load · Data Engineering|Reject missing mandatory fields, duplicate monthly keys, broken links and inconsistent lifecycle or milestone states. Retain [validation output](../reports/validation.csv).|
|Daily · Steward|Isolate disputed incoming values. Record source, code, previous value and reason. Escalate after two business days. Require independent approval before replay.|
|Monthly · Finance|Tie planned paise to approvals. Investigate variance above 5% and escalate above 10%. Never silently restate the baseline.|
|Release · Controls|Check dated evidence and reviewer separation. Retain prior snapshot and require a rollback rehearsal.|

For future lifecycle changes require Product approval from launch to growth, maturity and retirement. Disable new sales at retirement. The model records one stage per product and cannot verify historical transitions. Processing defects are transaction events, separate from reference exceptions.

## 15. Executive insights

Hold broad release. The five red projects all have at least four overdue milestones. Access Controls also exceeds its plan by more than the entire net portfolio variance. Review project-level cost drivers before reallocating. A green rating cannot substitute for test evidence, as project 4 still has a failure.

Resolving 28 of 38 currency differences would bring quality to 490/500, exactly 98%. Start with the eight ETF mismatches, then review the seven Retirement Product differences, ten Closed-End Fund differences and at least three Market-Linked Investment differences. Check the resulting master independently before changing status. Prioritise remediation over an unproven adoption campaign.
