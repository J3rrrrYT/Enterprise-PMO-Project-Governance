"""Validate synthetic inputs and reconcile MySQL exports using independent SQL execution."""
import sqlite3, csv, re
from pathlib import Path
from decimal import Decimal
db=sqlite3.connect(':memory:')
db.create_function("round",2,lambda v,n: None if v is None else float(Decimal(str(v)).quantize(Decimal(1).scaleb(-n),rounding="ROUND_HALF_UP")))
db.execute('pragma foreign_keys=on')
def query(sql):
    return db.execute(sql).fetchall()
def read(p):
    with open(p) as f:
        return list(csv.reader(f))
sql=Path('sql/build_database.sql').read_text()
assert sql=='\n'.join(p.read_text() for p in sorted(Path('sql').glob('0*.sql')))
db.executescript(re.sub(r'^(CREATE DATABASE|USE).*','',sql,flags=re.M).replace('AVG(f.satisfaction_score)','ROUND(AVG(f.satisfaction_score),6)').replace('START TRANSACTION','BEGIN').replace('OR REPLACE VIEW','VIEW').replace('100*','100.0*').replace('business_value_score/','business_value_score*1.0/'))
checks=[]
def check(name,ids,kind='Structural'):
    checks.append([kind,name,'Review' if kind=='Business' and ids else 'Fail' if ids else 'Pass',len(ids),' '.join(str(r[0]) for r in ids)])
def rule(table,condition,desc,kind='Structural'):
    check(table+' / '+desc,query(f'select * from {table} where {condition}'),kind)
def norm(row):
    return tuple('' if v is None else str(round(Decimal(str(v)),4)) if re.fullmatch(r'-?\d+(\.\d+)?',str(v)) else str(v) for v in row)
for t,n in zip('products projects roadmap milestones budgets raid_register stakeholders requirements uat_tests product_performance'.split(),[500,20,60,200,240,120,80,200,400,6000]):
    h,*rows=read(f'data/raw/{t}.csv')
    check(t+' / count and unique key',[] if len(rows)==len(set(r[0] for r in rows))==n else [('count',)])
    check(t+' / required',[r for r in rows if any(not v.strip() and k!='actual_date' for k,v in zip(h,r))])
    check(t+' / CSV vs inserts',[] if [norm(r) for r in rows]==[norm(r) for r in query('select * from '+t+' order by 1')] else [('difference',)])
check('All eight foreign keys',query('pragma foreign_key_check'))
for t,k in [('budgets','project_id'),('product_performance','product_id')]:
    check(t+' / monthly coverage',query(f"select {k} from {t} group by 1 having count(distinct reporting_month)<>12"))
    rule(t,"reporting_month not between '2025-01-01' and '2025-12-01' or strftime('%d',reporting_month) is not '01'",'calendar')
for t in ('projects','budgets'):
    rule(t,"ledger_currency<>'INR'",'ledger currency')
rule('budgets','planned_cost<=0 or actual_cost<0','cost signs')
check('Approved vs planned paise',query('select project_id from budgets join projects using(project_id) group by 1 having sum(round(planned_cost*100))<>approved_budget*100'))
rule('milestones',"""planned_date not between '2025-01-01' and '2025-12-31' or actual_date>'2025-12-31' or actual_date<'2025-01-01' or status<>case when actual_date is not null then 'Completed' when planned_date<'2025-12-31' then 'Overdue' else 'Pending' end""",'dates and status')
rule('products',"""product_type not in ('Mutual Fund','ETF','Closed-End Fund','Retirement Product','Market-Linked Investment') or lifecycle_stage not in ('Launch','Growth','Maturity','Retirement') or risk_category not in ('Low','Medium','High') or currency not in ('USD','EUR','GBP','INR') or reference_source not in ('Internal Master','Simulated Vendor A','Simulated Vendor B')""",'domains')
rule('products',"""feed_code<>printf('INV%05d',product_id) or quality_status<>case when currency=feed_currency then 'Validated' else 'Review Required' end""",'feed reconciliation logic')
rule('roadmap',"""lifecycle_phase<>case status when 'Delivered' then 'Measurement' when 'Planned' then 'Discovery' when 'In Progress' then 'Development' else '?' end or business_value_score not between 1 and 10 or effort_score not between 1 and 10""",'stage and scoring')
rule('product_performance','eligible_users<=0 or active_users not between 0 and eligible_users or data_exceptions not between 0 and transactions or avg_processing_hours<=0 or satisfaction_score not between 1 and 5','adoption and operational bounds')
rule('raid_register','probability not between 1 and 5 or impact not between 1 and 5 or date(target_date) is null','score and due date')
check('RACI per project',query("select project_id from stakeholders group by 1 having count(distinct raci_role)<>4 or sum(raci_role='Accountable')<>1 or sum(raci_role='Responsible')<>1"))
check('Distinct project requirements',query('select project_id from requirements group by 1 having count(distinct requirement_text)<>10'))
check('Scenario pair per requirement',query("""select requirement_id from requirements left join uat_tests using(requirement_id) group by 1 having count(test_id)<>2 or count(distinct test_scenario)<>2 or sum(status='Draft' and test_result<>'Not Run')>0"""))
for t,c in [('products','currency<>feed_currency'),('milestones',"status='Overdue'"),('vw_budget_variance','cost_variance>0'),('uat_tests',"test_result='Fail'"),('uat_tests',"test_result='Not Run'"),('raid_register',"record_type='Risk' and status<>'Closed' and impact*probability>=15")]:
    rule(t,c,c,'Business')
for (v,) in query("select name from sqlite_master where type='view'"):
    rows=read('data/processed/'+v+'.csv')
    a=set(map(norm,rows[1:]))
    b=set(map(norm,query('select * from '+v)))
    if a!=b: print(a^b)
    check(v+' / export parity',list(a^b) or ([] if len(a)==len(rows)-1 else [('duplicate',)]))
with open('reports/validation.csv','w') as f:
    csv.writer(f,lineterminator='\n').writerows([['class','check','result','exceptions','keys'],*checks])
print(len(checks),'checks')
for r in checks:
    if r[2]!='Pass': print(r[:4])
assert not any(r[2]=='Fail' for r in checks)
