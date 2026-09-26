from pathlib import Path
import json,csv,hashlib,shutil
from collections import Counter
ROOT=Path(__file__).resolve().parents[2]
src=ROOT/'paper/src'; rev=ROOT/'paper/revisions/q3_intuition_20260927'
rev.mkdir(exist_ok=True)
for name in ['abstract.tex','section6.tex']:
    assert not (rev/name).exists(),'Already applied'
    shutil.copy2(src/name,rev/name)
protected=[src/'section7.tex',src/'section9.tex',*src.glob('tables/table_q4*.tex')]
(rev/'protected_hashes.json').write_text(json.dumps({str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected},indent=2),encoding='utf8')
rows=list(csv.DictReader((ROOT/'outputs/q3_97_search/two_fixed_sites/site_scores.csv').open(encoding='utf-8-sig')))
targets=json.loads((ROOT/'outputs/q3_97_search/two_fixed_sites/site_cover.json').read_text(encoding='utf8'))['targets']
patterns=Counter(r['covered_service_ids'] for r in rows)
assert len(rows)==336 and len(patterns)==66
with (rev/'coverage_matrix_336.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['site_id',*targets])
    for r in rows:w.writerow([r['site_id'],*[int(t in r['covered_service_ids'].split(',')) for t in targets]])
(rev/'coverage_redundancy.json').write_text(json.dumps(dict(sites=336,targets=targets,unique_patterns=len(patterns),top_two=rows[:2],top_two_union=7),ensure_ascii=False,indent=2),encoding='utf8')
p=src/'abstract.tex';s=p.read_text(encoding='utf8')
a=r'''针对问题三，山区地形遮挡使运输机直连网关出现通信盲段，中继部署与服务时刻又与运输排程相互制约。方法一建立\textbf{运输—中继联合调度模型}，在运输邻域与离散站点关联中联合决定任务时刻和服务窗口，以连续区间认证保障全程通信，得到联合完工103.1839 min的Q3-C4方案。方法二利用候选站点的\textbf{覆盖冗余与空间互补性}：先按联合覆盖预选少量核心点位，将通信保障近似作为固定基础设施，再围绕问题二的运输资源调度协调中继服务，压缩反复选点与时序耦合。最终由两架中继轮换服务两处主点和一处补盲点，Q3-C5以22个运输架次和3个中继架次完成80箱按期配送，\textbf{联合完工97.3183 min}，比方法一提前约6 min（5.68\%）；总能耗69.3523 kWh，增加0.41\%。1259个连续区间全部通过认证。该结果为已验证可行解，尚未证明全局最优。'''
s=s[:s.index('针对问题三，')]+a+'\n\n'+s[s.index('针对问题四，'):]
p.write_text(s,encoding='utf8')
p=src/'section6.tex';s=p.read_text(encoding='utf8')
start=s.index('\\subsubsection{空间覆盖预选与连续通信认证}')
end=s.index('\\subsubsection{固定站点下的联合时间模型}',start)
addition=r'''\subsubsection{核心直觉：将覆盖冗余转化为固定通信保障}
方法一将中继位置、覆盖指派与服务时段放在联合排程中考虑，需要反复决定每个运输架次由哪个站点、何时提供通信。其候选点虽多，覆盖能力却不等同于同样多种有效选择：邻近站点常覆盖相似的服务区与航迹，一些覆盖较广的关键点位可以同时保障多条运输路线。方法二据此先从空间层面寻找少量互补的核心点位，使联合覆盖尽可能囊括15个服务区任务中需要中继的通信缺口，再协调这些固定位置上的服务时段。

这一判断具有可核验的空间证据。将原336个合法站点对12个直连失效交接点的覆盖集合去重，只得到66种覆盖模式，表明不同位置存在明显覆盖冗余。按单点覆盖数排序，前两位GRID-175与GRID-164均能覆盖7个交接点，但两者覆盖集合完全相同，联合覆盖仍只有7个。因此，单纯取单点覆盖率最高的两个点会重复保障相同区域，必须比较点位组合的覆盖并集及其互补性。交接点上的冗余用于空间初筛，不能直接视作整条航迹的覆盖等价。

当少数核心点能在所需时段持续覆盖通信薄弱航段时，运输机面对的通信条件便接近预先部署的基础设施，中继层无须在众多空间点位间反复选择。原本高度耦合的运输—中继联合调度可近似分解为“固定通信保障+问题二运输调度”：先固定空间保障结构，再集中优化运输开始时刻与机体、电池接续。其本质是利用覆盖冗余压缩位置与覆盖指派的选择范围，减少中继部署对运输时序的牵制，从而扩大运输任务可灵活安排的空间，而不是简单删除候选点。

这里的分解是空间决策与时间决策的分层处理，并非取消中继约束。实际仅有两架中继机，仍需满足到位建链、续航、返航与周转要求；当主点不能独立覆盖全部缺口时，还须补盲和轮换。因此下文保留少量服务窗口与运输时刻的联合协调，不直接把三处预选站点当作始终在线的固定基站。

\subsubsection{覆盖矩阵、联合选点与航迹认证}
首先构建“候选中继点—服务区通信缺口”覆盖矩阵。令$\mathcal D$为15个服务区中12个无法直连G01的交接点集合，以这些代表性缺口作初筛；对合法候选站点$s$与缺口$j$定义
\begin{equation}\label{eq:q3-spatial-matrix}
B_{sj}=\mathbf 1\{\text{站点$s$至缺口$j$的双向接入及至G01的双向回传均合格}\}.
\end{equation}
矩阵按实际DEM遮挡与双向链路预算计算，行对应候选站点、列对应通信缺口。原始矩阵有336行、12列。若$\xi_s$表示是否选取站点，$z_j$表示缺口是否纳入联合覆盖，则两主点初筛可写为最大覆盖准则
\begin{equation}\label{eq:q3-maxcover}
\max\sum_{j\in\mathcal D}z_j,\qquad
z_j\le\sum_{s\in\mathcal S}B_{sj}\xi_s,\quad
\sum_{s\in\mathcal S}\xi_s=2,\quad \xi_s,z_j\in\{0,1\}.
\end{equation}
同一缺口无论被两个点同时覆盖还是只被一个点覆盖，都只贡献一次，因此该准则评价覆盖并集而非单点覆盖数之和。实现中用位掩码记录矩阵每一行，将相同覆盖模式分组，再比较模式对的并集；同一模式仍保留若干部署较快的实际位置，按建链到位与往返代价筛选点位组合，避免把交接点覆盖相同误认为航迹覆盖或飞行代价完全相同。

先在原336个合法候选中搜索，两个点最多覆盖11个直连失效交接点；为避免稀疏选点限制，再将位置与高度候选加密到10517个，最好两点组合仍覆盖11个，所选主点未覆盖S004，故加入第三处补盲点。这一过程不同于从336个点中直接选出两个能够完成全任务的“最优点”；C5的最终三处位置来自加密候选，有限候选下的结果也不能证明连续空间中不存在两点全覆盖方案。

交接点矩阵用于发现高价值组合，真正的保障对象仍是运输全过程中的通信缺口。进一步在当前运输航迹上筛选，两个主点覆盖133个抽样失联位置中的130个，加入补盲点后覆盖全部133个。随后对22条完整路线执行连续区间认证，将同一阶段内连续的中继依赖区间合并，再分别对三处站点重新认证，得到116个需求窗口。由此形成“预选站点—航迹通信窗口”的认证覆盖关系，供下一节进行时序指派；抽样覆盖不能替代这一连续性验证。

Q3-C5沿用Q3-C4的22条运输路线、箱组和机型，运输能耗仍为66.156391 kWh，重新安排运输时刻及中继服务。第二阶段只在三处固定位置上设置任务副本并选择窗口提供者，从结构上压缩了中继位置与覆盖关联的决策范围；仍须进行两机轮换和资源核验。最终联合完工由103.183945 min降至97.318336 min，提前5.865609 min，约为6 min，说明固定核心点位的分层求解在本算例中取得了更好的调度结果。该收益来自选址与排程的共同变化，不能解释为放松物理约束，也不据此声称已测得求解耗时或总变量数按某一比例下降。

'''
s=s[:start]+addition+s[end:]
s=s.replace('1\\ \\ 在合法站点中选取覆盖较广的两处主点，定位未覆盖服务区','1\\ \\ 构建覆盖矩阵，按模式对的覆盖并集选取两处互补主点')
s=s.replace('输入：固定运输路线、加密站点池、两架中继与6套能源组件','输入：固定运输路线、原始及加密站点池、两架中继与6套能源组件')
p.write_text(s,encoding='utf8')
