CREATE DATABASE IF NOT EXISTS enterprise_pmo;

USE enterprise_pmo;

DROP TABLE IF EXISTS product_performance;

DROP TABLE IF EXISTS uat_tests;

DROP TABLE IF EXISTS requirements;

DROP TABLE IF EXISTS stakeholders;

DROP TABLE IF EXISTS raid_register;

DROP TABLE IF EXISTS budgets;

DROP TABLE IF EXISTS milestones;

DROP TABLE IF EXISTS roadmap;

DROP TABLE IF EXISTS projects;

DROP TABLE IF EXISTS products;

CREATE TABLE products (
product_id INT PRIMARY KEY,
product_name VARCHAR(100),
product_type VARCHAR(50),
currency VARCHAR(3),
risk_category VARCHAR(20),
lifecycle_stage VARCHAR(30),
reference_source VARCHAR(50),
quality_status VARCHAR(20),
feed_code VARCHAR(12),
feed_currency VARCHAR(3)
);

CREATE TABLE projects (
project_id INT PRIMARY KEY,
project_name VARCHAR(150),
workstream VARCHAR(30),
approved_budget DECIMAL(16,2),
priority VARCHAR(20),
ledger_currency CHAR(3) NOT NULL
);

CREATE TABLE roadmap (
initiative_id INT PRIMARY KEY,
project_id INT,
initiative_name VARCHAR(100),
quarter VARCHAR(10),
lifecycle_phase VARCHAR(30),
status VARCHAR(30),
business_value_score INT,
effort_score INT,
FOREIGN KEY (project_id) REFERENCES projects(project_id)
);

CREATE TABLE milestones (
milestone_id INT PRIMARY KEY,
project_id INT,
milestone_name VARCHAR(100),
planned_date DATE,
actual_date DATE,
status VARCHAR(20),
FOREIGN KEY (project_id) REFERENCES projects(project_id)
);

CREATE TABLE budgets (
budget_id INT PRIMARY KEY,
project_id INT,
reporting_month DATE,
planned_cost DECIMAL(16,2),
actual_cost DECIMAL(16,2),
ledger_currency CHAR(3) NOT NULL,
FOREIGN KEY (project_id) REFERENCES projects(project_id)
);

CREATE TABLE raid_register (
raid_id INT PRIMARY KEY,
project_id INT,
record_type VARCHAR(20),
description VARCHAR(150),
probability INT,
impact INT,
status VARCHAR(20),
owner VARCHAR(50),
target_date DATE,
FOREIGN KEY (project_id) REFERENCES projects(project_id)
);

CREATE TABLE stakeholders (
stakeholder_id INT PRIMARY KEY,
project_id INT,
stakeholder_name VARCHAR(50),
function_name VARCHAR(30),
region VARCHAR(20),
raci_role VARCHAR(20),
FOREIGN KEY (project_id) REFERENCES projects(project_id)
);

CREATE TABLE requirements (
requirement_id INT PRIMARY KEY,
project_id INT,
requirement_text VARCHAR(200),
priority VARCHAR(20),
status VARCHAR(20),
acceptance_criteria VARCHAR(200),
FOREIGN KEY (project_id) REFERENCES projects(project_id)
);

CREATE TABLE uat_tests (
test_id INT PRIMARY KEY,
requirement_id INT,
test_scenario VARCHAR(100),
test_result VARCHAR(20),
severity VARCHAR(20),
FOREIGN KEY (requirement_id) REFERENCES requirements(requirement_id)
);

CREATE TABLE product_performance (
performance_id INT PRIMARY KEY,
product_id INT,
reporting_month DATE,
eligible_users INT,
active_users INT,
transactions INT,
avg_processing_hours DECIMAL(10,2),
data_exceptions INT,
satisfaction_score DECIMAL(4,2),
FOREIGN KEY (product_id) REFERENCES products(product_id)
);