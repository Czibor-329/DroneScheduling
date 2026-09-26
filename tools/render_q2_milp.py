"""Rebuild Q2 figures/tables from immutable campaign01 selected solutions."""
from pathlib import Path
import json, csv, hashlib, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib import patheffects
from openpyxl import load_workbook
import rasterio
from rasterio.windows import from_bounds

ROOT=Path(__file__).resolve().parents[2]
PAPER=ROOT/'paper'; DATA=ROOT/'outputs/q2_gurobi/campaign01'
FIG=PAPER/'figures'; TAB=PAPER/'src/tables'
plt.rcParams.update({'font.family':'Microsoft YaHei','font.size':10,'axes.unicode_minus':False,'pdf.fonttype':42})
ids=[f'R{i}' for i in range(1,9)]+[f'H{i}' for i in range(1,5)]
display_id={i:(f'R{8+int(i[1:])}' if i.startswith('H') else i) for i in ids}
sel={i:json.loads((DATA/f'selected/{i}/selection.json').read_text(encoding='utf-8')) for i in ids}
m={i:v['result'] for i,v in sel.items()}
rows=list(csv.DictReader((DATA/'selected/R1/sorties.csv').open(encoding='utf-8-sig')))
colors=dict(zip(sorted({r['drone'] for r in rows}),['#0072B2','#56B4E9','#332288','#882255','#009E73','#447744','#D55E00','#AA6600']))
def save(fig,name):
    fig.savefig(FIG/f'{name}.pdf',bbox_inches='tight')
    fig.savefig(FIG/f'{name}.png',dpi=180,bbox_inches='tight');plt.close(fig)
def table(name,header,body,fmt):
    (TAB/name).write_text('\\begin{tabular}{'+fmt+'}\n\\toprule\n'+header+'\\\\\n\\midrule\n'+'\n'.join(' & '.join(r)+'\\\\' for r in body)+'\n\\bottomrule\n\\end{tabular}\n',encoding='utf-8')

# Full-width two-line headers; highlight within the on-time comparison group.
columns=[('H',60,'加权平均交付','min'),('D',60,'最后交付','min'),('late_boxes',1,'逾期箱数','箱'),('L',1,'加权逾期','加权h'),('N',1,'运输架次','次'),('E',1,'运输能耗','kWh'),('T',60,'最后返航','min')]
ontime=[i for i in ids if not m[i]['late_boxes']]
symbols=[r'$H$/min',r'$D_{\max}$/min',r'$Q$/箱',r'$L$/加权h',r'$N$/次',r'$E$/kWh',r'$C_{\max}$/min']
header='方案 & '+' & '.join(r'\shortstack{'+name+r'\\'+sym+'}' for (_,_,name,_),sym in zip(columns,symbols))

body=[]
for i in ids:
    label=(r'\textbf{'+display_id[i]+'}' if i in ['R1','H1'] else display_id[i])+(r'$^{*}$' if m[i]['late_boxes'] else '')
    cells=[label]
    for key,scale,_,_ in columns:
        value=m[i][key]/scale
        cell=f'{value:.0f}' if key in ['N','late_boxes'] else f'{value:.2f}'
        if key not in ['L','late_boxes'] and i in ontime and abs(m[i][key]-min(m[j][key] for j in ontime))<1e-6:
            cell=r'\textbf{'+cell+'}'
        cells.append(cell)
    body.append(' & '.join(cells)+r'\\')
(TAB/'table_q2_representatives.tex').write_text(r'\setlength{\tabcolsep}{2pt}\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}lrrrrrrr@{}}'+'\n'+r'\toprule'+'\n'+header+r'\\'+'\n'+r'\midrule'+'\n'+'\n'.join(body)+'\n'+r'\bottomrule'+'\n'+r'\end{tabular*}'+'\n',encoding='utf-8')
values=np.array([[m[i]['H']/60,m[i]['D']/60,m[i]['L'],m[i]['N'],m[i]['E'],m[i]['T']/60] for i in ids])
score=(values.max(0)-values)/np.maximum(values.ptp(0) if hasattr(values,'ptp') else np.ptp(values,axis=0),1e-12)
fig,ax=plt.subplots(figsize=(9,5.5));im=ax.imshow(score,cmap='Blues',vmin=0,vmax=1,aspect='auto')
ax.set_xticks(range(6),['加权平均\n交付 / min','最后交付\n/ min','加权逾期\n/ 加权h','架次','能耗 / kWh','返航 / min']);ax.xaxis.tick_top()
ax.set_yticks(range(12),[display_id[i]+(' *' if m[i]['late_boxes'] else '') for i in ids])
for j in range(12):
    for k in range(6):ax.text(k,j,f'{values[j,k]:.0f}' if k==3 else f'{values[j,k]:.2f}',ha='center',va='center',color='white' if score[j,k]>.65 else '#111111',fontsize=10)
