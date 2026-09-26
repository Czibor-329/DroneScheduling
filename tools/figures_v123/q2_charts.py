"""Q2 quantitative figures in the approved B style; frozen pre-selection R1.

Run this file directly with Python. Numerical inputs and the cropped terrain
visualization are frozen beside the figures. The raw DEM is only needed when
the frozen terrain visualization is absent.
This module does not read manuscript sections or Q3 assets.
"""
from pathlib import Path
from collections import Counter
import csv
import json
import hashlib

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import matplotlib.patheffects as pe
from matplotlib.ticker import FixedLocator, FormatStrFormatter
from pyproj import Geod

from style_b import canvas, axmm, txt, line, rect, export, OUT, SRC
from style_b import INK, GRAY, LINE, BLUE, TEAL, COPPER, PURPLE

COLORS = {'A': BLUE, 'B': TEAL, 'C': COPPER}
PALES = {'A': '#EEF4F8', 'B': '#EEF6F5', 'C': '#F8F3ED'}
EVIDENCE = json.loads((SRC / 'q2_evidence.json').read_text(encoding='utf-8'))
QA = []


def rows(name):
    with (SRC / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def clean_axis(ax, grid='y'):
    ax.spines[['top', 'right', 'left']].set_visible(False)
    ax.spines['bottom'].set_color(LINE)
    ax.tick_params(axis='both', length=2.5, width=.6, colors=GRAY, labelsize=8)
    ax.set_axisbelow(True)
    if grid:
        ax.grid(axis=grid, color=LINE, lw=.55, alpha=.6)


def heading(fig, h, title, sub):
    txt(fig, 6, h-10, title, fontsize=13, fontweight='bold', va='top')
    txt(fig, 6, h-22, sub, fontsize=9, color=GRAY, va='top')


def save(fig, name, numerical):
    q = export(fig, name)
    q['numerical_checks'] = numerical
    q['visual_review'] = 'pending'
    QA.append(q)
    plt.close(fig)


def delivery():
    data = rows('q2_delivery_improvement.csv')
    for r in data:
        for k in ['R1_delivery_s', 'R1plus_delivery_s', 'earlier_by_s', 'weight']:
            r[k] = float(r[k])
    pos = sum(r['earlier_by_s'] > 1e-5 for r in data)
    neg = sum(r['earlier_by_s'] < -1e-5 for r in data)
    same = len(data)-pos-neg
    assert (pos, neg, same) == (14, 5, 61)
    assert max(abs(r['earlier_by_s'] - r['R1_delivery_s'] + r['R1plus_delivery_s']) for r in data) < 1e-8
    changed = sorted([r for r in data if abs(r['earlier_by_s']) > 1e-5], key=lambda r: -r['earlier_by_s'])
    h = 149
    fig = canvas(h)
    heading(fig, h, '交付择优：总体等待缩短，个别货箱延后', '固定23架次；加权平均交付时间缩短26.91 s。')
    rect(fig, 6, 105, 153, 14, '#F3F6F8')
    for x, n, label, color in [(10, pos, '箱提前', BLUE), (61, neg, '箱延后', COPPER), (112, same, '箱不变', GRAY)]:
        txt(fig, x, 113, str(n), fontsize=12, color=color, fontweight='bold', va='center')
        txt(fig, x+14, 113, label, fontsize=9, va='center')
    txt(fig, 6, 99, 'a', fontsize=10, fontweight='bold')
    txt(fig, 13, 99, '19箱的交付变化', fontsize=9, fontweight='bold')
    txt(fig, 115, 99, 'b  累计交付', fontsize=9, fontweight='bold')
    ax = axmm(fig, 36, 30, 67, 64)
    y = np.arange(len(changed))
    d = np.array([r['earlier_by_s']/60 for r in changed])
    ax.axvspan(-30, 0, color='#FAF4EE', zorder=0)
    ax.axvspan(0, 30, color='#F0F5F9', zorder=0)
    ax.axvline(0, color=GRAY, lw=.7)
    for yy, dd in zip(y, d):
        c = BLUE if dd > 0 else COPPER
        ax.plot([0, dd], [yy, yy], color=c, lw=1.2, zorder=2)
        ax.scatter(dd, yy, s=22, marker='o' if dd > 0 else 's', color=c, zorder=3)
    ax.set(xlim=(-30, 30), ylim=(len(changed)-.4, -.6), yticks=y,
           yticklabels=[r['box'] for r in changed], xticks=[-30, -15, 0, 15, 30], xlabel='提前量 / min')
    clean_axis(ax, None)
    ax.tick_params(axis='y', length=0, labelcolor=INK, labelsize=8)
    ax.xaxis.labelpad=3
    # The sign convention is explicit and consistent with the box-level CSV.
    txt(fig, 42, 95.2, '负值：延后', fontsize=8, color=COPPER)
    txt(fig, 79, 95.2, '正值：提前', fontsize=8, color=BLUE)
    bx = axmm(fig, 117, 30, 42, 64)
    for key, col, ls, label in [('R1_delivery_s', GRAY, '-', 'R1择优前'),
                                ('R1plus_delivery_s', BLUE, '--', 'R1择优后')]:
        values = np.sort([r[key]/60 for r in data])
        bx.step(np.r_[0, values], np.arange(81), where='post', color=col, ls=ls, lw=1.25, label=label)
    bx.set(xlim=(0, 92), ylim=(0, 82), xticks=[0,30,60,90], yticks=[0,20,40,60,80], xlabel='时间 / min')
    clean_axis(bx, 'y')
    bx.text(0, 1.015, '箱数', transform=bx.transAxes, fontsize=8, color=GRAY)
    bx.legend(loc='lower right', frameon=False, fontsize=8, handlelength=1.5, handletextpad=.5, borderaxespad=.2)
    txt(fig, 6, 12, '提前量＝择优前交付时刻－择优后交付时刻；显示完整货箱编号。', fontsize=8, color=GRAY)
    txt(fig, 6, 6, '能耗与最后返航时刻不变；医疗物资平均交付提前22.46 s。', fontsize=8, color=GRAY)
    save(fig, 'q2_delivery_improvement', {'boxes': len(data), 'earlier': pos, 'later': neg, 'unchanged': same,
        'sign': 'pre-selection minus post-selection', 'weighted_mean_gain_s': EVIDENCE['improvement_seconds']['H'],
        'empirical_cumulative_steps': True})


def robustness():
    data = rows('q2_robustness.csv')
    x = np.array([float(r['increase_pct']) for r in data])
    soc = np.array([float(r['minimum_SOC_pct']) for r in data])
    cost = np.array([float(r['repaired_Cmax_increase_s']) for r in data])
    feasible = np.array([r['repair_feasible'] == 'True' for r in data])
    boundary = EVIDENCE['headroom'] * 100
    assert feasible.tolist() == [True, True, True, True, False]
    h = 114
    fig = canvas(h)
    heading(fig, h, 'R1择优前：能量余量与电池接续的限制', '能耗统一上调；排程修复仅沿原机体与电池任务链推迟。')
    for x0, value, caption, col in [(7, '+0.12345%', '固定任务的能耗增幅上限', COPPER),
                                  (91, '+0.95 s', '能耗增幅0.10%时的返航代价', BLUE)]:
        line(fig, (x0, h-30), (x0+66, h-30), color=col, lw=1.6)
        txt(fig, x0, h-36, value, fontsize=12, color=col, fontweight='bold', va='top')
        txt(fig, x0, h-43, caption, fontsize=8, color=GRAY, va='top')
    ax = axmm(fig, 19, 29, 59, 34)
    ax.axhspan(19.98, 20, color='#FAF2E9', zorder=0)
    ax.axhline(20, color=COPPER, ls='--', lw=.9, zorder=1)
    ax.axvline(boundary, color=COPPER, ls=':', lw=.85)
    ax.scatter(x[feasible], soc[feasible], color=BLUE, s=27, zorder=3)
    ax.scatter(x[~feasible], soc[~feasible], color=COPPER, marker='x', s=34, linewidths=1.4, zorder=4)
    ax.set(xlim=(-.006,.137), ylim=(19.988,20.108), xticks=[0,.05,.10],
           yticks=[20.00,20.05,20.10], xlabel='能耗增幅 / %', ylabel='最小返航SOC / %')
    ax.yaxis.set_major_formatter(FormatStrFormatter('%.2f'))
    clean_axis(ax, 'y')
    ax.text(.012, 20.002, '20%下限', color=COPPER, fontsize=8, va='bottom')
    bx = axmm(fig, 100, 29, 59, 34)
    bx.scatter(x[feasible], cost[feasible], color=BLUE, s=28, zorder=3)
    bx.set(xlim=(-.006,.137), ylim=(-.05,1.23), xticks=[0,.05,.10], yticks=[0,.5,1],
           xlabel='能耗增幅 / %', ylabel='最后返航增加 / s')
    clean_axis(bx, 'y')
    # The energy-infeasible schedule has no valid repair cost and is not plotted
    # as a quantitative cost point; a separate annotation identifies this case.
    txt(fig, 6, 16, '能耗增加0.10%时，原排程出现4处电池接续冲突；顺延后恢复可行。', fontsize=8, color=GRAY)
    txt(fig, 6, 9, '0.13%：能量不可行，返航代价不定义；推迟起飞也无法修复。', fontsize=8, color=COPPER)
    txt(fig, 6, 3, '圆点为离散试验；不连线或插值。左图×表示能量不可行。', fontsize=8, color=GRAY)
    save(fig, 'q2_robustness', {'increments_pct': x.tolist(), 'repair_feasible': feasible.tolist(),
        'energy_headroom_pct': boundary, 'cost_for_energy_infeasible_case_excluded': True,
        'interpolation': False, 'cost_s_at_0_10pct': float(cost[2])})


def routes():
    data = rows('q2_R1_routes.csv')
    nodes = {}
    for r in data:
        for end in ['origin', 'destination']:
            nodes[r[end]] = {'lon': float(r[end+'_lon']), 'lat': float(r[end+'_lat'])}
    gantt = rows('q2_R1_drone_gantt.csv')
    counts = Counter(r['type'] for r in gantt)
    assert len(nodes) == 16 and len(gantt) == 23
    root = Path(__file__).resolve().parents[3]
    dem_path = root / 'dataset/镇龙乡地理空间数据/镇龙乡及周边地理数据/数字高程模型数据（DEM）/镇龙乡及周边30米DEM.tif'
    xs = [p['lon'] for p in nodes.values()]; ys = [p['lat'] for p in nodes.values()]
    xmin, xmax = min(xs)-.007, max(xs)+.008
    ymin, ymax = min(ys)-.007, max(ys)+.007
    h = 139
    fig = canvas(h)
    heading(fig, h, 'R1择优前：三类机型的运输路径', '23架次覆盖15个服务区；同机型的重复往返航段合并显示。')
    styles = {'A':'-', 'B':'--', 'C':':'}
    for j, g in enumerate('ABC'):
        xx = 7+j*51
        line(fig, (xx, h-33), (xx+10, h-33), color=COLORS[g], lw=1.7, ls=styles[g])
        txt(fig, xx+13, h-33, f'{g}型  {counts[g]}架次', va='center', fontsize=9, fontweight='bold')
    ax = axmm(fig, 18, 25, 128, 73)
    terrain_path=SRC/'q2_route_terrain_visualization.npz'
    terrain_metadata=SRC/'q2_route_terrain_visualization.json'
    if not terrain_path.exists():
        import rasterio
        from rasterio.windows import from_bounds
        from rasterio.enums import Resampling
        with rasterio.open(dem_path) as ras:
            win=from_bounds(xmin,ymin,xmax,ymax,ras.transform).round_offsets().round_lengths()
            step=max(1,int(np.ceil(max(win.height,win.width)/600)))
            shape=(int(np.ceil(win.height/step)),int(np.ceil(win.width/step)))
            dem=ras.read(1,window=win,out_shape=shape,masked=True,resampling=Resampling.average)
            bounds=rasterio.windows.bounds(win,ras.transform)
            np.savez_compressed(terrain_path,elevation_m=dem.astype('float32').filled(np.nan),bounds=np.array(bounds))
            terrain_metadata.write_text(json.dumps({'purpose':'Cropped terrain for visualization only, not a reconstruction of the original DEM',
                'source':str(dem_path.relative_to(root)),'source_sha256':hashlib.sha256(dem_path.read_bytes()).hexdigest(),
                'crs':str(ras.crs),'bounds_left_bottom_right_top':list(bounds),'shape':shape,
                'resampling':'average','maximum_visualization_dimension_px':600,'original_window_pixels':[int(win.height),int(win.width)]},
                ensure_ascii=False,indent=2),encoding='utf-8')
    with np.load(terrain_path) as terrain:
        dem=terrain['elevation_m'];bounds=terrain['bounds']
        im=ax.imshow(np.ma.masked_invalid(dem),extent=[bounds[0],bounds[2],bounds[1],bounds[3]],
                     cmap='Greys',vmin=0,vmax=800,alpha=.50,interpolation='nearest',zorder=0)
    # Wider solid A routes remain visible beneath overlapping dashed B/C routes.
    for g in 'ABC':
        for r in data:
            if r['type'] != g: continue
            p, q = nodes[r['origin']], nodes[r['destination']]
            ax.plot([p['lon'], q['lon']], [p['lat'], q['lat']], color=COLORS[g], ls=styles[g],
                    lw=1.5 if g=='A' else 1.3, alpha=.92, zorder=2)
    offsets={'O01':(-4,-14),'S001':(5,5),'S002':(5,-7),'S003':(-3,-13),
             'S004':(4,-3),'S005':(5,-3),'S006':(4,-8),'S007':(-5,5),
             'S008':(-2,6),'S009':(5,5),'S010':(-2,-13),'S011':(-6,-11),
             'S012':(5,3),'S013':(5,-4),'S014':(4,-4),'S015':(-5,4)}
    for code, p in nodes.items():
        ax.scatter(p['lon'], p['lat'], marker='s' if code=='O01' else 'o',
                   s=33 if code=='O01' else 19, facecolors=INK if code=='O01' else 'white',
                   edgecolors=INK, lw=.75, zorder=5)
        dx, dy = offsets[code]
        label = ax.annotate(code, (p['lon'],p['lat']), xytext=(dx,dy), textcoords='offset points',
                            fontsize=8, ha='right' if dx<0 else 'left', color=INK, zorder=7)
        label.set_path_effects([pe.withStroke(linewidth=2.6, foreground='white')])
    ax.set(xlim=(xmin,xmax), ylim=(ymin,ymax), xticks=[109.18,109.22,109.26],
           yticks=[23.01,23.04,23.07], xlabel='经度 / °E', ylabel='纬度 / °N')
    ax.set_aspect(1/np.cos(np.deg2rad(np.mean(ys))))
    ax.ticklabel_format(useOffset=False,style='plain')
    clean_axis(ax, None)
    lat0=ymin+.004;lon0=xmin+.006
    lon1,_,_=Geod(ellps='WGS84').fwd(lon0,lat0,90,2000)
    ax.plot([lon0,lon1],[lat0,lat0],color=INK,lw=1.8,zorder=6)
    ax.text((lon0+lon1)/2,lat0+.0015,'2 km',ha='center',fontsize=8,color=INK)
    cx = axmm(fig, 151, 42, 2.2, 37)
    cb=fig.colorbar(im,cax=cx,ticks=[0,400,800])
    cb.outline.set_visible(False);cb.ax.tick_params(labelsize=8,length=2)
    txt(fig, 147, 84, '高程', fontsize=8, color=GRAY)
    txt(fig, 151, 80, '/ m', fontsize=8, color=GRAY)
    txt(fig, 6, 10, '方形为调度中心O01，圆形为服务区；颜色与线型共同标识机型。', fontsize=8, color=GRAY)
    txt(fig, 6, 4, '线路表示任务访问关系；航段高度由逐段地形包络与安全净空确定。', fontsize=8, color=GRAY)
    save(fig, 'q2_R1_routes', {'unique_type_edges': len(data), 'nodes': len(nodes), 'trip_counts': dict(counts),
        'geographic_coordinates': 'WGS84', 'terrain_visualization':terrain_path.name, 'scale_m':2000,
        'duplicate_same_type_edges_merged': True, 'terrain_range_m':[float(np.nanmin(dem)),float(np.nanmax(dem))],
        'terrain_color_range_m':[0,800], 'terrain_color_clipping_pixels':int(np.sum((dem<0)|(dem>800)))})


def gantt(kind):
    battery = kind == 'battery'
    name = 'q2_R1_battery_gantt' if battery else 'q2_R1_drone_gantt'
    data = rows(name+'.csv')
    for r in data:
        for k in ['start_min','return_min','available_min']: r[k]=float(r[k])
        r['trip']=int(r['trip'])
    resources = sorted(set(r['resource'] for r in data))
    type_by_resource={r['resource']:r['type'] for r in data}
    assert len(resources)==(14 if battery else 8)
    assert len(data)==23 and sorted(r['trip'] for r in data)==list(range(1,24))
    overlap=[]
    for resource in resources:
        intervals=sorted([r for r in data if r['resource']==resource],key=lambda r:r['start_min'])
        for a,b in zip(intervals,intervals[1:]):
            if a['available_min']>b['start_min']+1e-7:overlap.append((resource,a['trip'],b['trip']))
    assert not overlap
    h=148 if battery else 116
    fig=canvas(h)
    heading(fig,h, 'R1择优前：电池充满后才能接续' if battery else 'R1择优前：机体返航后即可接续',
            '14块电池承担23架次；返航后的充电区间仍占用电池。' if battery else '8架机体承担23架次；任务条覆盖准备、装载、飞行与交接。')
    cmax=max(r['return_min'] for r in data)
    xmax=140 if battery else 100
    # Dedicated legend row avoids shrinking either the timeline or resource IDs.
    for j,g in enumerate('ABC'):
        xx=7+32*j
        rect(fig,xx,h-34,5,3,COLORS[g]);txt(fig,xx+7,h-32.5,f'{g}型任务',fontsize=9,va='center')
    if battery:
        legend_ax=axmm(fig,108,h-35,6,5);legend_ax.set_axis_off()
        legend_ax.add_patch(plt.Rectangle((.05,.25),.9,.6,facecolor='white',edgecolor=GRAY,hatch='////',lw=.5))
        txt(fig,116,h-32.5,'充电占用',fontsize=9,va='center')
    ax=axmm(fig,25,25,134,h-66)
    for g in 'ABC':
        ids=[i for i,r in enumerate(resources) if type_by_resource[r]==g]
        ax.axhspan(min(ids)-.45,max(ids)+.45,color=PALES[g],zorder=0)
    for j,resource in enumerate(resources):
        for r in data:
            if r['resource']!=resource:continue
            st,ret,end=r['start_min'],r['return_min'],r['available_min']
            col=COLORS[r['type']]
            if battery:
                ax.broken_barh([(ret,end-ret)],(j-.29,.58),facecolors='white',edgecolors=col,
                               hatch='////',lw=.65,zorder=2)
            ax.broken_barh([(st,ret-st)],(j-.29,.58),facecolors=col,edgecolors='white',lw=.5,zorder=3)
            ax.text((st+ret)/2,j,f'{r["trip"]:02d}',ha='center',va='center',fontsize=8,color='white',zorder=4)
    ax.axvline(cmax,color=INK,ls='--',lw=.85,zorder=5)
    ax.text(cmax-.6,-.80,f'最后返航 {cmax:.2f} min',ha='right',va='bottom',fontsize=8,color=INK)
    labels=[r.replace('BAT-','') if battery else f'{r} ({type_by_resource[r]})' for r in resources]
    ax.set(xlim=(0,xmax),ylim=(len(resources)-.55,-1.1),yticks=np.arange(len(resources)),yticklabels=labels,
           xticks=np.arange(0,xmax+1,20),xlabel='从开始准备起计时 / min')
    clean_axis(ax,'x');ax.tick_params(axis='y',length=0,labelsize=9,labelcolor=INK)
    txt(fig,6,12,'数字为架次编号；占用区间采用左闭右开口径。',fontsize=8,color=GRAY)
    txt(fig,6,5,'机体释放与电池可复用时刻分开计算；充电延伸至全部运输返航之后。' if battery else
        '同一机体的相邻任务不重叠；空白区间表示机体等待。',fontsize=8,color=GRAY)
    save(fig,name,{'resources':len(resources),'trips':len(data),'overlaps':overlap,'Cmax_min':cmax,
        'last_available_min':max(r['available_min'] for r in data),'half_open_intervals':True,
        'schedule':'pre-selection R1','axis_origin_min':0,'resource_type_counts':dict(Counter(type_by_resource.values()))})


if __name__=='__main__':
    delivery()
    robustness()
    routes()
    gantt('aircraft')
    gantt('battery')
    sources=['q2_delivery_improvement.csv','q2_robustness.csv','q2_R1_routes.csv',
             'q2_R1_drone_gantt.csv','q2_R1_battery_gantt.csv','q2_evidence.json',
             'q2_route_terrain_visualization.npz','q2_route_terrain_visualization.json']
    report={'figures':QA,'inputs_sha256':{f:hashlib.sha256((SRC/f).read_bytes()).hexdigest() for f in sources},
            'font_sizes_pt':{'title':13,'key_number':12,'body':9,'secondary':8},
            'scope':'Five Q2 quantitative figures; no Q3 assets or manuscript source accessed',
            'notes':'Offline rebuild uses source_data, including a cropped terrain visualization array. No Nature skill used.'}
    (OUT/'q2_charts_qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'figures':[q['name'] for q in QA],'qa':str(OUT/'q2_charts_qa.json')},ensure_ascii=False))
