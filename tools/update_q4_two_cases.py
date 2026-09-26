"""Generate Q4 manuscript evidence and submission data from validated fixed plans."""
from pathlib import Path
import csv,json,sys
import openpyxl
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'outputs/submission_q4_two_cases_20260927'
OUT.mkdir(exist_ok=True)
(OUT/'qa').mkdir(exist_ok=True)
SOURCES={'C4':ROOT/'outputs/task4_from_q3_103min_mergecheck','C5':ROOT/'outputs/task4_from_q3_c5_20260927'}
KEYS=['transport_drone_A','transport_drone_B','transport_drone_C','transport_battery_A','transport_battery_B','transport_battery_C','relay_drone','relay_component']
def load(p): return json.loads(p.read_text(encoding='utf8'))
def plan(case,policy,k): return load(SOURCES[case]/'plans'/f'interval_minimum_{policy}_{k}.json')
records=[]
for case,source in SOURCES.items():
    for r in csv.DictReader((source/'comparison.csv').open(encoding='utf-8-sig')):
        if r['basis']=='interval_minimum' and r['criterion'] in ['resource_first','recommended']:
            records.append(dict(r,case=case))
records.sort(key=lambda r:(r['criterion']!='resource_first',r['groups'],r['case']))
table=[r'\begin{tabular}{llrrrrrrr}\toprule',r'规则 & 输入/组数 & 缺口/件 & 总需/件 & CV & 中继任务 & 能耗/kWh & 完工/min\\\midrule']
# Eight columns; source labels make independently frozen schedules explicit.
table[0]=r'\begin{tabular}{llrrrrrr}\toprule'
for r in records:
    rule='缺口优先' if r['criterion']=='resource_first' else r'CV$\le0.35$'
    table.append(f"{rule} & {r['case']}/{r['groups']} & {r['shortage_items']} & {r['resource_items']} & {float(r['workload_cv']):.4f} & {r['relay_copies']} & {float(r['total_energy_kwh']):.4f} & {float(r['joint_makespan_s'])/60:.4f}"+r'\\')
table.append(r'\bottomrule\end{tabular}')
(ROOT/'paper/src/tables/table_q4_two_cases.tex').write_text('\n'.join(table)+'\n',encoding='utf8')
table=[r'\begin{tabular}{llccrrr}\toprule',r'分区/组 & 区数/箱数 & 运输机A/B/C & 电池A/B/C & 中继机 & 组件 & 工作量/min\\\midrule']
for k in [2,3]:
    for i,g in enumerate(plan('C5','resource_first',k)['groups'],1):
        n=g['requirements'];v=[n[x] for x in KEYS]
        table.append(f"{k}/G{i} & {len(g['service_ids'])}/{g['box_count']} & {'/'.join(map(str,v[:3]))} & {'/'.join(map(str,v[3:6]))} & {v[6]} & {v[7]} & {(g['transport_work_s']+g['relay_work_s'])/60:.3f}"+r'\\')
    if k==2:table.append(r'\midrule')
table.append(r'\bottomrule\end{tabular}')
(ROOT/'paper/src/tables/table_q4_c5.tex').write_text('\n'.join(table)+'\n',encoding='utf8')
# Same data drive manuscript graphics and spreadsheet comparison.
sys.path.insert(0,str(ROOT/'paper/tools/figures_v123'))
import style_b as st
st.OUT=ROOT/'paper/figures/q4_two_cases';st.OUT.mkdir(exist_ok=True)
fig=st.canvas(85)
for col,(field,label,lim) in enumerate([('shortage_items','设备正缺口 / 件',(0,11)),('workload_cv','工作量 CV',(0,1.3)),('total_energy_kwh','总能耗 / kWh',(68,75))]):
    ax=st.axmm(fig,35+col*44,15,37,58)
    for row,(k,policy) in enumerate([(2,'resource_first'),(3,'resource_first'),(2,'recommended'),(3,'recommended')]):
        pair=[next(r for r in records if r['case']==c and r['groups']==str(k) and r['criterion']==policy) for c in ['C4','C5']]
        vals=[float(r[field]) for r in pair]; y=3-row
        ax.plot(vals,[y,y],color=st.LINE,lw=2,zorder=1)
        for val,dy,color,marker,case in zip(vals,[.10,-.10],[st.BLUE,st.COPPER],['o','D'],['C4','C5']):
            ax.scatter(val,y+dy,color=color,marker=marker,s=25,label=case if row==0 else None,zorder=3)
            fmt=f'{val:.0f}' if col==0 else f'{val:.3f}' if col==1 else f'{val:.2f}'
            ax.annotate(fmt,(val,y+dy),xytext=(0,7 if dy>0 else -12),textcoords='offset points',ha='center',fontsize=7,color=color)
    ax.set_xlim(*lim);ax.set_ylim(-.5,3.5);ax.set_xlabel(label)
    ax.set_xticks([[0,5,10],[0,.5,1],[68,71,74]][col])
    ax.set_yticks(range(4));ax.set_yticklabels(['三组，CV≤0.35','两组，CV≤0.35','三组，缺口优先','两组，缺口优先'] if col==0 else [])
    ax.tick_params(axis='y',length=0);ax.grid(axis='x',color=st.LINE,lw=.4);ax.spines['left'].set_visible(False)
    if col==0:ax.legend(loc='lower left',bbox_to_anchor=(0,1.01),ncol=2,frameon=False,fontsize=8)
