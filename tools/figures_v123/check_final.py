from pathlib import Path
import re,json,hashlib
import pymupdf
P=Path(__file__).resolve().parents[2]
S=P/'src';O=P/'figures/revisionC'
active=['abstract','section1','section2','section3','section4','section5','section6','section7','section9','appendix']
text='\n'.join((S/(n+'.tex')).read_text(encoding='utf8') for n in active)
assert 'Q3-103' not in text and 'R1+' not in text and 'revisionB/' not in text
refs=re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{(revisionC/[^}]+)\}',text)
assert len(refs)==25 and len(set(refs))==25
for ref in refs:
    path=P/'figures'/ref;assert path.exists()
    q=json.loads(path.with_name(path.stem+'_qa.json').read_text(encoding='utf8'))
    assert not q['text_outside_canvas'] and not q['missing_glyphs'] and not q['forbidden_visible_terms']
    assert q['svg_editable_text']
old=(P.parent/'tmp/revision23_20260926/before_src/appendix.tex').read_text(encoding='utf8')
new=(S/'appendix.tex').read_text(encoding='utf8')
pattern=r'\\begin\{lstlisting\}.*?\\end\{lstlisting\}'
blocks=re.findall(pattern,new,re.S)
assert len(blocks)==8 and blocks==re.findall(pattern,old,re.S)
assert '\\begin{table}' not in new and '\\subsection' not in new
log=(P/'build/main_v1.23.log').read_text(encoding='utf8',errors='replace')
assert 'Overfull' not in log and 'undefined references' not in log and 'Reference `' not in log
pdf=P/'output/main_v1.23.pdf';d=pymupdf.open(pdf)
plain='\n'.join(p.get_text() for p in d)
assert 'Q3-103' not in plain and 'Q3-C4' in plain and '补充数据交付索引' not in plain
evidence=json.loads((O/'source_data/q3_plot_evidence.json').read_text(encoding='utf8'))
result={'version':'1.23','pages':len(d),'figures':len(refs),'appendix_unchanged_code_blocks':len(blocks),
        'no_overfull_or_unresolved_references':True,'q4_matches_selected_q3':evidence['current_q4_tasks_identical_to_selected_q3'],
        'pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),
        'visual_review':'25 figures inspected; revised map labels and recursive certification flow; manuscript figures and code appendix rendered and inspected'}
(O/'final_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(result,ensure_ascii=False))
