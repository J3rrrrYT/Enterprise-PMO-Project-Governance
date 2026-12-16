"""Draw editable PowerPoint objects and a data-driven illustrative dashboard preview."""
from validate import query
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
p=Presentation()
p.slide_width=Inches(13+1/3)
p.slide_height=Inches(7.5)
N,T,G,W,M,R='102D48','007F79','EAF2F6','FFFFFF','49677E','B34A40'
def font(sz,bold):
    path='/System/Library/Fonts/Supplemental/Arial'+(' Bold' if bold else '')+'.ttf'
    return ImageFont.truetype(path if Path(path).exists() else ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'),round(sz*100/72))
def rect(x,y,w,h,color):
    a=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,*map(Inches,[x,y,w,h]))
    a.fill.solid()
    a.fill.fore_color.rgb=RGBColor.from_string(color)
    a.line.fill.background()
def label(x,y,width,t,size=16,color=N,bold=False):
    while font(size,bold).getlength(t)>width*98: size-=.5
    assert size>=11,t
    a=s.shapes.add_textbox(*map(Inches,[x,y,width,size/54]))
    f=a.text_frame
    f.margin_top=f.margin_bottom=f.margin_left=f.margin_right=0
    f.word_wrap=False
    f.auto_size=None
    r=f.paragraphs[0].add_run()
    r.text=t
    r.font.name='Arial'
    r.font.size=Pt(size)
    r.font.bold=bold
    r.font.color.rgb=RGBColor.from_string(color)
def slide(area,title,sub,metric,caption,rows,action,source):
    global s
    s=p.slides.add_slide(p.slide_layouts[6])
    i=len(p.slides)
    rect(0,0,13.333,.09,T)
    label(.62,.38,12,f'{i:02}    /    {area.upper()}                                      ENTERPRISE PMO     •     FY 2025     /     SYNTHETIC',12,T,True)
    label(.6,.91,12.2,title,29,N,True)
    label(.62,1.65,12,sub,16,M)
    rect(.62,2.42,4,3.1,N)
    label(.97,3.15,3.3,metric,40,W,True)
    label(.97,4.26,3.3,caption,15,W)
    top=2.48
    for j,(k,v,fraction) in enumerate(rows):
        y=top+3.04*j/len(rows)
        label(5.12,y,4.65,k,15,N,True)
        label(10.02,y,2.67,v,15,T,True)
        if fraction is not None:
            rect(5.12,y+.38,7.45,.09,G)
            if fraction: rect(5.12,y+.38,7.45*fraction,.09,T if j==0 else M)
        else: rect(5.12,y+.44,7.45,.012,G)
    rect(.62,5.92,12.04,.74,G)
    label(.85,6.13,11.6,action,16,N,True)
    label(.64,6.97,12,'31 DEC 2025     /     '+source,11,M)