ax.axhline(7.5,color='white',lw=3);fig.colorbar(im,ax=ax,pad=.025,label='列内相对表现（越深越好）',shrink=.8)
ax.set_xlabel('* 表示存在普通物资逾期；颜色不用于加权总分。',labelpad=12)
save(fig,'q2_policy_heatmap')
fig,ax=plt.subplots(figsize=(8.5,4.2))
offset={'R1':(9,-15),'R2':(10,10),'R4':(8,-18),'R5':(8,-15),'R6':(-55,10),'R7':(-70,10),'R8':(-65,-17),'H1':(-58,12),'H2':(8,10),'H3':(-65,0),'H4':(-65,-18)}
for i in ids:
    if i=='R3':continue
    r=m[i];c='#B3492C' if r['late_boxes'] else '#245D82'
    ax.scatter(r['T']/60,r['E'],s=65 if i!='R1' else 115,c=c,marker='s' if r['late_boxes'] else 'o',edgecolor='white',zorder=3)
    label=('R2/R3' if i=='R2' else display_id[i])+f" ({r['N']})"
    ax.annotate(label,(r['T']/60,r['E']),xytext=offset[i],textcoords='offset points',fontsize=9,arrowprops={'arrowstyle':'-','color':'#888','lw':.5})
ax.set(xlabel='最后返航时间 / min',ylabel='运输能耗 / kWh',xlim=(88,232),ylim=(56.8,70.6));ax.grid(alpha=.2)
ax.legend(handles=[Line2D([],[],marker='o',color='#245D82',ls='',label='全部按期'),Line2D([],[],marker='s',color='#B3492C',ls='',label='普通物资逾期')],loc='upper right');ax.set_title('标签括号内为架次；各指标取舍按政策解释',fontsize=10)
save(fig,'q2_policy_tradeoff')

if '--comparison-only' in sys.argv:
    print('Updated comparison labels only; original campaign01 results retained.')
    raise SystemExit(0)

# Grey DEM under actual planar flight segments; coordinates in local kilometres.
wb=load_workbook(ROOT/'dataset/无人机应急物资运输基础数据/调度中心与服务区.xlsx',data_only=True)
coords={r[0]:(float(r[2]),float(r[3])) for r in wb.active.values if isinstance(r[0],str) and (r[0]=='O01' or r[0].startswith('S') and r[0][1:].isdigit())}
lon0,lat0=coords['O01'];sx=111.32*np.cos(np.radians(lat0));sy=111.32
xy={k:((x-lon0)*sx,(y-lat0)*sy) for k,(x,y) in coords.items()}
lons,lats=np.array(list(coords.values())).T;bounds=(min(lons)-.009,min(lats)-.009,max(lons)+.018,max(lats)+.009)
with rasterio.open(next((ROOT/'dataset').rglob('*.tif'))) as ds:
    dem=ds.read(1,window=from_bounds(*bounds,ds.transform),out_shape=(700,700),masked=True)
extent=((bounds[0]-lon0)*sx,(bounds[2]-lon0)*sx,(bounds[1]-lat0)*sy,(bounds[3]-lat0)*sy)
fig,axes=plt.subplots(1,3,figsize=(11,5.3),sharex=True,sharey=True)
for ax,g in zip(axes,'ABC'):
    ax.imshow(dem,extent=extent,cmap='gray',vmin=float(np.percentile(dem.compressed(),1))-500,vmax=float(np.percentile(dem.compressed(),99))+100,origin='upper')
    rr=[r for r in rows if r['type']==g]
    for r in rr:
        nodes=r['route'].split('-');pts=[xy[k] for k in nodes];c=colors[r['drone']]
        for a,b in zip(pts,pts[1:]):
            ax.plot([a[0],b[0]],[a[1],b[1]],color=c,lw=1.2,alpha=.8)
            a,b=np.array(a),np.array(b);ax.annotate('',xy=a+.64*(b-a),xytext=a+.46*(b-a),arrowprops={'arrowstyle':'->','color':c,'lw':1.1})
    for k,(x,y) in xy.items():
        ax.scatter(x,y,s=40 if k=='O01' else 13,marker='*' if k=='O01' else 'o',c='black',zorder=5)
        txt=ax.annotate(k,(x,y),xytext=(3,4),textcoords='offset points',fontsize=9,zorder=6);txt.set_path_effects([patheffects.withStroke(linewidth=2,foreground='white')])
    ax.set_title(f'{g}型：{len(rr)}架次');ax.set_xlabel('相对O01向东 / km');ax.set_aspect('equal')
    ax.legend(handles=[Line2D([],[],color=colors[d],label=d,lw=2) for d in sorted({r['drone'] for r in rr})],loc='upper center',bbox_to_anchor=(.5,-.22),fontsize=9,ncol=2,framealpha=.9)
