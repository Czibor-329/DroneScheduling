from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[2]
backup=ROOT/'paper/revisions/v1.44_sources';backup.mkdir(exist_ok=True)
for name in ('section1.tex','ai_use.tex'):
    shutil.copy2(ROOT/'paper/src'/name,backup/name)
p=ROOT/'paper/src/section1.tex';s=p.read_text(encoding='utf-8')
s=s.replace('height=0.86\\textheight','height=0.75\\textheight')
p.write_text(s,encoding='utf-8')
p=ROOT/'paper/src/ai_use.tex';old=p.read_text(encoding='utf-8')
refs=old[old.index('图片生成与制作范围包括'):old.index('\n\\item \\textbf{DeepSeek')]
p.write_text(r'''\clearpage
\section*{人工智能工具使用说明}
\addcontentsline{toc}{section}{人工智能工具使用说明}
本文使用ChatGPT与DeepSeek完成下列辅助工作。方案设计、模型建模思路、假设及适用边界的确定由团队成员负责；AI生成的代码由人工审查，AI提出的论文修改建议经人工复核后再决定是否采纳。

\noindent\textbf{（一）ChatGPT}
\begin{enumerate}
\item \textbf{代码实现。}团队成员负责方案设计、建模思路与边界条件的确定，将明确的计算步骤、目标函数和约束要求交由ChatGPT完成具体代码编写与调试。代码审查由人工完成，检查实现是否符合既定模型、边界处理是否正确以及结果是否满足约束，再据此确认或修正实现。相关关键程序见\ref{app:q1-code}、\ref{app:q2-code}、\ref{app:q3-code}和\ref{app:q4-code}。关键思考、模型决策与代码审查均由人工参与并负责，具体代码实现由AI完成。
\item \textbf{图片生成。}生成算法流程图、原理示意图、地图、甘特图及计算结果图，并调整图中标注与版式。'''+refs+r'''
\end{enumerate}

\noindent\textbf{（二）DeepSeek}
\begin{enumerate}
\item \textbf{提交附件的数据整理。}辅助整理随论文提交的附件，对输入数据、计算结果和明细表进行归类与格式统一，检查单位、字段和统计口径；整理结果经人工复核后用于提交。
\item \textbf{文章内容表述初审。}初步检查术语使用、语句表达和结果说明是否清晰、准确，提出表述修改建议；人工结合题意、模型与计算结果复核后，再进行修改。
\item \textbf{逻辑通顺初审。}初步检查段落衔接、推导顺序和论证过程是否连贯，提出可能存在的跳步或衔接问题；人工判断建议是否成立，复核后再调整正文。
\item \textbf{一致性初审。}初步检查符号、单位、数字、图表与正文以及前后结论的一致性；人工对照原始数据、程序输出和模型设定复核，确认问题后再修改。
\end{enumerate}
''',encoding='utf-8')
