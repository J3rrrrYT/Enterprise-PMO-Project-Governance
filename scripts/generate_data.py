import csv
import random
from pathlib import Path
from datetime import date, timedelta

random.seed(42)
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/raw"
SQL = ROOT / "sql"
DATA.mkdir(parents=True, exist_ok=True)
SQL.mkdir(exist_ok=True)

tables = {}
counts = {}
start = date(2025, 1, 1)
as_of = date(2025, 12, 31)

def save(name, schema, rows):
    rows = list(rows)
    columns = [c.split()[0] for c in schema]
    assert all(len(r) == len(columns) for r in rows)
    assert len({r[0] for r in rows}) == len(rows)
    if name in ("projects", "budgets"):
        schema += ["ledger_currency CHAR(3) NOT NULL"]
        columns += ["ledger_currency"]
        rows = [(*r, "INR") for r in rows]
    if name == "products":
        schema += ["feed_code VARCHAR(12)", "feed_currency VARCHAR(3)"]
        columns += ["feed_code", "feed_currency"]
        rows = [(*r, f"INV{r[0]:05}", r[3] if r[7]=="Validated"
                 else ("EUR" if r[3]=="USD" else "USD")) for r in rows]
    if name == "roadmap":
        phases = {"Delivered":"Measurement", "Planned":"Discovery", "In Progress":"Development"}
        rows = [(i,j,names[j-1]+" / "+["Mapping","Controls","Reporting"][(i-1)%3],
                 q,phases[t],t,v,e) for i,j,_,q,_,t,v,e in rows]
    if name == "requirements":
        rules = [
            ("Validate mandatory fields","Reject blank identifiers and record the field name"),
            ("Match vendor identifiers","Route unknown codes to review before publication"),
            ("Report adoption","Divide total active by eligible and suppress a zero denominator"),
            ("Capture approval","Store reviewer and time, reject self approval"),
            ("Route exceptions","Assign an owner and block unassigned cases"),
            ("Check currency","Quarantine mismatches and accept matching ISO codes"),
            ("Prevent duplicates","Reject a second load of the same batch key"),
            ("Control retirement","Block new subscriptions while retaining servicing history"),
            ("Reconcile spend","Flag actual above plan and retain the signed difference"),
            ("Protect release","Block promotion if any mandatory case fails")]
        rows = [(i,j,rules[(i-1)%10][0],priority,state,rules[(i-1)%10][1])
                for i,j,_,priority,state,_ in rows]
    if name == "product_performance":
        rows = [(i,j,m,n,a,v,h,min(x,v),sat) for i,j,m,n,a,v,h,x,sat in rows]
    with (DATA / f"{name}.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(rows)
    tables[name] = (schema, rows)
    counts[name] = len(rows)
    print(f"{name}: {len(rows):,} records")

# 1. Investment product reference data
types = [
    "Mutual Fund", "ETF", "Closed-End Fund",
    "Market-Linked Investment", "Retirement Product"
]

save("products", [
    "product_id INT PRIMARY KEY",
    "product_name VARCHAR(100)",
    "product_type VARCHAR(50)",
    "currency VARCHAR(3)",
    "risk_category VARCHAR(20)",
    "lifecycle_stage VARCHAR(30)",
    "reference_source VARCHAR(50)",
    "quality_status VARCHAR(20)"
], [
    (i, f"Synthetic Investment Product {i:04}",
     random.choice(types),
     random.choice(["USD", "INR", "GBP", "EUR"]),
     random.choice(["Low", "Medium", "High"]),
     random.choice(["Launch", "Growth", "Maturity", "Retirement"]),
     random.choice(["Internal Master", "Simulated Vendor A",
                    "Simulated Vendor B"]),
     random.choices(["Validated", "Review Required"],
                    weights=[94, 6])[0])
    for i in range(1, 501)
])

# 2. Project portfolio
names = [
    "Investment Reference Data Standardisation",
    "ETF Product Platform Enhancement",
    "Client Onboarding Transformation",
    "Data Quality Control Automation",
    "Mutual Fund Reference Data Integration",
    "Portfolio Reporting Modernisation",
    "Advisory Platform Enhancement",
    "Operational Risk Dashboard",
    "Product Lifecycle Optimisation",
    "Retirement Product Integration",
    "Client Account Services Automation",
    "Regulatory Reporting Improvement",
    "Vendor Data Reconciliation",
    "Investment Product Catalogue",
    "Digital Client Journey Improvement",
    "Data Governance Framework",
    "Product Performance Analytics",
    "Platform Access Controls",
    "Workflow Process Simplification",
    "Enterprise Reporting Automation"
]

projects = []
for i, name in enumerate(names, 1):
    budget = random.randint(20, 150) * 100000
    projects.append((
        i, name,
        random.choice(["Data", "Product", "Operations",
                       "Technology", "Controls"]),
        budget,
        random.choice(["High", "Medium", "Low"])
    ))

save("projects", [
    "project_id INT PRIMARY KEY",
    "project_name VARCHAR(150)",
    "workstream VARCHAR(30)",
    "approved_budget DECIMAL(16,2)",
    "priority VARCHAR(20)"
], projects)

# 3. Product roadmap
save("roadmap", [
    "initiative_id INT PRIMARY KEY",
    "project_id INT",
    "initiative_name VARCHAR(100)",
    "quarter VARCHAR(10)",
    "lifecycle_phase VARCHAR(30)",
    "status VARCHAR(30)",
    "business_value_score INT",
    "effort_score INT",
    "FOREIGN KEY (project_id) REFERENCES projects(project_id)"
][:8], [
    (i, (i-1)//3+1,
     f"Platform Enhancement Initiative {i:03}",
     f"2025-Q{random.randint(1,4)}",
     random.choice(["Discovery", "Design", "Development",
                    "Testing", "Release", "Measurement"]),
     random.choice(["Planned", "In Progress", "Delivered"]),
     random.randint(1, 10),
     random.randint(1, 10))
    for i in range(1, 61)
])

# 4. Milestone tracker
milestones = []
for i in range(1, 201):
    planned = start + timedelta(days=random.randint(15, 364))
    actual = None
    if random.random() < 0.8:
        candidate = planned + timedelta(days=random.randint(-10, 35))
        if candidate <= as_of:
            actual = candidate
    status = (
        "Completed" if actual else
        "Overdue" if planned < as_of else "Pending"
    )
    milestones.append((
        i, (i-1)//10+1, f"Milestone {i:03}",
        planned, actual, status
    ))

save("milestones", [
    "milestone_id INT PRIMARY KEY",
    "project_id INT",
    "milestone_name VARCHAR(100)",
    "planned_date DATE",
    "actual_date DATE",
    "status VARCHAR(20)"
], milestones)

# 5. Monthly project budgets
budgets = []
for p in projects:
    monthly = round(p[3]/12, 2)
    for m in range(1, 13):
        planned = monthly if m < 12 else round(p[3]-monthly*11, 2)
        actual = round(planned*random.uniform(0.75, 1.25), 2)
        budgets.append((
            len(budgets)+1, p[0], f"2025-{m:02}-01",
            planned, actual
        ))

save("budgets", [
    "budget_id INT PRIMARY KEY",
    "project_id INT",
    "reporting_month DATE",
    "planned_cost DECIMAL(16,2)",
    "actual_cost DECIMAL(16,2)"
], budgets)

# 6. RAID register
save("raid_register", [
    "raid_id INT PRIMARY KEY",
    "project_id INT",
    "record_type VARCHAR(20)",
    "description VARCHAR(150)",
    "probability INT",
    "impact INT",
    "status VARCHAR(20)",
    "owner VARCHAR(50)",
    "target_date DATE"
], [
    (i, (i-1)//6+1,
     random.choice(["Risk", "Assumption", "Issue", "Dependency"]),
     random.choice([
         "Reference data mapping discrepancy",
         "Delayed stakeholder approval",
         "Vendor feed validation dependency",
         "Incomplete acceptance criteria",
         "Resource availability constraint",
         "Operational control review"
     ]),
     random.randint(1,5), random.randint(1,5),
     random.choice(["Open", "Mitigating", "Closed"]),
     random.choice(["Product Lead", "Data Lead",
                    "Operations Lead", "Technology Lead"]),
     start + timedelta(days=random.randint(30,400)))
    for i in range(1,121)
])

# 7. Stakeholder directory
save("stakeholders", [
    "stakeholder_id INT PRIMARY KEY",
    "project_id INT",
    "stakeholder_name VARCHAR(50)",
    "function_name VARCHAR(30)",
    "region VARCHAR(20)",
    "raci_role VARCHAR(20)"
], [
    (i, (i-1)//4+1, f"Stakeholder {i:03}",
     ["Product", "Technology", "Operations", "Controls"][(i-1)%4],
     random.choice(["APAC", "EMEA", "Americas"]),
     ["Accountable", "Responsible", "Consulted", "Informed"][(i-1)%4])
    for i in range(1,81)
])

# 8. Business requirements
requirements = []
for i in range(1,201):
    requirements.append((
        i, (i-1)//10+1,
        random.choice([
            "Validate mandatory reference data fields",
            "Reconcile product identifiers across sources",
            "Provide product performance reporting",
            "Maintain auditable approval records",
            "Enable controlled workflow exception handling"
        ]),
        random.choice(["Must Have", "Should Have", "Could Have"]),
        random.choices(["Draft", "Approved", "Implemented"], weights=[1,3,6])[0],
        "Expected output matches approved specification"
    ))

save("requirements", [
    "requirement_id INT PRIMARY KEY",
    "project_id INT",
    "requirement_text VARCHAR(200)",
    "priority VARCHAR(20)",
    "status VARCHAR(20)",
    "acceptance_criteria VARCHAR(200)"
], requirements)

# 9. UAT traceability
save("uat_tests", [
    "test_id INT PRIMARY KEY",
    "requirement_id INT",
    "test_scenario VARCHAR(100)",
    "test_result VARCHAR(20)",
    "severity VARCHAR(20)"
], [
    (i, (i-1)//2+1,
     ["Positive Scenario", "Exception Scenario"][(i-1)%2],
     random.choices(["Pass", "Fail", "Not Run"],
                    weights=[80,10,10])[0]
     if requirements[(i-1)//2][4] != "Draft" else "Not Run",
     random.choice(["High", "Medium", "Low"]))
    for i in range(1,401)
])

# 10. Product performance
performance = []
for p in range(1,501):
    for m in range(1,13):
        users = random.randint(100,5000)
        active = int(users*random.uniform(0.4,0.95))
        performance.append((
            len(performance)+1, p, f"2025-{m:02}-01",
            users, active,
            random.randint(10,1000),
            round(random.uniform(1,72),2),
            random.randint(0,25),
            round(random.uniform(3,5),2)
        ))

save("product_performance", [
    "performance_id INT PRIMARY KEY",
    "product_id INT",
    "reporting_month DATE",
    "eligible_users INT",
    "active_users INT",
    "transactions INT",
    "avg_processing_hours DECIMAL(10,2)",
    "data_exceptions INT",
    "satisfaction_score DECIMAL(4,2)"
], performance)

# Generate SQL schema and reproducible inserts
foreign_keys = {
    "roadmap": ("project_id", "projects", "project_id"),
    "milestones": ("project_id", "projects", "project_id"),
    "budgets": ("project_id", "projects", "project_id"),
    "raid_register": ("project_id", "projects", "project_id"),
    "stakeholders": ("project_id", "projects", "project_id"),
    "requirements": ("project_id", "projects", "project_id"),
    "uat_tests": ("requirement_id", "requirements", "requirement_id"),
    "product_performance": ("product_id", "products", "product_id")
}

schema_sql = [
    "CREATE DATABASE IF NOT EXISTS enterprise_pmo;",
    "USE enterprise_pmo;"
]

for name in reversed(tables):
    schema_sql.append(f"DROP TABLE IF EXISTS {name};")

for name, (schema, rows) in tables.items():
    definitions = list(schema)
    if name in foreign_keys:
        col, parent, key = foreign_keys[name]
        definitions.append(
            f"FOREIGN KEY ({col}) REFERENCES {parent}({key})"
        )
    schema_sql.append(
        f"CREATE TABLE {name} (\n" +
        ",\n".join(definitions) + "\n);"
    )

(SQL/"01_schema.sql").write_text("\n\n".join(schema_sql))

def literal(v):
    if v is None:
        return "NULL"
    if isinstance(v, (int,float)):
        return str(v)
    return "'" + str(v).replace("'", "''") + "'"

insert_sql = ["USE enterprise_pmo;", "START TRANSACTION;"]

for name, (_, rows) in tables.items():
    for offset in range(0,len(rows),500):
        values = [
            "(" + ",".join(map(literal,r)) + ")"
            for r in rows[offset:offset+500]
        ]
        insert_sql.append(
            f"INSERT INTO {name} VALUES\n" +
            ",\n".join(values) + ";"
        )

insert_sql.append("COMMIT;")
(SQL/"02_insert_data.sql").write_text("\n".join(insert_sql))

assert sum(counts.values()) == 7820
assert all(r[4] <= r[3] for r in performance)

print("\nTOTAL RECORDS:", sum(counts.values()))
print("CSV datasets generated successfully.")
print("SQL schema and insert scripts generated.")

(SQL/"build_database.sql").write_text("\n".join((SQL/f).read_text() for f in
    ["01_schema.sql","02_insert_data.sql","03_analytical_views.sql"]))