axes[0].set_ylabel('相对O01向北 / km');fig.tight_layout();save(fig,'q2_R1_routes')

T=m['R1']['T'];resource=[]
type_colors={'A':'#507699','B':'#679680','C':'#B77B54'}
for family in ['drone','battery']:
    devices=sorted({r[family] for r in rows});fig,ax=plt.subplots(figsize=(10,5.8 if family=='drone' else 6.2))
    for r in rows:
        y=devices.index(r[family]);start,end,charge_end=[float(r[k])/60 for k in ['start_s','return_s','charge_end_s']]
        ax.barh(y,end-start,left=start,height=.62,color=type_colors[r['type']],edgecolor='white',lw=0 if family=='battery' else 1.1,zorder=3)
        ax.text(start+.55,y,f"{int(r['sortie']):03d}",ha='left',va='center',color='white',fontsize=9,fontweight='bold',zorder=4)
        if family=='battery':ax.barh(y,charge_end-end,left=end,height=.62,color='#EDF0F4',edgecolor='#A2ADBB',hatch='////',lw=0,zorder=2)
    if family=='battery':ax.axvline(T/60,color='#64748B',ls='--',lw=.9,zorder=5)
    ticklabels=devices if family=='drone' else [d.replace('BAT-','') for d in devices]
    ax.set_yticks(range(len(devices)),ticklabels);ax.invert_yaxis();ax.set_xlabel('任务时刻 / min',fontsize=12,color='#192438')
    ax.grid(axis='x',color='#DCE3EC',lw=.8);ax.set_axisbelow(True);ax.set_xlim(left=0)
    for sp in ['top','right','left']:ax.spines[sp].set_visible(False)
    ax.spines['bottom'].set_color('#34445B');ax.tick_params(axis='y',length=0,labelsize=11,colors='#34445B');ax.tick_params(axis='x',labelsize=10,colors='#34445B')
    handles=[Patch(facecolor=type_colors[g],label=g+'型'+('执行' if family=='battery' else '')) for g in 'ABC']
    if family=='battery':
        handles += [Patch(facecolor='#EDF0F4',edgecolor='#A2ADBB',hatch='////',label='返航后充电'),Line2D([],[],color='#64748B',ls='--',label='最后返航')]
    ax.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,1.04),ncol=len(handles),frameon=False,fontsize=10)
    fig.tight_layout();save(fig,f'q2_R1_{family}_gantt')
for g,u,b in [('A',4,6),('B',2,4),('C',2,4)]:
    rr=[r for r in rows if r['type']==g];busy=sum(float(r['return_s'])-float(r['start_s']) for r in rr)
    charge=sum(max(0,min(T,float(r['charge_end_s']))-float(r['return_s'])) for r in rr)
    ev=sorted({0,T}|{max(0,min(T,float(r[k]))) for r in rr for k in ['start_s','charge_end_s']})
    full=sum(y-x for x,y in zip(ev,ev[1:]) if sum(float(r['start_s'])<=(x+y)/2<float(r['charge_end_s']) for r in rr)==b)
    resource.append([g,f'{u}/{b}',str(len(rr)),f'{100*busy/(u*T):.2f}',f'{100*busy/(b*T):.2f}',f'{100*charge/(b*T):.2f}',f'{full/60:.2f}'])
table('table_q2_R1_resources.tex',r'机型 & 机体/电池 & 架次 & 机体忙碌/\% & 电池执行/\% & 电池充电/\% & 占满/min',resource,'lrrrrrr')
table('table_q2_R1_routes.tex',r'架次 & 机号 & 中途访问顺序 & 箱数 & 开始/min & 返航/min',[[r['sortie'],r['drone'],r'$\to$'.join(r['route'].split('-')[1:-1]),str(sum(sum(v) for v in json.loads(r['cargo_counts']).values())),f"{float(r['start_s'])/60:.2f}",f"{float(r['return_s'])/60:.2f}"] for r in rows],'rllrrr')
manifest={'source':'outputs/q2_gurobi/campaign01/selected','sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for i in ids for p in (DATA/f'selected/{i}').glob('*.json')},'R1_resources':resource}
(PAPER/'tools/q2_asset_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'resources':resource,'R1':m['R1'],'H1':m['H1']},ensure_ascii=False,indent=2))
