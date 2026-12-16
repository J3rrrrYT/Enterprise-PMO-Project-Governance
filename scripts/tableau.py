"""Package two dashboards with local CSV connections. No Tableau account required to build."""
import csv, zipfile, tempfile
from tableauhyperapi import (HyperProcess, Connection, CreateMode, TableDefinition,
                             TableName, SqlType, Inserter, Telemetry)
from pathlib import Path
import xml.etree.ElementTree as ET
from copy import deepcopy
def node(parent,tag,**attrs):
    return ET.SubElement(parent,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})
root=ET.Element('workbook',version='18.1',attrib={'original-version':'18.1','source-platform':'mac','source-build':'2026.3.2 (20263.26.1120.1648)'})
manifest=node(root,'document-format-change-manifest')
for flag in ('AccessibleZoneTabOrder','AnimationOnByDefault','AutoCreateAndUpdateDSDPhoneLayouts','MarkAnimation'):
    node(manifest,flag)
sources=node(root,'datasources')
actions=node(root,'actions')
sheets=node(root,'worksheets')
boards=node(root,'dashboards')
windows=node(root,'windows',source_height=30)
paths=[]
def board(title,source,charts,note):
    path=Path('data/processed')/(source+'.csv')
    paths.append(path)
    head,*rows=list(csv.reader(path.open()))
    sid='federated.'+source
    cid='textscan.'+source
    ds=node(sources,'datasource',caption=source,inline='true',name=sid,version='18.1')
    conn=node(ds,'connection',**{'class':'federated'})
    nc=node(node(conn,'named-connections'),'named-connection',caption=source,name=cid)
    node(nc,'connection',directory='Data',filename=path.name,**{'class':'textscan'})
    rel=node(conn,'relation',connection=cid,name=path.name,table=f'[{source}#csv]',type='table')
    cols=node(rel,'columns',character_set='UTF-8',header='yes',locale='en_IN',separator=',')
    records=node(conn,'metadata-records')
    fields={}
    for i,key in enumerate(head):
        try:
            for row in rows: float(row[i])
            typ='real'
        except ValueError: typ='string'
        node(cols,'column',datatype=typ,name=key,ordinal=i)
        meta=node(records,'metadata-record',**{'class':'column'})
        for tag,val in zip(('remote-name','remote-type','local-name','parent-name','remote-alias','ordinal','local-type','aggregation','contains-null'),(key,129 if typ=='string' else 5,'['+key+']','['+path.name+']',key,i,typ,'Count' if typ=='string' else 'Sum','false')):
            node(meta,tag).text=str(val)
        dim=typ=='string'
        fields[key]=node(ds,'column',caption=key.replace('_',' ').title(),name=f'[{key}]',datatype=typ,role='dimension' if dim else 'measure',type='nominal' if dim else 'quantitative')
    dash=node(boards,'dashboard',name=title)
    txt=node(node(node(dash,'layout-options'),'title'),'formatted-text')
    node(txt,'run',bold='true',fontsize=20,fontcolor='#102D48').text=title+'\n'
    node(txt,'run',fontsize=11,fontcolor='#007F79').text='SYNTHETIC    /    FY 2025      '+note
    node(dash,'style')
    node(dash,'size',minwidth=1320,maxwidth=1320,minheight=900,maxheight=900,sizing_mode='fixed')
    layout=node(node(dash,'zones'),'zone',id=1,type_v2='layout-basic',x=0,y=0,w=100000,h=100000)
    node(layout,'zone',id=2,type_v2='title',x=0,y=0,w=100000,h=8500)
    win=node(windows,'window',name=title,**{'class':'dashboard'})
    if len(paths)==1: win.set('maximized','true')
    views=node(win,'viewpoints')
    node(win,'active',id=3)
    for i,(name,dim,num,den) in enumerate(charts):
        key='metric'+str(i)
        formula=f'SUM([{num}])'
        if den: formula+=f' / SUM([{den}])'
        elif num=='project_id': formula='COUNTD([project_id])'
        percent=den in ['eligible','total_milestones','total_tests'] or num=='clean'
        fields[key]=node(ds,'column',name=f'[{key}]',caption=name,datatype='real',role='measure',type='quantitative',default_format='p0.0%' if percent else 'n#,##0.00' if den or num=='cost_variance' else 'n0')
        node(fields[key],'calculation',formula=formula,**{'class':'tableau'})
        sheet=node(sheets,'worksheet',name=name)
        tab=node(sheet,'table')
        view=node(tab,'view')
        node(node(view,'datasources'),'datasource',caption=source,name=sid)
        dep=node(view,'datasource-dependencies',datasource=sid)
        for field in dict.fromkeys([dim,num,den,key]):
            if field: dep.append(deepcopy(fields[field]))
        def instance(field,der,ref,typ):
            node(dep,'column-instance',column=f'[{field}]',derivation=der,name=ref,pivot='key',type=typ)
            return f'[{sid}].'+ref
        a=instance(dim,'None',f'[none:{dim}:nk]','nominal')
        b=instance(key,'User',f'[usr:{key}:qk]','quantitative')
        node(view,'aggregation',value='true')
        node(tab,'style')
        pane=node(node(tab,'panes'),'pane',selection_relaxation_option='selection-relaxation-allow')
        node(node(pane,'view'),'breakdown',value='auto')
        line=dim=='reporting_month'
        node(pane,'mark',**{'class':'Line' if line else 'Bar'})
        enc=node(pane,'encodings')
        if not line: node(enc,'text',column=b)
        style=node(node(pane,'style'),'style-rule',element='mark')
        node(style,'format',attr='color',value='#007F79' if i%2==0 else '#20496B')
        node(style,'format',attr='mark-labels-show',value='false' if line else 'true')
        node(tab,'rows').text=b if line else a
        node(tab,'cols').text=a if line else b
        node(layout,'zone',name=name,id=i+3,x=(i%2)*50000,y=8500+(i//2)*30500,w=50000,h=30500)
        node(node(views,'viewpoint',name=name),'zoom',type='entire-view')
        window=node(windows,'window',name=name,**{'class':'worksheet'})
        cards=node(window,'cards')
        left=node(node(cards,'edge',name='left'),'strip',size=160)
        for card in ('pages','filters','marks'): node(left,'card',type=card)
        top=node(cards,'edge',name='top')
        for card in ('columns','rows','title'): node(node(top,'strip',size=31),'card',type=card)
        node(node(window,'viewpoint'),'zoom',type='entire-view')
        if i in (0,1):
            act=node(actions,'action',caption='Filter by '+name,name=f'[Action{len(paths)}{i}]')
            node(act,'activation',auto_clear='true',type='on-select')
            node(act,'source',dashboard=title,type='sheet',worksheet=name)
            cmd=node(act,'command',command='tsc:tsl-filter')
            node(cmd,'param',name='special-fields',value='all')
            node(cmd,'param',name='target',value=title)
    extract=node(ds,'extract',count=-1,enabled='true',units='records')
    hyper=node(extract,'connection',dbname='Data/'+source+'.hyper',schema='Extract',
               tablename='Extract',default_settings='hyper',**{'class':'hyper'})
    node(hyper,'relation',name='Extract',table='[Extract].[Extract]',type='table')
    metadata=deepcopy(records)
    for entry in metadata:
        entry.find('parent-name').text='[Extract]'
        entry.insert(6,ET.Element('family')); entry[6].text=path.name
    hyper.append(metadata)

def build_extract(process,path,target):
    head,*rows=list(csv.reader(path.open()))
    ds=sources.find(f"datasource[@caption='{path.stem}']")
    numeric=[ds.find(f"column[@name='[{k}]']").get('datatype')=='real' for k in head]
    schema=TableDefinition(TableName('Extract','Extract'),[
        TableDefinition.Column(k,SqlType.double() if flag else SqlType.text())
        for k,flag in zip(head,numeric)])
    values=[[float(v) if flag else v for v,flag in zip(r,numeric)] for r in rows]
    with Connection(process.endpoint,str(target),CreateMode.CREATE_AND_REPLACE) as db:
        db.catalog.create_schema('Extract')
        db.catalog.create_table(schema)
        with Inserter(db,schema) as batch:
            batch.add_rows(values)
            batch.execute()
    with Connection(process.endpoint,str(target)) as db:
        assert sorted(db.execute_list_query('SELECT * FROM "Extract"."Extract"'))==sorted(values)
    print(path.stem,len(values),'Hyper rows reconciled')

board('Enterprise PMO & Project Governance','vw_delivery',[
 ('Projects by health','rag_status','project_id',None),
 ('Actual less plan • INR','workstream','cost_variance',None),
 ('Completed milestones','workstream','completed','total_milestones'),
 ('Open high risks','workstream','high_risks',None),
 ('Passed tests • all planned','workstream','passed','total_tests'),
 ('Overdue milestones','workstream','overdue',None)],'Select health or workstream to filter. Clear selection to reset.     /     Positive variance means overspend.')
board('Investment Product Performance','vw_product_operations',[
 ('Active share of eligible users','product_type','active','eligible'),
 ('Monthly adoption','reporting_month','active','eligible'),
 ('Validated references','product_type','clean','observations'),
 ('Hours per transaction','product_type','processing_hours','volume'),
 ('Satisfaction out of five','product_type','score_sum','observations'),
 ('Transaction volume','product_type','volume',None)],'Select category or month to filter. Clear selection to reset.     /     Quality reflects the year-end snapshot.')
ET.indent(root)
with tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp)
    with HyperProcess(Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU,parameters={'log_dir':tmp}) as process:
        for path in paths:
            build_extract(process,path,folder/(path.stem+'.hyper'))
    with zipfile.ZipFile('dashboard/Enterprise_PMO_Analytics.twbx','w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('Enterprise_PMO_Analytics.twb',ET.tostring(root,encoding='utf-8',xml_declaration=True))
        for path in paths:
            z.write(path,'Data/'+path.name)
            target=folder/(path.stem+'.hyper')
            z.write(target,'Data/'+target.name)
