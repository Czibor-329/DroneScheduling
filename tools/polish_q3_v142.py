from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
p=ROOT/'paper/src/section6.tex';s=p.read_text(encoding='utf-8')
old=r'中心经纬度依次为$(109.21155556^{\circ},23.02605556^{\circ})$、$(109.24342610^{\circ},23.06323045^{\circ})$和$(109.20055556^{\circ},23.01611111^{\circ})$。'
new=r'''三处中心分别为东经109.21155556度、北纬23.02605556度，东经109.24342610度、北纬23.06323045度，以及东经109.20055556度、北纬23.01611111度。'''
assert old in s;s=s.replace(old,new).replace('关键程序见附录\\ref{app:q3-code}','关键程序见\\ref{app:q3-code}')
p.write_text(s,encoding='utf-8')
p=ROOT/'paper/src/appendix.tex';s=p.read_text(encoding='utf-8')
a=s.index('\\clearpage\n\\subsection{两阶段方法的候选生成与选点程序}')
b=s.index('\\clearpage\n\\section{问题四固定任务分区关键程序}',a)
def listing(title,label,code):
    return '\\begin{lstlisting}[basicstyle=\\footnotesize\\ttfamily,caption={'+title+'},label={'+label+'}]\n'+code.strip()+'\n\\end{lstlisting}\n'
out=r'''\clearpage
\subsection{两阶段方法的候选生成与计数核查}
以下代码依据归档程序节选并整理换行、局部变量及缩进，省略文件读写；运行依赖原项目的地形、通信与能耗函数。第一层扩展入口为\path{scripts/search_q3_sites.py}，下列局部加密对应\path{scripts/refine_q3_window_sites.py}。其中\texttt{sites}载入第一层2088条记录，\texttt{q}为\path{outputs/q3_97_search/refined_window2/best.json}中的已有方案。追加时未作跨层去重，计数核查不修改历史候选。
'''
out+=listing('局部空间与高度加密（关键逻辑）','lst:q3-local',r'''
gateway = gateway_endpoint(scenario.dispatch_center, params)
coords = set()
selected_ids = ('JF-R002', 'JF-R003', 'JF-R005')
for r in q.relay_sorties:
    if r.sortie_id not in selected_ids:
        continue
    for dx in range(-16, 17):
        for dy in range(-16, 17):
            lon = r.site.lon + dx * .0005
            lat = r.site.lat + dy * .0005
            row, col = net.dem._row_col(lon, lat)
            lon = net.dem.tie_lon + col * net.dem.pixel_width_deg
            lat = net.dem.tie_lat - row * net.dem.pixel_height_deg
            coords.add((lon, lat))

for lon, lat in sorted(coords):
    ground = net.dem.elevation_at(lon, lat)
    for agl in (100, 200, 300):
        ep = SpatialEndpoint(
            'local', lon, lat, ground + agl,
            params.radios['中继回传端'])
        link = evaluate_bidirectional_link(
            ep, gateway, params, net.dem, net.projector)
        if link.available:
            sites.append(HoverSite(
                f'LOCAL-{len(sites)}', lon, lat, ground + agl,
                link.allowed_loss_db - link.path_loss_db))
''')
out+=listing('归档候选的数量口径核查','lst:q3-count',r'''
from collections import Counter
keys = Counter((round(s.lon, 10), round(s.lat, 10),
                round(s.altitude_m, 5)) for s in sites)
assert len(sites) == 10517
assert len(keys) == 10488
assert sum(n - 1 for n in keys.values()) == 29
''')
out+=r'''\noindent 上述8429条局部新增记录本层互不重复，但与第一层重合29条。回传筛选后，再以零服务时长调用\texttt{relay\_mission\_metric}检查往返飞行、建链与返航余量；归档10517条记录均通过该能源初筛，实际可服务时长仍由排程限制。

\clearpage
\subsection{互补选点与固定站点的联合排程}
选点入口为\path{scripts/search_q3_two_fixed_sites.py}，位掩码的按位或表示覆盖并集；\texttt{group\_pairs}已记录模式对及覆盖数。每种模式保留前5处位置，再按覆盖数、较晚到位时刻与往返总代价排序。前100组点对经航迹抽样筛选，补盲组合再由\path{scripts/certify_q3_preselected_sites.py}认证完整路线。
'''
out+=listing('覆盖模式保留与点对排序（关键逻辑）','lst:q3-pair',r'''
shortlist = {}
for mask, indices in groups.items():
    shortlist[mask] = sorted(indices, key=lambda j: (
        rows[j]['ready_s'], rows[j]['roundtrip_flight_s']))[:5]
candidates = []
for covered, ma, mb in group_pairs:
    if covered < max_cover:
        continue
    for a in shortlist[ma]:
        for b in shortlist[mb]:
            if ma == mb and a >= b:
                continue
            candidates.append((covered, a, b, ma | mb))
candidates.sort(key=lambda p: (
    -p[0], max(rows[p[1]]['ready_s'], rows[p[2]]['ready_s']),
    rows[p[1]]['roundtrip_flight_s']
    + rows[p[2]]['roundtrip_flight_s']))
''')
out+=r'''\noindent \path{scripts/schedule_q3_preselected_sites.py}将合并后116个窗口分别对三处站点重新认证，以下\texttt{edges[j]}给出站点$j$的认证相对边界。每站最多3个任务副本；\texttt{air}与\texttt{components}为含返航周转、充电占用的可选区间，运输约束由\texttt{TransportScheduleModel}建立。此处节选窗口指派与共同目标，解码后仍独立核验。
'''
out+=listing('窗口覆盖指派与联合完工目标（关键逻辑）','lst:q3-window',r'''
# Inside each optional mission at site j:
flags = []
for d in related:
    i, edges = demands[d]
    begin, last = edges[j]
    flag = m.new_bool_var(f'assign_{d}_{ident}')
    m.add(flag <= present)
    m.add(ready <= model.starts[i] + model.down(begin)
          ).only_enforce_if(flag)
    m.add(fin >= model.starts[i] + model.up(last)
          ).only_enforce_if(flag)
    flags.append(flag)
    assignments[d].append(flag)
m.add(sum(flags) >= present)

# After all optional mission intervals have been constructed:
for flags in assignments:
    m.add(sum(flags) == 1)
m.add_cumulative(air, [1] * len(air), 2)
m.add_cumulative(components, [1] * len(components), 6)
span = m.new_int_var(0, model.horizon, 'joint_span')
m.add_max_equality(span, model.ends + ends)
m.minimize(span)
''')
s=s[:a]+out+'\n'+s[b:];p.write_text(s,encoding='utf-8')
