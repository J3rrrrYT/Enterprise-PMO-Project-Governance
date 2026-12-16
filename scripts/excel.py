from validate import query,read
from datetime import date
import xlsxwriter as x
from xlsxwriter.utility import xl_col_to_name as col
import re,calendar
w=x.Workbook('dashboard/Enterprise_PMO_Dashboard.xlsx')
navy='#102D48'
teal='#007F79'
pale='#E4F4F2'
def fmt(**kw): return w.add_format(dict(font_name='Calibri',valign='vcenter',**kw))
def band(bg=navy,size=11,fg='white'):
    return fmt(bg_color=bg,font_color=fg,bold=True,font_size=size,align='center')
title,bar,light=band(navy,17),band(teal),band(pale,11,navy)
money=fmt(num_format='"INR "#,##0.00;[Red]("INR "#,##0.00)')
dt=fmt(num_format='dd mmm yyyy')
alert=fmt(bg_color='#FCE4DD',font_color='#962D25')
dash=w.add_worksheet('Executive Dashboard')
dash.hide_gridlines(2)
dash.set_zoom(80)
dash.set_column('A:O',11)
dash.merge_range('A1:O2','ENTERPRISE PMO     /     Delivery & investment products                                     FY25    •    SYNTHETIC',title)
dash.merge_range('A3:O3','Project and workstream intersect. Category controls adoption and quality only. Reset with All. Charts marked FY show the full portfolio.',light)
sheets={}
def table(name,rows):
    sh=w.add_worksheet(name)
    sheets[name]=sh
    h,*data=rows
    sh.hide_gridlines(2)
    sh.freeze_panes(3,1)
    sh.merge_range(0,0,0,len(h)-1,name+'    /    SYNTHETIC    •    31 DEC 2025',title)
    sh.set_row(0,32)
    sh.write_url(1,0,"internal:'Executive Dashboard'!A1",string='‹ Dashboard')
    sh.add_table(2,0,len(data)+2,len(h)-1,{'columns':[{'header':k} for k in h],'style':'Table Style Medium 2'})
    for j,k in enumerate(h):
        sh.set_column(j,j,max(17,len(k)+6,max(len(str(r[j])) for r in data)+3))
        sh.write(2,j,k,bar)
        for i,r in enumerate(data,3):
            v=r[j]
            if re.fullmatch(r'\d{4}-\d\d-\d\d',str(v)): sh.write_datetime(i,j,date.fromisoformat(v),dt)
            elif re.fullmatch(r'-?\d+(\.\d+)?',str(v)): sh.write_number(i,j,float(v),money if 'cost' in k or k=='approved_budget' else None)
            else: sh.write(i,j,v)
        if k in ['status','rag_status','quality_status','test_result']:
            for word in ['Fail','Red','Review Required','Overdue','Not Run']:
                sh.conditional_format(3,j,len(data)+2,j,{'type':'cell','criteria':'==','value':'"'+word+'"','format':alert})
for key,name in zip('projects roadmap products budgets milestones raid_register stakeholders requirements uat_tests product_performance vw_reference_data_quality vw_delivery vw_product_operations vw_requirements_traceability'.split(),
'Project Portfolio|Product Roadmap|Investment Reference Data|Budget Tracker|Milestone Tracker|RAID Register|Stakeholder RACI|Requirements Tracker|UAT Traceability|Product Performance|Data Quality|Delivery|Operations|Trace Matrix'.split('|')):
    table(name,read('data/'+('processed/' if key.startswith('vw') else 'raw/')+key+'.csv'))
table('KPI Definitions',[['Metric','Calculation and scope'],['Delivery','Project and workstream intersect on Delivery. Zero projects means no match.'],['INR','Plan equals annual approval. Variance equals actual minus plan. Positive is adverse.'],['Completion','Completed / all milestones. Late completions count.'],['Risk','Non-closed Risk with probability × impact at least 15.'],['UAT','Pass / all planned cases including Not Run. This does not certify release.'],['Adoption','Active / eligible product-user-months. No unique customer counts.'],['Quality','Matched product-months / observations. Each product appears twelve times.'],['Red','Rounded variance >10% or 3+ high risks or 4+ overdue milestones.'],['Amber','Otherwise >5% or 1+ high risk or 2+ overdue. Remaining projects Green.'],['FY charts','Roadmap counts initiatives. Quality counts unique validated products / category total.'],['SQL','Fields ending in _pct use 0–100. Refresh all sheets together by rebuilding.']])
table('Data Dictionary',read('docs/dictionary.csv'))
for j,(label,key) in enumerate([('PROJECT','project_name'),('WORKSTREAM','workstream'),('CATEGORY','product_type')]):
    source='projects' if j<2 else 'products'
    vals=['All']+[r[0] for r in query(f'select distinct {key} from {source} order by 1')]
    c=j*5
    dash.merge_range(3,c,3,c+4,label,bar)
    dash.merge_range(4,c,4,c+4,'All',light)
    dash.set_row(4,26)
    dash.write_column(80,c,vals)
    dash.data_validation(4,c,4,c,{'validate':'list','source':f'=${col(c)}$81:${col(c)}${80+len(vals)}','ignore_blank':False})
def rng(c,op=False):
    return f'Operations!${c}$4:${c}$63' if op else f'Delivery!${c}$4:${c}$23'
