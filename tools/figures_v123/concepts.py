"""Six approved-style conceptual figures; illustrative geometry/state diagrams only.

Scientific definitions follow manuscript sections 3--5.  No Q3 body is read.
Run directly from any directory; outputs stay in paper/figures/revisionC.
"""
import json
from itertools import combinations
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.text import Text
from style_b import (canvas, axmm, txt, line, rect, arrow, export,
                     INK, GRAY, LINE, BLUE, TEAL, COPPER, PURPLE, OUT)

PALE_BLUE = '#EDF3F8'
PALE_TEAL = '#ECF5F4'
PALE_COPPER = '#F7F1E9'
PALE_PURPLE = '#F2EEF7'
QA = []


def surface(fig, height):
    ax = axmm(fig, 0, 0, 165, height)
    ax.set(xlim=(0, 165), ylim=(0, height))
    ax.axis('off')
    return ax


def heading(fig, height, title, subtitle=None):
    txt(fig, 6, height-8, title, fontsize=13, fontweight='bold', va='center')
    if subtitle:
        txt(fig, 6, height-17, subtitle, fontsize=9, color=GRAY, va='center')


def label(ax, x, y, text, size=9, color=INK, weight='normal', **kw):
    return ax.text(x, y, text, fontsize=size, color=color,
                   fontweight=weight, va='center', **kw)


def cargo(ax, x, y, numbers, color=BLUE, cell=8, gap=2, height=7, group=False):
    """Small indivisible boxes; x and y denote the lower-left corner."""
    width = len(numbers)*cell+(len(numbers)-1)*gap
    if group:
        ax.add_patch(Rectangle((x-2, y-1.5), width+4, height+3,
                               facecolor=PALE_BLUE if color == BLUE else PALE_TEAL,
                               edgecolor=color, lw=.65, zorder=1))
    for i, number in enumerate(numbers):
        xx = x+i*(cell+gap)
        ax.add_patch(Rectangle((xx, y), cell, height, facecolor='white',
                               edgecolor=color, lw=.8, zorder=2))
        label(ax, xx+cell/2, y+height/2, f'$b_{number}$', 9, color, ha='center', zorder=3)
    return width


def finish(fig, name, conclusion, limits):
    # Independent text-intersection screen supplements shared export QA.
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    texts = [t for t in fig.findobj(match=Text)
             if t.get_visible() and t.get_text().strip()]
    overlaps = []
    for left, right in combinations(texts, 2):
        a, b = left.get_window_extent(renderer), right.get_window_extent(renderer)
        dx = min(a.x1, b.x1)-max(a.x0, b.x0)
        dy = min(a.y1, b.y1)-max(a.y0, b.y0)
        if dx > 1 and dy > 1:
            overlaps.append([left.get_text(), right.get_text(), round(dx*dy, 2)])
    result = export(fig, name)
    result.update({'conclusion':conclusion, 'interpretation_limits':limits,
                   'text_intersections':overlaps,
                   'minimum_text_pt':min(t.get_fontsize() for t in texts),
                   'visual_review':'pending'})
    QA.append(result)
    print(name, 'text_intersections', overlaps, flush=True)
    plt.close(fig)


