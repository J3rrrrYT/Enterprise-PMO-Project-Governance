import re,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from pptx import Presentation
from openpyxl import load_workbook
from openpyxl.formula import Tokenizer
from openpyxl.utils import range_boundaries
from validate import query
x=Path('dashboard/Enterprise_PMO_Dashboard.xlsx')
p=Path('presentation/Enterprise_PMO_Executive_Review.pptx')
for file in [x,p]:
    with zipfile.ZipFile(file) as z:
        assert z.testzip() is None
        for n in z.namelist():
            if n.endswith(('.xml','.rels')):
                ET.fromstring(z.read(n))
                assert b'#REF!' not in z.read(n)
wb=load_workbook(x)
d=wb.worksheets[0]
assert len(wb.sheetnames)==17 and len(d._charts)==8 and len(d.data_validations.dataValidation)==3
def verify_ref(ref):
    sheet,_,address=ref.rpartition('!')
    ws=wb[sheet.strip("'")] if sheet else d
    a,b,c,e=range_boundaries(address)
    assert c<=ws.max_column and e<=ws.max_row and ws.cell(b,a).value is not None and ws.cell(e,c).value is not None,ref
for val in d.data_validations.dataValidation:
    verify_ref(val.formula1.lstrip('='))
for chart in d._charts:
    for s in chart.series:
        verify_ref((s.cat.strRef or s.cat.numRef).f)
        verify_ref(s.val.numRef.f)
        assert s.val.numRef.numCache.ptCount>0
count=0
for row in d:
    for cell in row:
        if cell.data_type=='f':
            count+=1
            tokens=Tokenizer(cell.value).items
            for t in tokens:
                if t.subtype=='RANGE': verify_ref(t.value)
assert count==35,count
cached=load_workbook(x,data_only=True).worksheets[0]
for addr,v in zip('A8 D8 G8 J8 M8 A11 D11 G11 J11 M11'.split(),[20,166400000,166868505.08,468505.08,5,.755,2,.715,.67329453278,.924]):
    assert abs(cached[addr].value-v)<.00001,addr
deck=Presentation(p)
assert len(deck.slides)==10
for slide in deck.slides:
    boxes=[]
    for a in slide.shapes:
        assert 0<=a.left<=deck.slide_width-a.width and 0<=a.top<=deck.slide_height-a.height
        if a.has_text_frame and a.text:
            for b in boxes:
                assert a.left+a.width<=b.left or a.left>=b.left+b.width or a.top+a.height<=b.top or a.top>=b.top+b.height,(a.text,b.text)
            boxes.append(a)
    assert 'SYNTHETIC' in boxes[0].text
for doc in Path('.').rglob('*.md'):
    for href in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
        if not href.startswith('https:'): assert (doc.parent/href.split('#')[0]).exists(),href
assert query("select count(*) from uat_tests where test_result='Fail' and severity='High'")==[(16,)]
assert query("select count(*) from vw_delivery where rag_status='Red' and overdue>=4")==[(5,)]
assert query("select sum(exceptions) from vw_reference_data_quality group by product_type order by product_type")==[(10,),(8,),(8,),(5,),(7,)]
print('Office structures, formula and chart ranges, cached KPIs, text bounds, selected governance totals and local links passed.')

# Independent evaluator for the small Excel formula subset emitted by excel.py.
from datetime import datetime
from functools import lru_cache
from math import isclose
@lru_cache(None)
def series(ref):
    tab,rg=ref.split('!')
    return [r[0].value for r in wb[tab][rg]]
def evaluate(formula,selection):
    tokens=iter(Tokenizer(formula).items)
    def term(t):
        if t.type=='FUNC':
            args=[]
            while True:
                val,end=expr()
                args.append(val)
                if end.subtype=='CLOSE': break
            func=t.value[:-1]
            if func=='IF':return args[1] if args[0] else args[2]
            if func=='IFERROR':return args[1] if args[0] is None else args[0]
            if func=='DATE':return datetime(*args)
            assert func in ('COUNTIFS','SUMIFS')
            vals=args.pop(0) if func=='SUMIFS' else [1]*len(args[0])
            return sum(v for i,v in enumerate(vals) if all(test=='*' or arr[i]==test for arr,test in zip(args[::2],args[1::2])))
        if t.subtype=='TEXT':return t.value[1:-1]
        if t.subtype=='NUMBER':return int(t.value)
        ref=t.value.replace('$','')
        return series(ref) if '!' in ref else selection[ref]
    def expr():
        a=term(next(tokens))
        t=next(tokens,None)
        while t and t.type=='OPERATOR-INFIX':
            b=term(next(tokens))
            assert t.value in ('=','/')
            a=(a==b) if t.value=='=' else (a/b if b else None)
            t=next(tokens,None)
        return a,t
    result,end=expr()
    assert end is None
    return result
options={}
for v in d.data_validations.dataValidation:
    assert v.type=='list'
    options[str(v.sqref)]=[r[0].value for r in d[v.formula1]]
for cell,table,field in [('A5','projects','project_name'),('F5','projects','workstream'),('K5','products','product_type')]:
    assert options[cell]==['All']+[r[0] for r in query(f'select distinct {field} from {table} order by 1')]
formulas={c.coordinate:c.value for row in d for c in row if c.data_type=='f'}
def recalc(project='All',stream='All',category='All'):
    return {addr:evaluate(f,dict(A5=project,F5=stream,K5=category)) for addr,f in formulas.items()}
def same(a,b):return isclose(a,b,abs_tol=1e-6)
for addr,value in recalc().items():assert same(value,cached[addr].value),addr
for project in options['A5']:
    for stream in options['F5']:
        out=recalc(project,stream)
        rows=[r for r in query('select * from vw_delivery') if project in ('All',r[1]) and stream in ('All',r[2])]
        def total(k):return sum(r[k] for r in rows)
        for addr,val in zip('A8 D8 G8 J8 M8 A11 D11 G11'.split(),[len(rows),total(3),total(4),total(5),sum(r[11]=='Red' for r in rows),total(13)/(total(12) or 1),total(9),total(17)/(total(16) or 1)]):
            assert same(out[addr],val),(project,stream,addr)
for cat in options['K5']:
    out=recalc(category=cat)
    where='' if cat=='All' else f" where product_type='{cat}'"
    sql='select 1.0*sum(active_users)/sum(eligible_users) from product_performance join products using(product_id)'+where
    assert same(out['J11'],query(sql)[0][0])
    assert same(out['M11'],query("select avg(currency=feed_currency) from products"+where)[0][0])
    for i,(value,) in enumerate(query(sql+' group by reporting_month order by reporting_month')):
        assert same(out['B'+str(195+i)],value)
print('35 formulas recalculated, 126 project/workstream combinations and 6 category settings passed.')
with zipfile.ZipFile('dashboard/Enterprise_PMO_Analytics.twbx') as z:
    assert z.testzip() is None
    root=ET.fromstring(z.read('Enterprise_PMO_Analytics.twb'))
    assert len(root.findall('dashboards/dashboard'))==2 and len(root.findall('worksheets/worksheet'))==12
    assert len(root.findall('actions/action'))==4
    for ds in root.findall('datasources/datasource'):
        file=ds.get('caption')+'.csv'
        assert z.read('Data/'+file)==(Path('data/processed')/file).read_bytes()
        assert z.getinfo(ds.find('extract/connection').get('dbname')).file_size>0
    for window in root.findall('windows/window'):
        assert window.find('cards') is not None or window.find('active') is not None
print('Tableau package links, extracts, actions, window definitions and source copies passed.')
