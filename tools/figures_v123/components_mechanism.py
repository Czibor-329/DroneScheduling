"""Two approved-B manuscript figures, drawn only from frozen evidence.

Run with the bundled Python.  Interval times in the mechanism are an explicitly
labelled mathematical example; the atomic-unit edges are actual task relations.
"""
from pathlib import Path
import csv
import hashlib
import json

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

from style_b import (
    canvas, axmm, txt, line, rect, arrow, export,
    INK, GRAY, LINE, BLUE, TEAL, COPPER, PURPLE, OUT, SRC,
)

ROOT = Path(__file__).resolve().parents[3]


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def delta_axis(fig, bottom, height, names, values, colors, xlim, ticks, unit, digits):
    """Signed component differences use an explicit true-zero baseline."""
    ax = axmm(fig, 34, bottom, 70, height)
    y = np.arange(len(names))[::-1]
    ax.set(xlim=xlim, ylim=(-.55, len(names)-.4),
           yticks=y, yticklabels=names, xticks=ticks)
    ax.spines[['left', 'right', 'top']].set_visible(False)
    ax.spines['bottom'].set_color(LINE)
    ax.tick_params(axis='y', length=0, pad=7, colors=INK, labelsize=9)
    ax.tick_params(axis='x', length=2.5, pad=4, colors=GRAY, labelsize=8)
    ax.axvline(0, color=GRAY, lw=.8, zorder=1)
    for yy, val, col in zip(y, values, colors):
        if abs(val) > 1e-10:
            ax.barh(yy, val, height=.5, color=col, alpha=.95, zorder=2)
            text = f'{val:+.{digits}f}'
            ax.annotate(text, (val, yy),
                        xytext=(-4 if val < 0 else 4, 0), textcoords='offset points',
                        ha='right' if val < 0 else 'left', va='center', fontsize=8, color=col)
        else:
            ax.scatter(0, yy, s=17, marker='o', facecolor='white', edgecolor=GRAY, lw=.8, zorder=3)
            ax.annotate('0', (0, yy), xytext=(4, 0), textcoords='offset points',
                        va='center', fontsize=8, color=GRAY)
    ax.set_xlabel(unit, fontsize=8, color=GRAY, labelpad=5)
    return ax


def q1_components():
    source = SRC / 'q1_components.csv'
    data = {row['plan']: row for row in read_csv(source)}
    first, second = data['P1'], data['P2']
    energy_keys = ['horizontal', 'climb']
    time_keys = ['flight', 'prep', 'handoff', 'load']
    difference = lambda key: float(second[key]) - float(first[key])
    de = [difference(key) for key in energy_keys]
    dt = [difference(key) for key in time_keys]
    energies = [sum(float(plan[key]) for key in energy_keys) for plan in [first, second]]
    times = [sum(float(plan[key]) for key in time_keys) for plan in [first, second]]
    assert abs(sum(de) - (-.09738090024784)) < 1e-10
    assert abs(sum(dt) - 27.73269430391996) < 1e-10
    assert [int(first['sorties']), int(second['sorties'])] == [18, 19]

    fig = canvas(120)
    txt(fig, 6, 112, '节能不足0.1 kWh，却增加27.7 min', fontsize=13, fontweight='bold', va='center')
    txt(fig, 6, 103, 'Q1-C1 → Q1-C2：S008由1个C型架次改为2个B型架次，总架次18 → 19。',
        fontsize=9, color=GRAY, va='center')

    txt(fig, 6, 92, 'a  能耗的增减相互抵消', fontsize=10, fontweight='bold', va='center')
    rect(fig, 109, 61, 50, 28, '#EFF4F8')
    txt(fig, 113, 83, f'{sum(de):+.6f} kWh'.replace('-', '−'), fontsize=12,
        fontweight='bold', color=BLUE, va='center')
    txt(fig, 113, 75, f'{energies[0]:.6f} → {energies[1]:.6f}', fontsize=8, va='center')
    txt(fig, 113, 67, f'总能耗仅下降{-sum(de)/energies[0]*100:.4f}%', fontsize=9, color=GRAY, va='center')
    delta_axis(fig, 67, 19, ['水平飞行', '爬升', '合计'], de+[sum(de)],
               [TEAL, COPPER, BLUE], (-.30, .13), [-.2, -.1, 0, .1],
               '能耗变化 ΔE / kWh（Q1-C2 − Q1-C1）', 4)

    line(fig, (6, 55), (159, 55), color=LINE, lw=.7)
    txt(fig, 6, 49, 'b  增加的时间主要来自飞行', fontsize=10, fontweight='bold', va='center')
    rect(fig, 109, 17, 50, 28, '#F7F3ED')
    txt(fig, 113, 39, f'+{sum(dt):.4f} min', fontsize=12, fontweight='bold', color=COPPER, va='center')
    txt(fig, 113, 31, f'{times[0]:.4f} → {times[1]:.4f}', fontsize=8, va='center')
    txt(fig, 113, 23, '累计作业时间上升', fontsize=9, color=GRAY, va='center')
    delta_axis(fig, 17, 26, ['飞行', '准备', '交付', '装载', '合计'], dt+[sum(dt)],
               [TEAL, COPPER, PURPLE, GRAY, BLUE], (-1.5, 41), [0, 10, 20, 30],
               '时间变化 ΔT / min（Q1-C2 − Q1-C1）', 4)
    txt(fig, 6, 3, '分项差值均从零点起算；爬升增加抵消部分水平飞行节能，装载时间不变。',
        fontsize=8, color=GRAY, va='center')
    qa = export(fig, 'q1_components')
    qa.update({'evidence': {str(source.relative_to(ROOT)): sha(source)},
               'energy_kwh': {'P1': energies[0], 'P2': energies[1], 'component_differences': de, 'net': sum(de)},
               'time_min': {'P1': times[0], 'P2': times[1], 'component_differences': dt, 'net': sum(dt)},
               'zero_baseline': True,
               'layout': 'Two true-zero component-difference plots and separate total-change bands.'})
    (OUT / 'q1_components_qa.json').write_text(json.dumps(qa, ensure_ascii=False, indent=2), encoding='utf-8')
    plt.close(fig)
    return qa


