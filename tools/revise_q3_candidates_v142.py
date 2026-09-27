"""Document the archived candidate pool; add explanatory figure and code excerpts."""
from pathlib import Path
import shutil, json, hashlib
ROOT=Path(__file__).resolve().parents[2]
backup=ROOT/'paper/revisions/v1.42_sources'
backup.mkdir(exist_ok=True)
for rel in ['paper/src/section6.tex','paper/src/section1.tex','paper/src/appendix.tex',
            'paper/tools/figures_v123/roadmap_detailed.py']:
    target=backup/Path(rel).name
    if not target.exists(): shutil.copy2(ROOT/rel,target)

p=ROOT/'paper/src/section6.tex'
s=p.read_text(encoding='utf-8')
old='先在原336个合法候选中搜索，两个点最多覆盖11个直连失效交接点；为避免稀疏选点限制，再将位置与高度候选加密到10517个，最好两点组合仍覆盖11个，所选主点未覆盖S004，故加入第三处补盲点。'
new=r'''先在原336个合法候选中搜索，两个点最多覆盖11个直连失效交接点。为减轻稀疏选点的限制，候选扩展分为两层。第一层保留原336个站点，并在原站点的水平位置及C4五处中继位置周边生成高度候选；后者的经、纬度偏移分别取$\{-0.004,-0.002,0,0.002,0.004\}^{\circ}$。各水平位置叠加离地100、150、200、250、300 m五层高度，按DEM取得地面海拔，剔除重复位置--高度记录和双向回传不合格者，得到2088条候选。这里的步长为经纬度角度，不能视作两个方向相同的米制间隔。

第二层围绕已有可行方案中的三处中继位置局部加密，中心经纬度依次为$(109.21155556^{\circ},23.02605556^{\circ})$、$(109.24342610^{\circ},23.06323045^{\circ})$和$(109.20055556^{\circ},23.01611111^{\circ})$。各中心的经、纬度偏移均取$0.0005^{\circ}\times\{-16,\ldots,16\}$，即各向覆盖$\pm0.008^{\circ}$；按DEM像元索引吸附至栅格坐标后，对本层水平坐标去重，得到3146处位置。每处叠加离地100、200、300 m三层，共9438条待筛记录，双向回传筛除1009条，保留8429条并追加到第一层。故该候选池依赖已有方案的位置邻域，并非对整个DEM作等间隔穷举。

表\ref{tab:q3-c5-candidates}给出数量口径。历史程序追加第二层时未与第一层统一去重，因此10517是归档记录数；以经纬度保留10位小数、悬停海拔保留5位小数为键复核，有29条跨层重复记录，对应10488个不同位置--高度组合。全部10517条记录均通过零服务时长的往返飞行与建链能源检查；实际服务时长仍由后续排程约束。本节沿用历史候选及求解结果，仅澄清计数，不将其改称为10488个候选重新求解的实验。

\begin{table}[htbp]\centering\small
\caption{C5候选扩展与筛选数量；记录数与不同位置--高度组合数分列说明}\label{tab:q3-c5-candidates}
\begin{tabular}{@{}lrl@{}}\toprule
阶段 & 数量 & 口径\\\midrule
第一层扩展后 & 2088 & 层内去重且回传合格\\
局部加密水平位置 & 3146 & DEM吸附后，本层坐标去重\\
局部高度组合 & 9438 & 每处100、200、300 m三层\\
局部回传合格 & 8429 & 筛除1009条\\
合并归档与能源初筛 & 10517 & $2088+8429$，能源筛除0条\\
不同位置--高度组合 & 10488 & 归档含29条跨层重复记录\\\bottomrule
\end{tabular}
\end{table}

在该加密候选池中，最好两点组合仍覆盖11个直连失效交接点，所选主点未覆盖S004，故加入第三处补盲点。'''
assert old in s
s=s.replace(old,new)
marker='交接点矩阵用于发现高价值组合，真正的保障对象仍是运输全过程中的通信缺口。'
s=s.replace(marker,'每种交接点覆盖模式保留按建链到位时间、往返飞行时间排序的前5处位置；模式对先按覆盖并集大小排序，再比较较晚建链时刻和往返总代价。对前100组点对按60 s步长作航迹抽样筛选，再按剩余缺口覆盖数及到位时间选取补盲候选，依次连续认证，保留首个全部路线通过的三点组合。候选生成、覆盖选点与窗口排程的关键程序见附录\\ref{app:q3-code}。\n\n'+marker)
marker='\\subsubsection{固定站点下的联合时间模型}'
figure=r'''图\ref{fig:q3-two-stage}将两阶段方法分为位置选择与时间协调：先用覆盖并集避免重复保障，再将连续认证得到的窗口交给联合排程。三处位置由两架中继先后服务，空间选点本身不等于已经获得可执行的通信保障。
\begin{figure}[htbp]\centering
\includegraphics[width=\linewidth]{revisionC/q3_two_stage_explained.pdf}
\caption{两阶段方法的空间筛选与时间协调；轮换关系为结构示意，时间不按比例，抽样覆盖须经连续认证后才能进入排程}\label{fig:q3-two-stage}
\end{figure}

'''
s=s.replace(marker,figure+marker)
s=s.replace('Q3-C5从10517个位置与高度组合中预选三处站点','Q3-C5从10517条候选记录（10488个不同位置与高度组合）中预选三处站点')
p.write_text(s,encoding='utf-8')

