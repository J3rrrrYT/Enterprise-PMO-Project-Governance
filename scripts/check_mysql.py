"""Read-only comparison against local synthetic CSVs. Run from repo root."""
import csv, sys, subprocess, re
from pathlib import Path
cmd=['/usr/local/mysql/bin/mysql','--no-defaults','-uroot','-B','enterprise_pmo']
cmd += ['--socket='+sys.argv[1]] if len(sys.argv)>1 else ['-p']
files=sorted(Path('data/raw').glob('*.csv'))
views=re.findall(r'CREATE OR REPLACE VIEW (\w+)',Path('sql/03_analytical_views.sql').read_text())
names=[p.stem for p in files]+views
sql='SHOW FULL TABLES;\n'+''.join(f"SELECT 'BEGIN_{n}'; SELECT * FROM {n};\n" for n in names)
result=subprocess.run(cmd,input=sql,text=True,stdout=subprocess.PIPE,check=True).stdout.splitlines()
from decimal import Decimal
def normalize(v):
    return str(Decimal(v).normalize()) if re.fullmatch(r'-?\d+(\.\d+)?',v) else '' if v=='NULL' else v
def compare(rows):
    return sorted(tuple(map(normalize,r)) for r in rows)
for i,n in enumerate(names):
    assert n+'\t'+('VIEW' if n in views else 'BASE TABLE') in result
    start=result.index('BEGIN_'+n)+2
    end=result.index('BEGIN_'+names[i+1]) if i+1<len(names) else len(result)
    rows=[r.split('\t') for r in result[start:end]]
    path=Path('data/processed' if n in views else 'data/raw')/(n+'.csv')
    if n in views and len(sys.argv)>1:
        path.parent.mkdir(exist_ok=True)
        with path.open('w') as f:
            csv.writer(f,lineterminator='\n').writerows([[normalize(v) if v=='NULL' else v for v in r] for r in rows])
    with path.open() as f:
        expected=list(csv.reader(f))
    assert expected[0]==rows[0] and compare(expected[1:])==compare(rows[1:]),n
    print(n,len(rows)-1)