def node(ax, x, y, label, color, radius=5.1, filled=False):
    ax.add_patch(Circle((x, y), radius, facecolor=color if filled else 'white', edgecolor=color, lw=1))
    ax.text(x, y, label, ha='center', va='center', fontsize=8, color='white' if filled else color)


def relay(ax, x, y, label='h'):
    ax.add_patch(Polygon([(x, y+3.5), (x+3.5, y), (x, y-3.5), (x-3.5, y)],
                         closed=True, facecolor='white', edgecolor=COPPER, lw=1))
    ax.text(x, y, label, ha='center', va='center', color=COPPER, fontsize=8)


def q4_mechanism():
    summary_path = SRC / 'q4_summary.json'
    summary = json.loads(summary_path.read_text(encoding='utf-8'))
    unit = ['S003', 'S007', 'S011', 'S015']
    assert unit in summary['units']
    tasks_path = SRC / 'q4_transport_tasks.csv'
    actual_edges = {frozenset(row['services'].split(',')) for row in read_csv(tasks_path)
                    if len(row['services'].split(',')) == 2}
    chain = ['S011', 'S007', 'S003', 'S015']
    required_edges = {frozenset(pair) for pair in zip(chain[:-1], chain[1:])}
    assert required_edges <= actual_edges
    intervals = [(0, 4), (2, 6), (4, 8)]
    peak = max(sum(s <= t < e for s, e in intervals) for t in range(9))
    assert peak == 2
    assert intervals[0][1] <= intervals[2][0]

    fig = canvas(125)
    txt(fig, 6, 117, '分区独立运行，来自三条配置规则', fontsize=13, fontweight='bold', va='center')
    txt(fig, 6, 108, '固定任务与时刻下，先绑定服务区，再分别配置资源。', fontsize=9, color=GRAY, va='center')
    txt(fig, 6, 98, 'a  跨区任务绑定为一个原子单元', fontsize=10, fontweight='bold', va='center')
    ax = axmm(fig, 6, 78, 153, 16)
    ax.set(xlim=(0,153), ylim=(0,16)); ax.axis('off')
    ax.add_patch(FancyBboxPatch((2,.8), 98, 14.5, boxstyle='round,pad=0,rounding_size=7',
                              facecolor='#EFF4F8', edgecolor=LINE, lw=.7))
    xs = [15,39,63,87]
    for x1, x2 in zip(xs[:-1], xs[1:]):
        ax.plot([x1+5.1,x2-5.1], [8,8], color=BLUE, lw=1.2)
    for x, label in zip(xs, chain): node(ax, x, 8, label, BLUE)
    arrow(ax, (103,8), (119,8), PURPLE, 1)
    node(ax, 134, 8, 'Gk', PURPLE, radius=7, filled=True)
    txt(fig, 128, 76, '整体分入同一组', fontsize=8, color=PURPLE, ha='center', va='center')
    txt(fig, 6, 74, '无向连线表示真实跨区联系，此例包含4个服务区。', fontsize=8, color=GRAY, va='center')
    line(fig, (6,69),(159,69), color=LINE, lw=.7)

    txt(fig, 6, 63, 'b  区间最大重叠数给出最少配置', fontsize=10, fontweight='bold', va='center')
    ax = axmm(fig, 21, 41, 81, 16)
    ax.set(xlim=(-.15,8.15), ylim=(-.15,1.95), xticks=[0,2,4,6,8],
           yticks=[1.35,.4], yticklabels=['设备1','设备2'])
    ax.spines[['left','right','top']].set_visible(False)
    ax.spines['bottom'].set_color(LINE)
    ax.tick_params(axis='y',length=0,pad=5,colors=INK,labelsize=8)
    ax.tick_params(axis='x',length=2,pad=3,labelsize=8)
    ax.axvspan(2,6, color='#F0ECF6', zorder=0)
    for lo, hi, yy, label, color in [(0,4,1.35,'任务1',BLUE), (4,8,1.35,'任务3',TEAL), (2,6,.4,'任务2',PURPLE)]:
        ax.add_patch(Rectangle((lo, yy-.27), hi-lo, .54, facecolor=color, edgecolor='white', lw=.6, zorder=2))
        ax.text((lo+hi)/2,yy,label,fontsize=8,color='white',ha='center',va='center',zorder=3)
    ax.axvline(4,color=GRAY,lw=.65,ls=(0,(2,2)),zorder=1)
    ax.set_xlabel('示意时间；区间为左闭右开',fontsize=8,labelpad=4,color=GRAY)
    txt(fig, 111, 53, '2 台', fontsize=12, fontweight='bold', color=PURPLE, va='center')
    txt(fig, 111, 46, '同时占用峰值 = 最少配置', fontsize=8, color=GRAY, va='center')
    txt(fig, 111, 39, 't = 4时，设备1接续任务3', fontsize=8, color=GRAY, va='center')
    line(fig, (6,31),(159,31),color=LINE,lw=.7)

    txt(fig, 6, 26, 'c  跨组中继保障复制为独立任务', fontsize=10,fontweight='bold',va='center')
    # A single shared relay becomes one full timed copy in each served group.
    ax = axmm(fig, 6, 6, 153, 17)
    ax.set(xlim=(0,153),ylim=(0,17));ax.axis('off')
    for x,col in [(11,BLUE),(39,TEAL)]:
        ax.plot([25,x],[12,4],color=GRAY,lw=.8,ls=(0,(3,2)),zorder=0)
        node(ax,x,4,'G1' if x==11 else 'G2',col,radius=3.8)
    relay(ax,25,12)
    ax.text(50,12,'1项',fontsize=9,color=COPPER,ha='center',va='center')
    arrow(ax,(60,8),(75,8),GRAY,1)
    for x, label, col, fc in [(96,'G1',BLUE,'#EFF4F8'),(137,'G2',TEAL,'#EDF6F4')]:
        ax.add_patch(FancyBboxPatch((x-13,.2),26,16.5,boxstyle='round,pad=0,rounding_size=3',
                                  facecolor=fc,edgecolor=LINE,lw=.65,zorder=-1))
        ax.plot([x,x],[4,12],color=col,lw=.8,ls=(0,(3,2)),zorder=0)
        relay(ax,x,12)
        node(ax,x,4,label,col,radius=3.8)
    ax.text(116.5,10,'+',fontsize=12,color=COPPER,ha='center',va='center')
    txt(fig,6,3,'时刻不变；每份中继任务的设备、能源与作业量分别计入对应组。',fontsize=8,color=GRAY,va='center')
    qa = export(fig, 'q4_mechanism')
    qa.update({'evidence': {str(p.relative_to(ROOT)): sha(p) for p in [summary_path,tasks_path]},
               'atomic_unit': unit, 'verified_undirected_edges': [list(p) for p in zip(chain[:-1],chain[1:])],
               'interval_example': {'intervals': intervals,'half_open':True,'peak':peak,'resource_assignment':[[1,3],[2]],
                                    'meaning':'Illustrative times, explicitly labelled; no empirical time claim.'},
               'relay_duplication': {'shared_tasks':1,'independent_copies':2,'unchanged_intervals':True},
               'layout':'Three graphic rows: connected component, interval coloring, and a duplicated relay topology.'})
    (OUT / 'q4_mechanism_qa.json').write_text(json.dumps(qa, ensure_ascii=False, indent=2), encoding='utf-8')
    plt.close(fig)
    return qa


if __name__ == '__main__':
    results = [q1_components(), q4_mechanism()]
    print(json.dumps([{k: v for k,v in item.items() if k in ['name','size_mm','text_outside_canvas','missing_glyphs','forbidden_visible_terms','svg_editable_text']}
                      for item in results],ensure_ascii=False,indent=2))
