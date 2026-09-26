from pathlib import Path
import json, csv, hashlib, shutil

root = Path(__file__).resolve().parents[2]
src = root / 'paper/src'
revision = root / 'paper/revisions/q3_c5_20260927'
revision.mkdir(exist_ok=True)
files = ['abstract.tex', 'section6.tex', 'section9.tex', 'tables/table_q3_compare.tex']
for name in files:
    dest = revision / name
    dest.parent.mkdir(exist_ok=True, parents=True)
    if not dest.exists():
        shutil.copy2(src / name, dest)
protected = [src / 'section7.tex', *src.glob('tables/table_q4*.tex')]
(revision / 'q4_hashes.json').write_text(json.dumps({str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}, indent=2), encoding='utf8')

def edit(name, fn):
    p = src / name
    p.write_text(fn(p.read_text(encoding='utf8')), encoding='utf8')

abstract = r'''针对问题三，保留路线邻域与中继联合调度的Q3-C4方案，并提出\textbf{先选中继位置、再联合排程}的Q3-C5方案。先从加密位置与高度候选中选取两处主站点及一处补盲点，经连续区间认证后联合安排运输时刻与中继服务。Q3-C5以22个运输架次和3个中继架次完成80箱按期配送，加权平均交付45.2162 min、最后交付86.2222 min、\textbf{联合完工97.3183 min}、总能耗69.3523 kWh。相较Q3-C4的103.1839 min，完工时间缩短5.68\%，能耗增加0.41\%；1259个连续区间全部通过认证，最小裕量0.003096 dB。该结果为已验证可行解，尚未证明全局最优。'''
edit('abstract.tex', lambda s: s[:s.index('针对问题三，')] + abstract + '\n\n' + s[s.index('针对问题四，'):])

conclusion = r'''通信协同方面，先选中继位置、再联合排程的Q3-C5以两架中继机轮换服务三处站点，配合22个运输架次完成80箱按期配送。其加权平均交付45.216232 min、最后交付86.222171 min、联合完工97.318336 min，总能耗69.352309 kWh。相较保留的Q3-C4方案，完工提前5.865609 min（5.68\%），中继架次由5次减为3次，但长时悬停使总能耗增加0.284362 kWh（0.41\%）；两者分别提供时效与能源代价不同的选择。新方案的1259个连续区间全部通过认证，运输与中继资源均在库存内且无占用冲突，但最小裕量仅0.003096 dB，仍须在现场参数变化后重新认证。97.318336 min为已验证可行结果，不等于严格不超过97 min，也未证明原问题全局最优。'''
edit('section9.tex', lambda s: s[:s.index('通信协同方面，')] + conclusion + '\n\n' + s[s.index('独立分组方面，'):])

def section(s):
    s = s.replace('%  本次修订不替换Q3-C4及第四问固定输入。', '%  新增Q3-C5预选站点方案；保留Q3-C4及第四问固定输入。')
    s = s.replace('本文先比较不同候选方案的联合完工时间', '本文保留上述路线邻域方法，并进一步研究先选中继位置、再联合安排运输与中继时刻的两阶段方法。先比较不同候选方案的联合完工时间', 1)
    s = s.replace('图\\ref{fig:q3-flow}展示从路线邻域生成', '图\\ref{fig:q3-flow}展示原方法从路线邻域生成', 1)
    s = s.replace('本文采用最大允许高度启发式', '原方法采用最大允许高度启发式', 1)
    s = s.replace('故本问给出的是固定高度启发式下的站点与排程方案', '故原方法给出的是固定高度启发式下的站点与排程方案', 1)
    s = s.replace('站点搜索限于上述水平位置和离地300 m高度', 'Q3-C1至C4的站点搜索限于上述水平位置和离地300 m高度', 1)
    s = s.replace('本文保留四套均通过', '本文保留原方法的四套均通过', 1)
    s = s.replace('四套均完成80箱按期配送。', '四套均完成80箱按期配送。在此基础上，新增先选三处站点、再联合排程的Q3-C5，沿用C4的22条运输路线，并重新选择中继位置与安排全部时刻；C5同样完成80箱按期配送。', 1)
    s = s.replace('物理站点池均为336个', '原四套方案的物理站点池均为336个', 1)
    s = s.replace('故选作代表方案。', '故保留为原方法的代表方案；新增C5的时效更好而能耗略高，具体方法与执行安排见第\\ref{sec:q3-c5}节。', 1)
    s = s.replace('是该候选集合中已找到的可行结果', '是原四套候选中已找到的可行结果', 1)
    s = s.replace('\\caption{第三问已验证候选方案的联合完工时刻与总能耗}', '\\caption{原方法Q3-C1至C4的联合完工时刻与总能耗；新增C5见表\\ref{tab:q3-compare}}')
    s = s.replace('本文选取Q3-C4作为问题三的代表性方案', '本文保留Q3-C4作为原方法的代表性方案', 1)
    return s + '\n' + (root / 'paper/tools/q3_c5_addition.tex').read_text(encoding='utf8')

edit('section6.tex', section)
edit('tables/table_q3_compare.tex', lambda s: s.replace('\\bottomrule', r'Q3-C5 & 45.216232 & 86.222171 & 97.318336 & 69.352309 & 22/3 & 0 & 可行 \\' + '\n\\bottomrule'))