def cond(ref): return f'IF({ref}="All","*",{ref})'
scope=f'{rng("B")},{cond("$A$5")},{rng("C")},{cond("$F$5")}'
prod=f'{rng("A",1)},{cond("$K$5")}'
def total(c,op=False,extra=''):
    return f'SUMIFS({rng(c,op)},{prod if op else scope}{extra})'
def ratio(a,b,op=False,extra=''):
    return f'IFERROR({total(a,op,extra)}/{total(b,op,extra)},0)'
def count(s=''): return f'COUNTIFS({scope}{s})'
def scalar(expr,t='vw_delivery'): return query('select '+expr+' from '+t)[0][0]

items=[('Projects',count(),20),('Approved INR',total('D'),scalar('sum(planned_cost)')),('Actual INR',total('E'),scalar('sum(actual_cost)')),('Variance INR',total('F'),scalar('sum(cost_variance)')),('Red projects',count(',Delivery!L4:L23,"Red"'),scalar("sum(rag_status='Red')")),('Completion',ratio('N','M'),scalar('sum(completed)*1.0/sum(total_milestones)')),('High risks',total('J'),scalar('sum(high_risks)')),('UAT readiness',ratio('R','Q'),scalar('sum(passed)*1.0/sum(total_tests)')),('Adoption',ratio('D','E',1),scalar('sum(active)*1.0/sum(eligible)','vw_product_operations')),('Reference quality',ratio('J','C',1),scalar('sum(clean)*1.0/sum(observations)','vw_product_operations'))]
for i,(k,f,v) in enumerate(items):
    r,c=6+i//5*3,i%5*3
    dash.merge_range(r,c,r,c+2,k,bar)
    style=band('#EFF5FA',17,navy)
    style.set_num_format('0.00%' if 'IFERROR' in f else '#,##0.00' if 'INR' in k else '0')
    dash.merge_range(r+1,c,r+1,c+2,'',style)
    dash.set_row(r+1,32)
    dash.write_formula(r+1,c,'='+f,style,v)
dash.merge_range('A12:O12','Delivery status     /     Zero projects indicates incompatible filters. Reset workstream or project to All.',light)
def pairs(keys,field):
    return [(k,count(f',{rng(field)},"{k}"'),scalar(f"sum(rag_status='{k}')")) for k in keys]
def sums(fields):
    return [(k,total(c),scalar('sum('+s+')')) for k,c,s in fields]
trend=[]
for m in range(1,13):
    trend.append((calendar.month_abbr[m],ratio('D','E',True,f',Operations!B4:B63,DATE(2025,{m},1)'),scalar('sum(active)*1.0/sum(eligible)',f"vw_product_operations where reporting_month='2025-{m:02}-01'")))
charts=[
('Project health',pairs(['Green','Amber','Red'],'L')),
('Funding  /  INR millions',[(k,total(c)+'/1000000',v/1e6) for k,c,v in [('Plan','D',items[1][2]),('Spend','E',items[2][2])]]),
('Milestones',sums([('Completed','N','completed'),('Overdue','I','overdue'),('On time¹','O','on_time')])),
('Exposure  /  open items',sums([('All RAID','P','open_items'),('High risks','J','high_risks')])),
('UAT outcomes',sums([('Pass','R','passed'),('Fail','S','failed'),('Not run','T','not_run')])),
('Roadmap  /  FY',[(k,None,v) for k,v in query('select status,count(*) from roadmap group by 1')]),
('Monthly adoption',trend),
('Validated products  /  FY',[(k,None,v) for k,v in query("select product_type,avg(quality_status='Validated') from products group by 1")])]
for i,(name,series) in enumerate(charts):
    c=i%2*8
    r=12+i//2*14
    start=110+i*14
    for j,(key,f,value) in enumerate(series):
        dash.write(start+j,0,key)
        if f: dash.write_formula(start+j,1,'='+f,None,value)
        else: dash.write(start+j,1,value)
    chart=w.add_chart({'type':'line' if i==6 else 'bar' if i==7 else 'column'})
    def ref(a): return [dash.name,start,a,start+len(series)-1,a]
    nf='0.0%' if i>=6 else '0.00' if i==1 else '0'
    opt={'categories':ref(0),'values':ref(1),'data_labels':{'value':True,'num_format':nf,'font':{'size':9}}}
    if i==6: opt.update(line={'color':teal,'width':3},marker={'type':'circle','size':5,'fill':{'color':teal}},data_labels={'value':False})
    else: opt['points']=[{'fill':{'color':z}} for z in (['#05887D','#E9A738','#C44D46'] if i==0 else [navy,teal,'#518DAC',teal,navy])]
    chart.add_series(opt)
    chart.set_title({'name':name,'name_font':{'size':13,'color':navy}})
    chart.set_legend({'none':True})
    axis={'num_format':nf,'major_gridlines':{'visible':True,'line':{'color':'#EDF2F6'}}}
    if i==6: axis.update(min=.45,max=.9)
    (chart.set_x_axis if i==7 else chart.set_y_axis)(axis)
    chart.set_size({'width':575,'height':255})
    dash.insert_chart(r,c,chart)
dash.write('A69','¹ On time is a subset of completed. Risk counts are a subset of open RAID. Filter controls are in row 5.')
for i,n in enumerate(sheets):
    r,c=70+i//3,i%3*5
    dash.merge_range(r,c,r,c+4,'',light)
    dash.write_url(r,c,f"internal:'{n}'!A1",light,n)
dash.freeze_panes(5,0)
dash.print_area('A1:O76')
dash.fit_to_pages(1,2)
w.close()