def arc_geometry():
    h = 94
    fig = canvas(h)
    heading(fig, h, '沿线最高地形决定巡航高度')
    txt(fig, 82.5, 75,
        r'$H_{ij}=\max\{z_{\max}+50,\ z_i,\ z_j\}$',
        fontsize=12, color=BLUE, ha='center', va='center')
    ax = surface(fig, h)
    xx = np.array([25, 32, 41, 48, 60, 70, 79, 87, 98, 110, 121, 139])
    yy = np.array([24, 27, 23, 30, 37, 34, 48, 37, 41, 33, 29, 30])
    ax.fill_between(xx, 20, yy, color='#E9ECEE', zorder=0)
    ax.plot(xx, yy, color='#A6B2B9', lw=.9)
    # The illustrative route is horizontal at H and vertical at each endpoint.
    start, end, cruise = (28, 28), (135, 35), 65
    for p, q in [(start, (28, cruise)), ((28, cruise), (135, cruise)),
                 ((135, cruise), end)]:
        arrow(ax, p, q, color=BLUE, lw=1.5)
    ax.scatter([start[0], end[0]], [start[1], end[1]], s=28,
               facecolors='white', edgecolors=BLUE, linewidths=1.2, zorder=5)
    arrow(ax, (19, 28), (19, cruise), style='<->')
    arrow(ax, (146, 35), (146, cruise), style='<->')
    label(ax, 12, 46.5, '爬升\n$h^+_{ij}$', 9, BLUE, ha='center', linespacing=1.5)
    label(ax, 154, 50, '下降\n$h^-_{ij}$', 9, BLUE, ha='center', linespacing=1.5)
    arrow(ax, (79, 48.3), (79, cruise-.2), color=COPPER, style='<->')
    label(ax, 84, 56.5, '净空 ≥ 50 m', 9, COPPER)
    label(ax, 69, 43, '沿线最高地形', 8, GRAY, ha='right')
    ax.plot([70, 78.5], [43, 47.5], lw=.7, color=GRAY)
    label(ax, 29, 16, r'起点 $i$ · 作业海拔 $z_i$', 9, ha='left')
    label(ax, 136, 16, r'终点 $j$ · 作业海拔 $z_j$', 9, ha='right')
    arrow(ax, (28, 10), (135, 10), style='<->')
    label(ax, 82, 5, r'水平测地距离 $d_{ij}$（纵横比例仅为示意）', 8, GRAY, ha='center')
    finish(fig, 'arc_geometry',
           '地形净空与两端作业海拔共同确定巡航高度；爬升与下降分别由各端点决定。',
           '图形不是实际地形剖面；50 m为题设净空，任何几何长度均不可从图上读数。')


def common_model_uses():
    h = 110
    fig = canvas(h)
    heading(fig, h, '公共物理量连接四问的不同决策',
            '左侧按依赖顺序计算，右侧按各问所需调用')
    ax = surface(fig, h)
    rect(fig, 6, 19, 73, 68, PALE_BLUE)
    stages = [
        (80, '01', '地形与节点', r'$d_{ij},\ H_{ij},\ h^+_{ij},\ h^-_{ij}$'),
        (63, '02', '逐段计算', r'剩余载荷 $q$ · 时间 $t$ · 能耗 $E$'),
        (46, '03', '架次汇总', r'交付偏移 $\delta$ · 时长 $T$ · 返航SOC'),
        (29, '04', '资源占用', r'机体 $[a,a+T)$ · 电池 $[a,a+T+\tau)$')]
    for y, num, title, quantities in stages:
        label(ax, 10, y+1, num, 9, BLUE, 'bold')
        label(ax, 20, y+1, title, 12, INK, 'bold')
        label(ax, 20, y-6, quantities, 8 if num == '04' else 9, GRAY)
        if num != '04':
            arrow(ax, (13, y-3), (13, y-11), color=BLUE, lw=.8)
    # A collector and distributor express a shared interface, not a false 1:1 map.
    ax.plot([81, 83, 83, 81], [83, 83, 23, 23], color=GRAY, lw=.8)
    arrow(ax, (83, 53), (88, 53), color=GRAY)
    ax.plot([90, 90], [26, 80], color=LINE, lw=.9)
    ax.plot([88, 90], [53, 53], color=GRAY, lw=.8)
    outputs = [
        (80, '问题一', '安全载荷与完整组批', BLUE),
        (63, '问题二', '逐箱时限与双资源接续', TEAL),
        (46, '问题三', '轨迹与遮挡；中继耗电另计', COPPER),
        (29, '问题四', '固定任务区间与独立资源峰值', PURPLE)]
    for y, title, detail, color in outputs:
        arrow(ax, (90, y), (96, y), color=color, lw=.9)
        label(ax, 99, y+1, title, 12, color, 'bold')
        label(ax, 99, y-6, detail, 8, GRAY)
        ax.plot([99, 158], [y-10, y-10], color=LINE, lw=.6)
    label(ax, 10, 9.5, '问题四继承固定联合任务；重新分组不改变航线与任务时长。', 8, GRAY)
    finish(fig, 'common_model_uses',
           '统一几何、航段、架次和资源计算按各问目标形成决策输入。',
           '中继的水平耗电关系与运输机分别使用；问题四仅继承固定区间，不重新计算任务。')


