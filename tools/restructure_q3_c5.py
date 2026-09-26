from pathlib import Path
import re, json, hashlib, shutil
ROOT=Path(__file__).resolve().parents[2]
src=ROOT/'paper/src'
rev=ROOT/'paper/revisions/q3_structure_20260927'
rev.mkdir(exist_ok=True)
p=src/'section6.tex'
assert not (rev/'section6_before.tex').exists(), 'Already applied; edit the new source directly.'
shutil.copy2(p,rev/'section6_before.tex')
protected=[src/'section7.tex',*src.glob('tables/table_q4*.tex')]
(rev/'q4_hashes.json').write_text(json.dumps({str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected},indent=2),encoding='utf8')
s=p.read_text(encoding='utf8')
def between(a,b):return s[s.index(a):s.index(b)]
intro=between('\\clearpage','\\subsection{通信链路与接入判定规则}')
flow=re.search(r'\\begin\{figure\}.*?\\end\{figure\}',intro,re.S).group()
intro=intro.replace(flow,'')
start=intro.index('问题三以')
end=intro.index('灾害通信中的')
intro=intro[:start]+('问题三在问题二运输方案的基础上加入全过程通信约束。本文先给出两种方法共用的链路判据、中继能量与资源规则、覆盖关系和连续区间认证，再分别建立原联合调度模型与先选中继位置后联合排程的两阶段方法。前者在运输邻域及离散站点关联内联合安排任务，后者先预选覆盖较广的主站点与补盲点，再协调两架中继与运输任务的时刻。最后统一比较五套已验证方案，并对时效更好的Q3-C5展开执行安排和连续通信验证。')+intro[end:]
intro=re.sub(r'由上述难点可知，.*?所求输出包括.*?共同完工时刻。','因此，空间上能够覆盖航迹的站点，还必须在时间上形成可执行的服务窗口。两种方法均输出中继位置、运输与中继联合时刻表、资源编号和连续通信证书，并按同一口径比较交付时效、联合完工及能耗。',intro,flags=re.S)
links=between('\\subsection{通信链路与接入判定规则}','\\subsection{中继站点与覆盖关系的数学模型}')
physical=between('位置与高度确定后，','\\begin{table}[H]\\centering\\small\\caption{候选站点生成')
cover=between('\\subsubsection{中继覆盖关系}','\\subsubsection{联合调度模型}')
cover=cover.replace('具体流程见第7.4节','具体流程见第\\ref{sec:q3-cert-common}节')
cover=cover.replace('\\subsubsection{区间认证}','\\subsubsection{连续区间认证}\\label{sec:q3-cert-common}')
algo2_start=s.index('\\begin{center}',s.index('原始136个节点/中点'))
algo2_end=s.index('\\begin{center}',s.index('\\label{fig:q3-cert}'))
algo2=s[algo2_start:algo2_end].replace('算法2','算法1')
common=r'''\subsection{中继可行性、覆盖关系与连续认证}
两种求解方法共用本节的物理约束与连续通信判据。站点生成和时序优化可以采用不同策略，但每个导出方案均须在相同的能量、资源、时限与通信条件下复核。

\subsubsection{合法站点与中继续航}
站点$s$的水平位置须落在DEM有效范围内，悬停海拔$z_s$与当地地面高程$z_s^{\rm dem}$满足$0\le z_s-z_s^{\rm dem}\le300$ m。去返程巡航海拔另按航段地形净空及两端高度计算，不与悬停离地高度混同。位置与高度的具体生成方式在两种算法中分别说明。

'''+physical+cover+algo2
candidate=between('\\subsubsection{候选悬停站点}','位置与高度确定后，')
candidate=candidate.replace('\\subsubsection{候选悬停站点}','\\subsubsection{运输邻域与候选站点}')
candidate=candidate.replace('中继须悬停在DEM覆盖范围内，且离地高度不超过300 m。','从Q2-C1生成货箱组批、机型与访问顺序的运输邻域候选，对每个候选固定路线后构建有限站点关联。')
site_table=between('\\begin{table}[H]\\centering\\small\\caption{候选站点生成','\\subsubsection{中继覆盖关系}')
joint=between('\\subsubsection{联合调度模型}','\\subsection{连续区间认证与联合调度算法}')
algorithms=between('\\subsection{连续区间认证与联合调度算法}','\\subsection{联合方案结果与验证}')
algorithms=algorithms.replace(s[algo2_start:algo2_end],'')
algorithms=algorithms.replace('\\subsection{连续区间认证与联合调度算法}','\\subsubsection{联合调度求解流程}')
algorithms=algorithms.replace('上述模型通过候选生成、区间认证和有限任务排程实现。三段伪代码分别说明空间筛选、连续判据及可选的目标细化过程。','算法2给出原方法的候选生成；覆盖认证统一调用算法1，算法3再完成有限任务排程及可选目标细化。图\\ref{fig:q3-flow}概括原方法流程。')
algorithms=algorithms.replace('算法1\\ \\ 候选站点生成','算法2\\ \\ 候选站点生成')
method1='\\subsection{方法一：运输与中继联合调度模型}\\label{sec:q3-method1}\n'+candidate+site_table+joint+algorithms+flow+'\n\n'
method2=between('\\subsection{改进方法：预选中继位置后联合排程}','\\subsubsection{Q3-C5的执行安排、收益与边界}')
method2=method2.replace('\\subsection{改进方法：预选中继位置后联合排程}','\\subsection{方法二：预选中继位置后联合排程}')
method2+=r'''
\begin{center}
\begin{minipage}{.945\textwidth}\small\rmfamily
\noindent 算法4\ \ 预选站点与两机联合排程\\[1pt]
输入：固定运输路线、加密站点池、两架中继与6套能源组件\\
输出：预选站点、联合排程及连续通信证书\\
1\ \ 在合法站点中选取覆盖较广的两处主点，定位未覆盖服务区\\
2\ \ 增加补盲点，先以航迹抽样筛选，再调用算法1认证完整路线\\
3\ \ 合并中继依赖窗口，并对每个窗口重新认证各可用站点\\
4\ \ 为各站点设置最多三个任务副本，建立覆盖指派与累计资源约束\\
5\ \ 在0.1 s保守时间网格上最小化联合完工时刻\\
6\ \ 解码实际物理时刻，分配两架中继和组件编号\\
7\ \ 独立核验货箱、时限、能量、资源排他及连续通信，仅导出通过方案
\end{minipage}
\end{center}

'''
results=(ROOT/'paper/tools/q3_c5_results.tex').read_text(encoding='utf8')
header='% 问题三：公共通信与中继约束、两种求解方法、五方案比较及Q3-C5验证。\n'
p.write_text(header+intro+links+common+method1+method2+results,encoding='utf8')
