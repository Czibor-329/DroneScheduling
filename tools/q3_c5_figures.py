"""Q3-C5 figures and evidence tables from the verified archived solution."""
from pathlib import Path
import sys, json, csv, hashlib, shutil
from collections import Counter, defaultdict
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'paper/tools/figures_v123'))
import style_b as st
import q3_figures as old
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import matplotlib.patheffects as pe

OUT=ROOT/'paper/figures/q3_c5'
SRC=OUT/'source_data'
SRC.mkdir(parents=True,exist_ok=True)
st.OUT=OUT
archive=ROOT/'outputs/q3_97_search/preselected_schedule/best.json'
raw=json.loads(archive.read_text(encoding='utf8'))
s=raw['solution'];tr=s['transport']['sorties'];rr=s['relay_sorties'];ints=raw['intervals']
assert len(tr)==22 and len(rr)==3 and len(ints)==1259
def csvout(name,rows):
    with (SRC/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def save(fig,name):
    qa=st.export(fig,name)
    assert not qa['missing_glyphs'] and not qa['text_outside_canvas'],qa
    plt.close(fig)
def table(name,cols,heads,rows):
    text='\\begin{tabular}{@{}'+cols+'@{}}\n\\toprule\n'+' & '.join(heads)+r'\\'+'\n\\midrule\n'
    text+='\n'.join(' & '.join(str(v) for v in row)+r'\\' for row in rows)
    text+='\n\\bottomrule\n\\end{tabular}\n'
    (ROOT/'paper/src/tables'/name).write_text(text,encoding='utf8')

def evidence():
    margin=np.array([x['margin_lower_db'] for x in ints])
    phases={k:[x for x in ints if x['phase_type']==k] for k in ['climb','cruise','descent','delivery']}
    prov={k:[x for x in ints if x['relay_sortie_id']==k] for k in [None,*[r['sortie_id'] for r in rr]]}
    stats=lambda xs:dict(n=len(xs),minimum=min(x['margin_lower_db'] for x in xs),median=float(np.median([x['margin_lower_db'] for x in xs])))
    trace=[dict(x) for x in s['communication'] if x['transport_sortie_id']=='CP-015']
    t0=min(x['time_s'] for x in trace)
    for x in trace:x['relative_takeoff_s']=x['time_s']-t0
    changes=[]
    for x in trace:
        p=x['relay_sortie_id'] or 'G01'
        if not changes or changes[-1]['provider']!=p:
            changes.append(dict(provider=p,t=x['relative_takeoff_s'],direct=x['direct_margin_db'],access=x['access_margin_db']))
    stats_all=dict(archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
        count=len(ints),minimum=float(min(margin)),median=float(np.median(margin)),mean=float(np.mean(margin)),maximum=float(max(margin)),
        bins=np.histogram(margin,[0,.01,.1,1,5,10,20,np.inf])[0].tolist(),
        loss_counts={str(v):int(sum(margin<v)) for v in [.01,.1,1,5]},
        phase={k:stats(v) for k,v in phases.items()},provider={k or 'G01':stats(v) for k,v in prov.items()},
        trace=dict(sortie='CP-015',samples=len(trace),relay_samples=sum(x['mode']!='direct' for x in trace),changes=changes),
        aircraft=sorted(set(x['drone_id'] for x in tr)),battery_counts={g:len(set(x['battery_id'] for x in tr if x['drone_type_id']==g)) for g in 'ABC'},
        transport_by_type=dict(Counter(x['drone_type_id'] for x in tr)),multi_stop=sum(len(x['route']['stop_ids'])>1 for x in tr))
    (SRC/'evidence.json').write_text(json.dumps(stats_all,ensure_ascii=False,indent=2),encoding='utf8')
    csvout('q3_c5_intervals.csv',ints);csvout('q3_c5_switch_trace.csv',trace)
    shutil.copy2(ROOT/'outputs/q3_97_search/preselected_schedule/best_relay_details.csv',SRC/'q3_c5_relay_details.csv')
    shutil.copy2(ROOT/'outputs/q3_97_search/preselected_schedule/best_transport_details.csv',SRC/'q3_c5_transport_details.csv')
    types=['climb','cruise','descent','delivery'];cn=['爬升','巡航','下降','物资交接']
    methods=Counter(x['method'] for x in ints)
    right=[('地形包络认证',methods['terrain_envelope']),('遮挡界认证',methods['obstruction_bound']),('中继保障',530),('网关直连',729)]
    table('table_q3_c5_intervals.tex','lrrlrr',['区间分类','数量','占比/\\%','区间分类','数量','占比/\\%'],
          [[cn[i],len(phases[k]),f'{len(phases[k])/len(ints)*100:.2f}',right[i][0],right[i][1],f'{right[i][1]/len(ints)*100:.2f}'] for i,k in enumerate(types)])
    table('table_q3_c5_geometry.tex','lrrrrr',['站点','水平距离/km','离地高/m','巡航海拔/m','去程/s','返程/s'],
          [[r['site']['site_id'],f"{r['metric']['horizontal_distance_m']/1000:.3f}",f"{r['metric']['hover_agl_m']:.2f}",f"{r['metric']['cruise_altitude_m']:.2f}",f"{r['metric']['outbound_flight_time_s']:.2f}",f"{r['metric']['return_flight_time_s']:.2f}"] for r in rr])
    table('table_q3_c5_energy.tex','lrrrrr',['任务','飞行/kWh','建链/kWh','服务/kWh','总量/kWh','SOC/\\%'],
          [[r['sortie_id'],f"{r['metric']['flight_energy_kwh']:.6f}",f'{1.1/120:.6f}',f"{(r['service_end_s']-r['service_start_s'])*1.1/3600:.6f}",f"{r['metric']['total_energy_kwh']:.6f}",f"{r['metric']['return_soc_percent']:.4f}"] for r in rr])
    print(json.dumps(stats_all,ensure_ascii=False))
    return stats_all,trace

def tradeoff():
    rows=old.rows('q3_candidates.csv')
    rows.append(dict(candidate='Q3-C5',minutes=s['makespan_s']/60,energy_kwh=s['total_energy_kwh'],transport_trips=22,relay_trips=3))
    csvout('q3_candidates.csv',rows)
    f=st.canvas(80);a=st.axmm(f,22,17,133,58)
    for r in rows:
        k=r['candidate'];chosen=k=='Q3-C5';baseline=k=='Q3-C4'
        color=st.COPPER if chosen else (st.TEAL if baseline else st.BLUE)
        x=float(r['minutes']);y=float(r['energy_kwh'])
        a.scatter(x,y,s=110 if chosen else 48,marker='*' if chosen else ('s' if baseline else 'o'),c=color,zorder=4)
        a.annotate(k,(x,y),xytext=(7,6 if chosen or baseline else -14),textcoords='offset points',fontsize=9,color=color,fontweight='bold' if chosen else 'normal')
    a.set(xlabel='联合完工时间 / min',ylabel='运输与中继总能耗 / kWh',xlim=(95.5,118),ylim=(69,70.16),xticks=[96,100,104,108,112,116])
    old.clean(a,'both');save(f,'q3_tradeoff')

def routes():
    f,a=old.mapbase();nd={r['node']:(float(r['lon']),float(r['lat'])) for r in old.rows('q3_nodes.csv')}
    colors=dict(A=st.BLUE,B=st.TEAL,C=st.COPPER);styles=dict(A='-',B='--',C=':');seen=set()
    for r in tr:
        route=['O01']+r['route']['stop_ids']+['O01'];g=r['drone_type_id']
        for p,q in zip(route,route[1:]):
            key=(g,*sorted([p,q]))
            if key not in seen:
                seen.add(key);a.plot([nd[p][0],nd[q][0]],[nd[p][1],nd[q][1]],c=colors[g],ls=styles[g],lw=1.15,zorder=2)
    old.nodes(a)
    for i,r in enumerate(rr):
        x=r['site']['lon'];y=r['site']['lat']
        a.scatter(x,y,c=st.PURPLE,marker='^',s=48,zorder=7)
        dx,dy=[(-18,18),(-10,12),(14,16)][i]
        t=a.annotate(r['sortie_id'],(x,y),xytext=(dx,dy),textcoords='offset points',ha='right' if dx<0 else 'left',fontsize=8,color=st.PURPLE,zorder=9,arrowprops=dict(arrowstyle='-',color=st.PURPLE,lw=.55))
        t.set_path_effects([pe.withStroke(linewidth=2.5,foreground='white')])
    # Approximate local 2 km scale and a north marker; coordinates use WGS84.
    x0,y0=109.173,23.007
    length=2000/(111320*np.cos(np.deg2rad(y0)))
    a.plot([x0,x0+length],[y0,y0],c=st.INK,lw=1.5)
    a.text(x0+length/2,y0+.002,'2 km',ha='center',fontsize=7)
    a.annotate('N',xy=(109.177,23.071),xytext=(109.177,23.060),ha='center',fontsize=8,arrowprops=dict(arrowstyle='-|>',color=st.INK))
    f.legend(handles=[Line2D([],[],c=colors[g],ls=styles[g],label=g+'型') for g in 'ABC']+[Line2D([],[],c=st.PURPLE,marker='^',ls='',label='中继站点')],loc='upper center',ncol=4,frameon=False,bbox_to_anchor=(.5,1.01),fontsize=8)
    save(f,'q3_routes')

def gantt():
    f=st.canvas(105);a=st.axmm(f,20,16,138,78)
    ids=sorted(set(r['drone_id'] for r in tr))+sorted(set(r['relay_id'] for r in rr))
    colors=dict(A=st.BLUE,B=st.TEAL,C=st.COPPER)
    for j in range(len(ids)):
        if j%2==0:a.axhspan(j-.45,j+.45,color='#F4F6F8',zorder=0)
    for r in tr:
        j=ids.index(r['drone_id']);a.barh(j,(r['return_s']-r['start_s'])/60,left=r['start_s']/60,height=.62,color=colors[r['drone_type_id']],edgecolor='white',linewidth=.65,zorder=3)
        a.text((r['return_s']+r['start_s'])/120,j,r['sortie_id'].replace('CP-',''),ha='center',va='center',fontsize=7.5,color='white',zorder=5)
    for r in rr:
        j=ids.index(r['relay_id']);a.barh(j,(r['return_s']-r['start_s'])/60,left=r['start_s']/60,height=.62,color='#E1D9EC',zorder=3)
        a.barh(j,(r['service_end_s']-r['service_start_s'])/60,left=r['service_start_s']/60,height=.62,color=st.PURPLE,zorder=4)
        a.text((r['service_start_s']+r['service_end_s'])/120,j,r['sortie_id'].replace('PS-',''),ha='center',va='center',fontsize=7.5,color='white',zorder=5)
    a.axvline(s['makespan_s']/60,color=st.GRAY,ls=':',lw=.8)
    a.set(yticks=range(len(ids)),yticklabels=ids,xlabel='时刻 / min',xlim=(0,100),xticks=[0,20,40,60,80,100],ylim=(len(ids)-.45,-.55));old.clean(a)
    f.legend(handles=[Patch(fc=colors[g],label=g+'型运输') for g in 'ABC']+[Patch(fc=st.PURPLE,label='中继服务'),Patch(fc='#E1D9EC',label='中继准备与往返')],loc='upper center',ncol=3,frameon=False,bbox_to_anchor=(.54,1.02),fontsize=8)
    save(f,'q3_schedule')

def switch(trace):
    f=st.canvas(90);a=st.axmm(f,20,17,138,62)
    x=np.array([r['relative_takeoff_s'] for r in trace]);y=np.array([r['direct_margin_db'] for r in trace])
    a.axhline(0,color=st.GRAY,lw=.8,ls=':')
    a.plot(x,y,c=st.BLUE,lw=1.25,label='网关直连',marker='o',ms=2)
    for k,color,mk in [('PS-R001',st.PURPLE,'o'),('PS-R003',st.COPPER,'s')]:
        ys=np.array([r['access_margin_db'] if r['relay_sortie_id']==k else np.nan for r in trace],dtype=float)
        a.plot(x,ys,c=color,ls='--',marker=mk,ms=2.7,lw=1.2,label=k+'接入')
    a.set(xlim=(0,max(x)+30),xticks=np.arange(0,max(x),500),ylim=(min(y)-4,63),yticks=[0,10,20,30,40,50,60],xlabel='相对起飞时刻 / s',ylabel='链路裕量 / dB');old.clean(a,'y')
    f.legend(*a.get_legend_handles_labels(),loc='upper center',ncol=3,frameon=False,bbox_to_anchor=(.54,1.01),fontsize=8)
    save(f,'q3_switch')

def margins(e):
    n=e['bins'];f=st.canvas(80);a=st.axmm(f,35,17,122,59)
    labels=['[0, 0.01)','[0.01, 0.1)','[0.1, 1)','[1, 5)','[5, 10)','[10, 20)','≥ 20']
    a.barh(range(7),n,color=[st.COPPER]*2+[st.BLUE]*5,height=.62,zorder=3)
    for i,v in enumerate(n):a.text(v+7,i,str(v),va='center',fontsize=9)
    a.set(yticks=range(7),yticklabels=labels,xlabel='连续证明区间数',ylabel='裕量范围 / dB',xlim=(0,610),xticks=[0,100,200,300,400,500,600],ylim=(6.6,-.7));old.clean(a)
    a.text(310,.3,'最小裕量 0.003096 dB\n共 1259 个区间',fontsize=9,color=st.COPPER,linespacing=1.7)
    save(f,'q3_margin')

if __name__=='__main__':
    e,trace=evidence();tradeoff();routes();gantt();switch(trace);margins(e)
