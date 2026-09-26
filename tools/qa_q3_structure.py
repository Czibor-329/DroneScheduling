from pathlib import Path
import sys,json,hashlib,re
import pymupdf as fitz
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[2]
name=sys.argv[1] if len(sys.argv)>1 else 'flood_solution'
out=ROOT/'paper/revisions/q3_structure_20260927'/name
out.mkdir(exist_ok=True)
doc=fitz.open(ROOT/'paper/output'/f'{name}.pdf')
pages=[]
for i,p in enumerate(doc):
    t=p.get_text()
    if (33<=i<=47) or 'Q3-C5' in t:
        pages.append(i)
        p.get_pixmap(matrix=fitz.Matrix(1.35,1.35)).save(out/f'page_{i+1}.png')
for start in range(0,len(pages),8):
    sheet=Image.new('RGB',(4*360,2*540),'#cccccc');draw=ImageDraw.Draw(sheet)
    for j,i in enumerate(pages[start:start+8]):
        pix=doc[i].get_pixmap(matrix=fitz.Matrix(.58,.58))
        im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples);im.thumbnail((350,510))
        x=j%4*360+5;y=j//4*540+22
        sheet.paste(im,(x,y));draw.text((x,y-18),str(i+1),fill='black')
    sheet.save(out/f'overview_{start//8+1}.png')
h=json.loads((out.parent/'q4_hashes.json').read_text(encoding='utf8'))
assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==v for p,v in h.items())
s=(ROOT/'paper/src/section6.tex').read_text(encoding='utf8')
heads=re.findall(r'\\subsection\{([^}]+)\}',s)
assert heads[-3:]==['方法一：运输与中继联合调度模型','方法二：预选中继位置后联合排程','联合方案结果与验证']
results=s[s.index('\\subsection{联合方案结果与验证}'):]
assert 'revisionC/q3_' not in results
assert not re.search(r'1287|0\.001456|JF-R00',results)
metrics=json.loads((ROOT/'paper/figures/q3_c5/source_data/evidence.json').read_text(encoding='utf8'))
assert sum(metrics['bins'])==1259
report=dict(pdf=name,pages=len(doc),review_pages=[i+1 for i in pages],headings=heads,q4_unchanged=True)
(out/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(report,ensure_ascii=False))
