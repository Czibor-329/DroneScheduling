from pathlib import Path
import json, re, ast, hashlib
import pymupdf
ROOT=Path(__file__).resolve().parents[2]
final=ROOT/'paper/output/main_v1.42.pdf'
preview=ROOT/'paper/output/flood_solution.pdf'
doc=pymupdf.open(final); old=pymupdf.open(preview)
assert len(doc)==len(old)
equal=[]
for p,q in zip(doc,old):
    equal.append(p.get_pixmap(matrix=pymupdf.Matrix(1,1)).samples ==
                 q.get_pixmap(matrix=pymupdf.Matrix(1,1)).samples)
assert all(equal)
text='\n'.join(p.get_text() for p in doc)
for term in ['10488','10517','8429','9438','3146','两阶段方法的空间筛选','两阶段方法的候选生成与计数核查']:
    assert term in text,term
src=(ROOT/'paper/src/appendix.tex').read_text(encoding='utf-8')
part=src[src.index('\\subsection{两阶段方法的候选生成与计数核查}'):src.index('\\section{问题四固定任务分区关键程序}')]
blocks=re.findall(r'\\begin\{lstlisting\}[^\n]*\n(.*?)\\end\{lstlisting\}',part,re.S)
for b in blocks: ast.parse(b)
log=(ROOT/'paper/build/main_v1.42.log').read_text(encoding='utf-8',errors='replace')
errors=[line for line in log.splitlines() if any(t in line for t in
        ['Overfull','Missing character','undefined references','multiply defined'])]
assert not errors, errors
report=dict(version='1.42',pages=len(doc),preview_render_identical_pages=sum(equal),
    new_code_blocks_syntax_checked=len(blocks),layout_errors=errors,
    visually_reviewed_pdf_pages=[7,43,44,65,66],
    pdf_sha256=hashlib.sha256(final.read_bytes()).hexdigest())
(ROOT/'paper/revisions/v1.42_qa/report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