# Excerpts retain executable expressions from the actual experiment drivers.
def excerpt(path,start,end):
    rows=(ROOT/path).read_text(encoding='utf-8').splitlines()
    return '\n'.join(rows[start-1:end])
def listing(caption,label,code):
    return '\\begin{lstlisting}[basicstyle=\\footnotesize\\ttfamily,caption={'+caption+'},label={'+label+'}]\n'+code+'\n\\end{lstlisting}\n'
addition=r'''
\clearpage
\subsection{两阶段方法的候选生成与选点程序}
以下为本轮归档所用Python程序的关键节选，省略文件读写与报告导出，变量和依赖沿用原程序，并非独立脚本。空间扩展、局部加密、覆盖选点、完整航迹认证与联合排程的完整入口依次为
\path{scripts/search_q3_sites.py}、\path{scripts/refine_q3_window_sites.py}、\path{scripts/search_q3_two_fixed_sites.py}、\path{scripts/certify_q3_preselected_sites.py}和\path{scripts/schedule_q3_preselected_sites.py}。

局部加密的\texttt{q}为已有可行方案，三处中心对应其指定任务；\texttt{sites}载入第一层2088条记录。程序先对本层水平坐标去重，再追加回传合格高度组合，未作跨层统一去重。下列计数核查仅解释归档，不修改候选或重新求解。
'''
addition+=listing('局部空间与高度加密（原程序节选）','lst:q3-local',excerpt('scripts/refine_q3_window_sites.py',25,42))
addition+=listing('候选记录与不同位置--高度组合的计数核查','lst:q3-count',
'''from collections import Counter
keys = Counter((round(s.lon, 10), round(s.lat, 10),
                round(s.altitude_m, 5)) for s in sites)
assert len(sites) == 10517
assert len(keys) == 10488
assert sum(n - 1 for n in keys.values()) == 29''')
addition+=r'''\noindent 覆盖矩阵每行以位掩码表示，\texttt{rows}保存通过能源初筛的候选及其到位、往返代价。相同模式仅保留前5处实际位置，但航迹认证仍分别进行。
'''
src=(ROOT/'scripts/search_q3_two_fixed_sites.py').read_text(encoding='utf-8')
code=src[src.index('    shortlist='):src.index('    best_pair=')]
addition+=listing('互补覆盖点对与部署代价排序（原程序节选）','lst:q3-pair',code.rstrip())
addition+=r'''
\clearpage
\subsection{固定站点的窗口指派与联合排程程序}
三处站点首先通过完整航迹认证，再合并同阶段中继依赖区间，对各窗口重新认证可用站点。以下\texttt{demands}为116个认证窗口，\texttt{edges}给出各站点对应的相对时间边界；每站最多3个任务副本。运输资源约束由\texttt{TransportScheduleModel}建立，中继机体和组件分别累计占用，解码后仍以实际物理时刻复核。
'''
addition+=listing('窗口服务、两机与组件占用约束（原程序节选）','lst:q3-window',excerpt('scripts/schedule_q3_preselected_sites.py',90,115))
p=ROOT/'paper/src/appendix.tex';s=p.read_text(encoding='utf-8')
marker='\\clearpage\n\\section{问题四固定任务分区关键程序}'
assert marker in s;s=s.replace(marker,addition+'\n'+marker);p.write_text(s,encoding='utf-8')

p=ROOT/'paper/src/section1.tex';s=p.read_text(encoding='utf-8')
s=s.replace('分别标明各阶段的约束、算法和核验输出。','分别标明各阶段的约束、算法和核验输出。第三问包含原联合调度与预选站点后联合排程两条路径，第四问分别冻结C4与C5方案开展分组比较。')
p.write_text(s,encoding='utf-8')
print('Manuscript edits saved; historical experiment outputs unchanged.')
