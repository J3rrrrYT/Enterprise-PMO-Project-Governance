USE enterprise_pmo;

CREATE OR REPLACE VIEW vw_budget_variance AS
SELECT p.project_id, p.project_name, p.workstream,
       SUM(b.planned_cost) AS planned_cost,
       SUM(b.actual_cost) AS actual_cost,
       SUM(b.actual_cost-b.planned_cost) AS cost_variance,
       ROUND(100*SUM(b.actual_cost-b.planned_cost)/
       NULLIF(SUM(b.planned_cost),0),2) AS variance_pct, MAX(p.ledger_currency) AS ledger_currency
FROM projects p
JOIN budgets b USING(project_id)
GROUP BY p.project_id,p.project_name,p.workstream;

CREATE OR REPLACE VIEW vw_milestone_performance AS
SELECT project_id,
       COUNT(*) AS total_milestones,
       SUM(status='Completed') AS completed,
       SUM(status='Overdue') AS overdue,
       SUM(actual_date<=planned_date) AS on_time,
       ROUND(100*SUM(status='Completed')/COUNT(*),2)
       AS completion_pct
FROM milestones GROUP BY project_id;

CREATE OR REPLACE VIEW vw_raid_exposure AS
SELECT project_id,
       SUM(status<>'Closed') AS open_items,
       SUM(record_type='Risk' AND status<>'Closed'
           AND probability*impact>=15) AS high_risks
FROM raid_register GROUP BY project_id;

CREATE OR REPLACE VIEW vw_product_adoption AS
SELECT p.product_type, f.reporting_month,
       SUM(f.eligible_users) AS eligible_user_counts,
       SUM(f.active_users) AS active_user_counts,
       ROUND(100*SUM(f.active_users)/
       NULLIF(SUM(f.eligible_users),0),2) AS adoption_pct,
       SUM(f.transactions) AS transactions,
       ROUND(AVG(f.satisfaction_score),2) AS avg_satisfaction
FROM product_performance f
JOIN products p USING(product_id)
GROUP BY p.product_type,f.reporting_month;

CREATE OR REPLACE VIEW vw_reference_data_quality AS
SELECT product_type, reference_source,
       COUNT(*) AS total_products,
       SUM(quality_status='Validated') AS validated,
       SUM(quality_status='Review Required') AS exceptions,
       ROUND(100*SUM(quality_status='Validated')/
       COUNT(*),2) AS quality_pct
FROM products GROUP BY product_type,reference_source;

CREATE OR REPLACE VIEW vw_uat_readiness AS
SELECT r.project_id,
       COUNT(t.test_id) AS total_tests,
       SUM(t.test_result='Pass') AS passed,
       SUM(t.test_result='Fail') AS failed,
       SUM(t.test_result='Not Run') AS not_run,
       ROUND(100*SUM(t.test_result='Pass')/
       COUNT(t.test_id),2) AS pass_pct
FROM requirements r
JOIN uat_tests t USING(requirement_id)
GROUP BY r.project_id;

CREATE OR REPLACE VIEW vw_roadmap_priority AS
SELECT *,
       ROUND(business_value_score/
       NULLIF(effort_score,0),2) AS priority_score,
       DENSE_RANK() OVER (
           ORDER BY business_value_score/
           NULLIF(effort_score,0) DESC
       ) AS priority_rank
FROM roadmap;

CREATE OR REPLACE VIEW vw_project_health AS
SELECT b.*,m.completion_pct,m.overdue,
       r.high_risks,u.pass_pct,
       CASE
           WHEN b.variance_pct>10 OR r.high_risks>=3
                OR m.overdue>=4 THEN 'Red'
           WHEN b.variance_pct>5 OR r.high_risks>=1
                OR m.overdue>=2 THEN 'Amber'
           ELSE 'Green'
       END AS rag_status
FROM vw_budget_variance b
JOIN vw_milestone_performance m USING(project_id)
JOIN vw_raid_exposure r USING(project_id)
JOIN vw_uat_readiness u USING(project_id);

CREATE OR REPLACE VIEW vw_monthly_product_trends AS
SELECT *,
       adoption_pct-LAG(adoption_pct) OVER (
           PARTITION BY product_type
           ORDER BY reporting_month
       ) AS adoption_change_pp
FROM vw_product_adoption;

CREATE OR REPLACE VIEW vw_requirements_traceability AS
SELECT r.requirement_id,r.project_id,
       r.requirement_text,r.status,
       COUNT(t.test_id) AS total_tests,
       SUM(t.test_result='Pass') AS passed_tests
FROM requirements r
LEFT JOIN uat_tests t USING(requirement_id)
GROUP BY r.requirement_id,r.project_id,
         r.requirement_text,r.status;

CREATE OR REPLACE VIEW vw_delivery AS
WITH progress AS (
 SELECT project_id, COUNT(*) AS initiatives, SUM(status='Delivered') AS delivered
 FROM roadmap GROUP BY project_id
)
SELECT h.project_id,h.project_name,h.workstream,h.planned_cost,h.actual_cost,
 h.cost_variance,h.variance_pct,h.completion_pct,h.overdue,h.high_risks,
 h.pass_pct,h.rag_status,m.total_milestones,m.completed,m.on_time,r.open_items,
 u.total_tests,u.passed,u.failed,u.not_run,p.initiatives,p.delivered,h.ledger_currency
FROM vw_project_health h JOIN progress p USING(project_id)
JOIN vw_milestone_performance m USING(project_id)
JOIN vw_uat_readiness u USING(project_id)
JOIN vw_raid_exposure r USING(project_id);

CREATE OR REPLACE VIEW vw_product_operations AS
SELECT p.product_type,f.reporting_month,COUNT(*) AS observations,
 SUM(f.active_users) AS active, SUM(f.eligible_users) AS eligible,
 SUM(f.transactions) AS volume, SUM(f.data_exceptions) AS defects,
 SUM(f.transactions*f.avg_processing_hours) AS processing_hours,
 SUM(f.satisfaction_score) AS score_sum,
 SUM(p.quality_status='Validated') AS clean
FROM products p JOIN product_performance f USING(product_id)
GROUP BY p.product_type,f.reporting_month;
