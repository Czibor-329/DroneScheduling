from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[2]
src=ROOT/'src'
for name in ['abstract','section1','section3','section4','section5','section6','section7','section9']:
    p=src/(name+'.tex');s=p.read_text(encoding='utf8')
    s=s.replace('revisionB/','revisionC/').replace('Q3-103','Q3-C4')
    p.write_text(s,encoding='utf8')
p=src/'section6.tex';s=p.read_text(encoding='utf8')
mapping={'q3-flow':'q3_flow','comm-links':'q3_links','comm-blind-map':'q3_blind_map','q3-cert':'q3_cert','q3-tradeoff':'q3_tradeoff','map':'q3_routes','gantt':'q3_schedule','q3-switch':'q3_switch','q3-margin':'q3_margin'}
def replace(m):
    block=m.group();label=re.search(r'\\label\{fig:([^}]+)\}',block)
    if not label or label[1] not in mapping:return block
    cap=block[block.index('\\caption'):]
    return '\\begin{figure}[htbp]\\centering\n\\includegraphics[width=\\linewidth]{revisionC/'+mapping[label[1]]+'.pdf}\n'+cap
s=re.sub(r'\\begin\{figure\}.*?\\end\{figure\}',replace,s,flags=re.S)
s=s.replace('相对该架次开始时刻的秒数','相对该架次起飞（开始爬升）时刻的秒数')
if '\\label{sec:q3-selected}' not in s:
    s=s.replace('代表性方案Q3-C4的执行安排}','代表性方案Q3-C4的执行安排}\\label{sec:q3-selected}')
s=s.replace('横轴按对数分档，纵轴为区间数','横轴为区间数，纵轴按裕量阈值分档；左闭右开区间用于消除边界重复计数')
s=s.replace('阴影带为JF-R003与JF-R005的保障时段','阴影带为JF-R003与JF-R005的保障时段；折线连接离散记录，连续保障由区间认证判定')
p.write_text(s,encoding='utf8')
# Only code, code captions, section labels and listing configuration remain.
p=src/'appendix.tex';s=p.read_text(encoding='utf8');head=s[:s.index('\\section')]
config=s[s.index('\\renewcommand{\\lstlistingname}'):s.index('\\begin{lstlisting}')]
out=[head,config]
for section in re.split(r'(?=\\section\{)',s[s.index('\\section'):]):
    title=re.match(r'\\section\{[^\n]+',section)
    if not title:continue
    title=title[0].replace('问题四固定任务分区与复算输入','问题四固定任务分区关键程序')
    blocks=re.findall(r'\\begin\{lstlisting\}.*?\\end\{lstlisting\}',section,flags=re.S)
    out.extend(['\\clearpage\n'+title+'\n','\n\n'.join(blocks)+'\n'])
p.write_text('\n'.join(out),encoding='utf8')
