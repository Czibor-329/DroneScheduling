from pathlib import Path
import shutil, re
ROOT=Path(__file__).resolve().parents[2]
backup=ROOT/'paper/revisions/v1.43_sources'
backup.mkdir(exist_ok=True)
for name in ('appendix.tex','ai_use.tex'):
    shutil.copy2(ROOT/'paper/src'/name,backup/name)
p=ROOT/'paper/src/appendix.tex';s=p.read_text(encoding='utf-8')
s=re.sub(r'\\subsection\{[^\n]+\}\n','',s)
a=s.index('以下代码依据归档程序节选')
b=s.index('\\begin{lstlisting}',a)
s=s[:a]+s[b:]
a=s.index('选点入口为')
b=s.index('\\begin{lstlisting}',a)
s=s[:a]+s[b:]
s=s.replace(r'\noindent \path{scripts/schedule_q3_preselected_sites.py}将合并后116个窗口分别对三处站点重新认证，',r'\noindent 将合并后116个窗口分别对三处站点重新认证，')
p.write_text(s,encoding='utf-8')
p=ROOT/'paper/src/ai_use.tex'
p.write_text(r'''\section*{人工智能工具使用说明}
\addcontentsline{toc}{section}{人工智能工具使用说明}
本文使用ChatGPT和DeepSeek辅助完成部分程序实现、图片生成、数据处理与论文审查工作，具体作用如下。
\begin{enumerate}
\item \textbf{ChatGPT：程序实现与图片生成。}辅助编写和调试模型求解及结果可视化代码，生成算法流程图、原理示意图、地图、甘特图及计算结果图，并调整图中标注与版式。图片生成与制作范围包括总体技术路线图（图\ref{fig:roadmap}）、公共计算示意图（图\ref{fig:arc-geometry}、\ref{fig:common-model-uses}），问题一的组批、动态规划与结果图（图\ref{fig:q1-batch-selection}、\ref{fig:q1-dp-reuse}、\ref{fig:q1-components}、\ref{fig:q1-reserve}），问题二的资源接续、求解流程、路线及调度结果图（图\ref{fig:q2-resource-chain}、\ref{fig:q2-flow}、\ref{fig:q2-R1-routes}、\ref{fig:q2-R1-drone-gantt}、\ref{fig:q2-R1-battery-gantt}、\ref{fig:q2-robustness}），问题三的通信原理、求解方法与验证图（图\ref{fig:comm-links}、\ref{fig:comm-blind-map}、\ref{fig:q3-cert}、\ref{fig:q3-flow}、\ref{fig:q3-two-stage}、\ref{fig:q3-tradeoff}、\ref{fig:map}、\ref{fig:gantt}、\ref{fig:q3-switch}、\ref{fig:q3-margin}），以及问题四的分组机制与结果比较图（图\ref{fig:q4-flow}、\ref{fig:partition}）。
\item \textbf{DeepSeek：数据整理与论文审查。}辅助整理输入数据与计算结果，检查数据格式、单位和统计口径的一致性；审查模型表述、推导衔接、结果解释及前后内容的一致性，并提出修改建议。
\end{enumerate}
''',encoding='utf-8')
# Each figure environment contributes its first label; aliases are not extra figures.
labels=[]
for name in ('section1','section3','section4','section5','section6','section7'):
    t=(ROOT/f'paper/src/{name}.tex').read_text(encoding='utf-8')
    for block in re.findall(r'\\begin\{figure\}.*?\\end\{figure\}',t,re.S):
        labels.append(re.search(r'\\label\{([^}]+)\}',block).group(1))
ai=p.read_text(encoding='utf-8')
assert all('\\ref{'+label+'}' in ai for label in labels)
assert '\\subsection{' not in s and '\\path{' not in s
print(f'All {len(labels)} figures explicitly cited; appendix sources and subsections removed.')