def q1_batch_selection():
    h = 110
    fig = canvas(h)
    heading(fig, h, '候选可重叠，完整方案须恰好覆盖')
    ax = surface(fig, h)
    label(ax, 6, 88.5, '同一区完整货箱', 9, GRAY)
    cargo(ax, 56, 85, [1, 2, 3, 4, 5], cell=12, gap=6, height=7)
    line(fig, (6, 81), (159, 81), color=LINE, lw=.7)
    label(ax, 6, 74.5, '生成可行批次', 12, BLUE, 'bold')
    label(ax, 89, 74.5, '候选箱组可以重叠', 12, TEAL, 'bold')
    checks = [('质量', '≤ 安全载荷'), ('体积', '≤ 货舱容量'), ('往返能量', '≤ 电量预算')]
    for y, (main, detail) in zip([63, 53, 43], checks):
        ax.add_patch(Circle((10, y), 2.1, facecolor=BLUE, edgecolor='none'))
        label(ax, 17, y, main, 9, INK, 'bold')
        label(ax, 39, y, detail, 9, GRAY)
    # Incidence matrix shows the overlap directly, without invented objective values.
    candidates = [(1, 2, 3), (1, 2), (3,), (4, 5), (4,), (5,)]
    for j in range(5):
        label(ax, 117+j*9, 65, f'$b_{j+1}$', 8, GRAY, ha='center')
    for i, group in enumerate(candidates):
        y = 60-i*4.5
        label(ax, 91, y, '{'+','.join(map(str, group))+'}', 8, GRAY)
        for j in range(1, 6):
            color = BLUE if j <= 3 else TEAL
            ax.add_patch(Rectangle((114+j*9-9, y-1.65), 6, 3.3,
                                   facecolor=color if j in group else '#F2F4F5',
                                   edgecolor='none'))
    line(fig, (6, 33.5), (159, 33.5), color=LINE, lw=.7)
    for y, title, groups in [(24.5, '方案 A · 2架次', [[1,2,3],[4,5]]),
                              (13, '方案 B · 3架次', [[1,2],[3],[4,5]])]:
        label(ax, 6, y, title, 9, INK, 'bold')
        x = 54
        for i, group in enumerate(groups):
            width = cargo(ax, x, y-3.5, group, BLUE if i == 0 else TEAL,
                          cell=10, gap=3, group=True)
            x += width+12
    label(ax, 6, 4, r'示意批次均假定可行；对完整方案累加 $(N,E,T)$，保留非支配结果。', 8, GRAY)
    finish(fig, 'q1_batch_selection',
           '可行候选可重叠，最终批次必须将全部箱子恰好覆盖一次。',
           'b1至b5及六个候选为概念示例；不对应实际80箱的指标，也不暗示A支配B。')