delivery=query('select sum(planned_cost),sum(actual_cost),sum(completed),sum(on_time),sum(passed),sum(failed),sum(not_run),sum(delivered),sum(high_risks) from vw_delivery')[0]
assert delivery==(166400000,166868505.08,151,36,286,44,70,22,2)
adopt,hours,sat,quality=query('select 1.0*sum(active)/sum(eligible),sum(processing_hours)/sum(volume),sum(score_sum)/sum(observations),1.0*sum(clean)/sum(observations) from vw_product_operations')[0]
def pct(rows): return [(k,f'{v:.1%}',v) for k,v in rows]
def info(rows): return [(k,v,None) for k,v in rows]
health=query("select rag_status,count(*) from vw_delivery group by 1 order by 1 desc")
slide('Executive decision','Hold broad release and fund targeted recovery','Financial Services Product Delivery & Governance    /    Investment platform review','5 of 20','projects rated red',pct([('Milestones complete',151/200),('Planned tests passed',286/400),('Product adoption',adopt),('Validated references',quality)]),'Ask the steering committee to reserve the next delivery cycle for retesting and reference corrections.','Delivery and product operations views  •  Shares use full planned or eligible populations')
slide('Business problem','Separate delivery progress from release evidence','A green project can still have an unresolved test failure. Project 4 passed 19 of its 20 cases.','3 gates','proposed release policy',info([('Testing  /  all planned cases','≥95% pass'),('High-severity failures','Zero open'),('Reference matching','≥98% clean')]),'Require Product and Controls to sign the evidence pack before promotion.','UAT results and reference register  •  Targets are illustrative management decisions')
slide('Portfolio','Product and Data carry the largest combined plans','Annual approvals by workstream in INR. Bar length shows share of the total.','INR 166.4m','approved across 20 projects',[(k,f'INR {v/1e6:.1f}m',v/166400000) for k,v in query('select workstream,sum(approved_budget) from projects group by 1 order by 2 desc')],'Review staffing across workstreams before shifting funding away from delayed projects.','Projects  •  Annual approval reconciled to twelve monthly allocations')
slide('Delivery','Only 36 milestones met their planned dates','151 milestones closed. Of those, 115 closed late. Retirement Product Integration has six overdue.','49','overdue milestones',[(k,str(v)+' projects',v/20) for k,v in health],'Require a recovery date, accountable lead and dependency review for each red project this week.','Project health  •  RAG combines overdue counts, high risks and rounded cost variance')
slide('Finance','Offsetting variances hide individual overruns','11 projects exceeded plan. Platform Access Controls alone ran INR 978,270 above its allocation.','+0.28%','net overspend',info([('Annual plan','INR 166,400,000'),('Actual expenditure','INR 166,868,505'),('Actual less plan','+INR 468,505'),('Platform Access Controls','+10.87%')]),'Request a cost breakdown for project 18 before authorising its next funding tranche.','Budget variance  •  INR amounts rounded to whole rupees')
cats=query('select product_type,1.0*sum(active)/sum(eligible) from vw_product_operations group by 1 order by 2 desc')
slide('Investment products','Adoption varies little across the five categories',f'Processing averages {hours:.2f} hours per transaction. Mean product-month satisfaction is {sat:.2f} out of five.',f'{adopt:.2%}','active / eligible exposures',pct(cats),'Pilot ETF onboarding changes and compare adoption with a holdout before expanding.','Product operations  •  Exposure counts can repeat across months and products')
dq=query('select product_type,1.0*sum(clean)/sum(observations) from vw_product_operations group by 1 order by 2')
slide('Reference controls','38 currency mismatches require owner review','ETF has the lowest match rate. Five of its eight exceptions come from the internal comparison snapshot.',f'{quality:.1%}','validated products',pct(dq),'Quarantine incoming differences and require a second reviewer before updating the master.','Reference data quality  •  Product counts by source and category')
slide('Release readiness','114 cases still need a pass','16 failed tests have high severity. Two open high risks require a separate risk review.','71.5%','passed / all planned',[(k,str(v)+' cases',v/400) for k,v in [('Passed',286),('Failed',44),('Not run',70)]],'Retest high-severity failures first. Escalate vendor dependency 38 to Operations today.','UAT and RAID  •  Risk threshold is probability × impact of at least 15')
slide('Roadmap','Break the priority tie using delivery risk','Both top candidates score nine on value divided by effort. Their delivery constraints differ.','22 / 60','initiatives delivered',info([('51   Analytics reporting','Green  /  Build'),('28   Retirement mapping','Red  /  Discovery'),('60   Enterprise reporting','Green  /  Build')]),'Continue initiative 51 in development. Replan project 10 before committing to initiative 28.','Roadmap priority and project health  •  Build denotes Development')
slide('Decisions','Approve a 30-day recovery review','Proposed checkpoints for January 2026. Record the evidence and any exceptions at each review.','30 days','to the next gate',info([('Day 1   Escalate risks 38 and 92','Operations + Data'),('Day 7   Reforecast red projects','PMO'),('Day 14   Reconcile 38 mismatches','Data steward'),('Day 30   Retest and decide','Product + Controls')]),'Retain the release hold until the proposed gates and rollback rehearsal are documented.','Synthetic management scenario  •  No approvals or benefits have been assumed')
p.save('presentation/Enterprise_PMO_Executive_Review.pptx')
# Readable, static README summaries generated from the same analytical measures.
def preview(product):
    img=Image.new('RGB',(1440,780),'#F1F5F8')
    d=ImageDraw.Draw(img)
    def txt(x,y,t,size=15,color=N,b=True,anchor='lt'):
        d.text((x,y),t,font=font(size,b),fill='#'+color,anchor=anchor)
    def box(x,y,w,h,c=W):
        d.rectangle((x,y,x+w,y+h),'#'+c)
    box(0,0,1440,124,N)
    txt(44,24,'P3   /   FINANCIAL SERVICES                                   FY 2025     •     SYNTHETIC PORTFOLIO',12,'80E0D5')
    txt(42,61,'Investment product performance' if product else 'Enterprise PMO & project governance',26,W)
    txt(1396,71,'ANALYTICAL PREVIEW',12,W,True,'rt')
    cards=[('Adoption',f'{adopt:.2%}'),('Validated references',f'{quality:.1%}'),('Hours per transaction',f'{hours:.2f}'),('Satisfaction',f'{sat:.2f} / 5')] if product else [('Plan  /  INR','166.40m'),('Actual  /  INR','166.87m'),('Milestones complete','75.5%'),('UAT readiness','71.5%')]
    for j,(k,v) in enumerate(cards):
        x=42+j*344
        box(x,150,324,125)
        txt(x+20,172,k,14,M)
        txt(x+20,211,v,26,T)
    for x in (42,730):box(x,300,668,390)
    def bars(x,title,data):
        txt(x+24,330,title,18)
        for j,(k,v,t,c) in enumerate(data):
            y=395+j*56
            txt(x+24,y,k,13,M)
            box(x+270,y,264,17,'EAF1F5')
            if v:box(x+270,y,round(264*v),17,c)
            txt(x+640,y,t,13,N,True,'rt')
    if product:
        bars(42,'Adoption by product category',[(k,v,f'{v:.2%}',T) for k,v in cats])
        bars(730,'Reference match rate',[(k,v,f'{v:.2%}',N) for k,v in dq])
        note='38 of 500 currency codes differ from the master. Resolve 28 to meet the proposed 98% target.'
    else:
        bars(42,'Project health   /   20 projects',[(k,v/20,f'{v}   ({v/20:.0%})',{'Green':T,'Amber':'CB8617','Red':R}[k]) for k,v in health])
        txt(66,595,'2 open high risks',17,R)
        txt(66,637,'11 projects exceeded their approved plan.',14,M,False)
        bars(730,'Milestone completion by workstream',[(k,v,f'{v:.1%}',T) for k,v in query('select workstream,1.0*sum(completed)/sum(total_milestones) from vw_delivery group by 1 order by 2 desc')])
        note='INR 468,505.08 over plan   /   49 milestones overdue   /   44 tests failed and 70 remain unrun'
    txt(43,726,note,15,N)
    img.save('assets/products.png' if product else 'assets/preview.png')
preview(False)
preview(True)