st.export(fig,'q4_two_cases')
(st.OUT/'source_data.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
# Read template/base only; XLSX authoring is performed by artifact-tool.
base=ROOT/'outputs/submission_20260926_latest/结果提交.xlsx'
wb=openpyxl.load_workbook(base,read_only=True,data_only=False)
sheets=[]
def add(name,rows,headers=None,new=False):
    if headers is None:headers=[c.value for c in wb[name][1] if c.value is not None]
    assert all(len(r)==len(headers) for r in rows),(name,len(headers),[len(r) for r in rows[:2]])
    sheets.append(dict(name=name,headers=headers,rows=rows,new=new))
raw=load(ROOT/'outputs/q3_97_search/preselected_schedule/best.json');q=raw['solution']
add('Q3_中继架次',[[r['sortie_id'],r['relay_id'],r['component_id'],r['start_s'],r['site']['lon'],r['site']['lat'],r['site']['altitude_m'],r['service_start_s'],r['service_end_s'],r['return_s'],r['metric']['total_energy_kwh']] for r in q['relay_sorties']])
phase={'climb':'爬升','cruise':'巡航','descent':'下降','handover':'交接','delivery':'交付'}
add('Q3_通信保障',[[r['sortie_id'],phase.get(r['phase_type'],r['phase_type']),r['start_s'],r['end_s'],'中继' if r['relay_sortie_id'] else '直连',r['relay_sortie_id'] or ''] for r in raw['intervals']])
add('Q3_运输架次',[[s['sortie_id'],s['drone_id'],s['drone_type_id'],s['battery_id'],s['start_s'],'→'.join(['O01']+s['route']['stop_ids']+['O01']),s['return_s'],s['route']['metric']['total_energy_kwh']] for s in q['transport']['sorties']])
delivery=[]
for s in q['transport']['sorties']:
    for stop,batch in zip(s['route']['stop_ids'],s['route']['deliveries']):
        delivery.extend([b['box_id'],s['sortie_id'],stop,s['delivery_times_s'][stop]] for b in batch)
        assert all(s['delivery_times_s'][stop]<=b['expected_delivery_s']+1e-6 for b in batch)
assert len(delivery)==len({r[0] for r in delivery})==80
assert len(raw['intervals'])==1259 and len(q['relay_sorties'])==3
add('Q3_逐箱交付',sorted(delivery))
def group_rows(case,policy):
    rows=[]
    for k in [2,3]:
        p=plan(case,policy,k)
        ids=[x for g in p['groups'] for x in g['service_ids']]
        assert len(ids)==len(set(ids))==15
        for i,g in enumerate(p['groups'],1):rows.append([k,f'G{i}',', '.join(sorted(g['service_ids']))]+[g['requirements'][x] for x in KEYS])
    return rows
add('Q4_分区配置',group_rows('C5','resource_first'))
headers=sheets[-1]['headers']
add('Q4_C4分区对照',group_rows('C4','resource_first'),headers,True)
add('Q4_两情形比较',[[r['case'],'无CV上限' if r['criterion']=='resource_first' else 'CV≤0.35',int(r['groups']),int(r['shortage_items']),int(r['resource_items']),float(r['workload_cv']),int(r['relay_copies']),float(r['total_energy_kwh']),float(r['joint_makespan_s'])/60] for r in records],['固定任务','均衡要求','组数K','分型正缺口/件','总需求/件','工作量CV','中继任务数','总能耗/kWh','补齐缺口后完工/min'],True)
add('Q4_均衡分区对照',[[case]+r for case in ['C4','C5'] for r in group_rows(case,'recommended')],['固定任务']+headers,True)
(OUT/'data.json').write_text(json.dumps(sheets,ensure_ascii=False),encoding='utf8')
print('Generated tables, comparison figure and verified submission data:',OUT)