def q1_dp_reuse():
    h = 108
    fig = canvas(h)
    heading(fig, h, '相同剩余箱组，只需求解一次')
    ax = surface(fig, h)
    label(ax, 6, 87.5, '初始任务', 9, GRAY)
    cargo(ax, 52, 84, [1,2,3,4,5], cell=9, gap=4)
    for p, q in [((57, 81), (41, 73)), ((110, 81), (124, 73))]:
        arrow(ax, p, q, color=GRAY)
    label(ax, 39, 71, '前缀 A', 12, BLUE, 'bold', ha='center')
    label(ax, 126, 71, '前缀 B', 12, COPPER, 'bold', ha='center')
    label(ax, 39, 63, r'送走 $\{b_1,b_2,b_3\}$', 9, ha='center')
    label(ax, 126, 63, r'$\{b_1,b_2\}\ \rightarrow\ \{b_3\}$', 9, ha='center')
    label(ax, 39, 56.5, '已执行1架次', 8, GRAY, ha='center')
    label(ax, 126, 56.5, '已执行2架次', 8, GRAY, ha='center')
    arrow(ax, (41, 53), (57, 46), color=BLUE)
    arrow(ax, (124, 53), (108, 46), color=COPPER)
    rect(fig, 43, 31, 79, 16, PALE_TEAL)
    label(ax, 82.5, 41, r'共同剩余集合 $\{b_4,b_5\}$', 12, TEAL, 'bold', ha='center')
    label(ax, 82.5, 34.5, '缓存后续 Pareto 集合', 9, GRAY, ha='center')
    arrow(ax, (58, 30), (40, 23), color=TEAL)
    arrow(ax, (107, 30), (125, 23), color=TEAL)
    cargo(ax, 17, 14, [4,5], color=TEAL, cell=10, gap=3, group=True)
    label(ax, 47, 17.5, '合运 · 1架次', 9)
    cargo(ax, 102, 14, [4], color=TEAL, cell=9, group=True)
    cargo(ax, 119, 14, [5], color=TEAL, cell=9, group=True)
    label(ax, 133, 17.5, '分运\n2架次', 8, linespacing=1.5)
    label(ax, 82.5, 5, '后续标签可复用；两条前缀的累计代价仍须分别相加。', 8, GRAY, ha='center')
    finish(fig, 'q1_dp_reuse',
           '相同剩余集合拥有相同后续选择，Pareto后续标签可以缓存而前缀成本分别保留。',
           '示意批次假定可行；1或2架次仅是图中批次数，不是运行统计或最优性结论。')


def q2_resource_chain():
    h = 94
    fig = canvas(h)
    heading(fig, h, '机体返航即可接续，电池须等充满',
            '同一架次 p 有两种释放时刻；后继任务 r 与 s 可以不同')
    ax = surface(fig, h)
    x0, returned, charged, end = 37, 77, 120, 158
    label(ax, 6, 59.5, '机体', 12, BLUE, 'bold')
    label(ax, 6, 36.5, '电池', 12, PURPLE, 'bold')
    ax.add_patch(Rectangle((x0, 54), returned-x0, 11, facecolor=BLUE, edgecolor='none'))
    ax.add_patch(Rectangle((returned, 54), end-returned, 11, facecolor=PALE_BLUE,
                           edgecolor=BLUE, lw=.7))
    label(ax, 57, 59.5, '执行 p', 9, 'white', ha='center')
    label(ax, 118, 59.5, '换用满电电池 → 执行 r', 9, BLUE, ha='center')
    ax.add_patch(Rectangle((x0, 31), returned-x0, 11, facecolor=PURPLE, edgecolor='none'))
    ax.add_patch(Rectangle((returned, 31), charged-returned, 11,
                           facecolor=PALE_PURPLE, edgecolor=PURPLE, lw=.7, hatch='///'))
    ax.add_patch(Rectangle((charged, 31), end-charged, 11,
                           facecolor=PALE_PURPLE, edgecolor=PURPLE, lw=.7))
    label(ax, 57, 36.5, '执行 p', 9, 'white', ha='center')
    label(ax, 98.5, 36.5, r'充电 $q_p$', 9, PURPLE, ha='center',
          bbox={'facecolor':PALE_PURPLE, 'edgecolor':'none', 'pad':1.5})
    label(ax, 139, 36.5, '执行 s', 9, PURPLE, ha='center')
    ax.plot([returned, returned], [25, 69], ls=(0,(3,3)), color=GRAY, lw=.7)
    ax.plot([charged, charged], [25, 47], ls=(0,(3,3)), color=GRAY, lw=.7)
    label(ax, returned, 71, '返航', 9, BLUE, ha='center')
    label(ax, charged, 48, '充满', 9, PURPLE, ha='center')
    for x, text in [(x0, r'$a_p$'), (returned, r'$a_p+T_p$'),
                    (charged, r'$a_p+T_p+q_p$')]:
        label(ax, x, 20, text, 9, GRAY, ha='center')
    arrow(ax, (x0, 13), (end, 13), lw=.7)
    label(ax, 6, 5, '时间仅为示意；半开区间允许端点相接，机体与电池分别计数。', 8, GRAY)
    finish(fig, 'q2_resource_chain',
           '返航释放机体而原电池仍充电，换电使两种资源可以有不同后继任务。',
           '时间轴没有刻度，各矩形长度不表示实测任务时长；q_p表示充电时长。')


def q2_flow():
    h = 110
    fig = canvas(h)
    heading(fig, h, '路线、时限与资源在同一模型中决定')
    ax = surface(fig, h)
    label(ax, 6, 89, '01', 9, BLUE, 'bold')
    label(ax, 17, 89, '候选生成与筛选', 12, BLUE, 'bold')
    label(ax, 17, 81, r'逐段剩余载荷 → $(T_p,E_p,q_p,\delta_{pi})$', 9, GRAY)
    rect(fig, 110, 78, 49, 17, PALE_COPPER)
    label(ax, 134.5, 89, '质量 · 体积 · SOC', 9, COPPER, ha='center')
    label(ax, 134.5, 82.5, '物理可行才保留', 8, GRAY, ha='center')
    arrow(ax, (82.5, 77), (82.5, 72), color=BLUE)
    rect(fig, 6, 42, 153, 30, PALE_BLUE)
    label(ax, 10, 66, '02', 9, BLUE, 'bold')
    label(ax, 21, 66, '联合选择与排程', 12, BLUE, 'bold')
    modules = [(31, '货箱与时限', '精确覆盖 · 医疗 · 30类首批', BLUE),
               (84, '机体任务链', '返航后接续', TEAL),
               (136, '电池任务链', '充满后接续', PURPLE)]
    for x, title, detail, color in modules:
        label(ax, x, 55, title, 9, color, 'bold', ha='center')
        label(ax, x, 47, detail, 8, GRAY, ha='center')
    for x in [57, 109]:
        ax.plot([x, x], [46, 59], lw=.65, color=LINE)
    # The three coupled constraint families feed one optimization stage.
    arrow(ax, (52, 41), (52, 36), color=TEAL)
    rect(fig, 6, 13, 93, 23, PALE_TEAL)
    label(ax, 10, 30, '03', 9, TEAL, 'bold')
    label(ax, 21, 30, '分阶段优化', 12, TEAL, 'bold')
    label(ax, 10, 23, '保留前阶段水平 · 报告上下界', 8, GRAY)
    label(ax, 10, 16.5, '按各政策既定目标次序求解', 8, GRAY)
    arrow(ax, (100, 25), (108, 25), color=TEAL)
    label(ax, 113, 31, '04', 9, COPPER, 'bold')
    label(ax, 125, 31, '排程解码', 12, COPPER, 'bold')
    label(ax, 113, 23, '箱号 · 机号 · 电池号', 9, GRAY)
    label(ax, 113, 16.5, '逐箱时限与设备接续', 8, GRAY)
    label(ax, 6, 5, '最优性限于给定候选与阶段约束；限时可行解不等于全局最优。', 8, GRAY)
    finish(fig, 'q2_flow',
           '候选物理筛选、需求时限、机体电池接续在同一优化模型中联合决定排程。',
           '上下界仅适用于给定候选和阶段约束；限时可行解不构成全路线最优证明。')


def main():
    for fn in [arc_geometry, common_model_uses, q1_batch_selection,
               q1_dp_reuse, q2_resource_chain, q2_flow]:
        fn()
    (OUT/'concepts_independent_qa.json').write_text(
        json.dumps({'figures':QA, 'data_kind':'conceptual; no fabricated numerical observations'},
                   ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
