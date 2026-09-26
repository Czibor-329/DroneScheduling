from pathlib import Path
import json, hashlib, re
import pymupdf as fitz
from PIL import Image, ImageDraw
root=Path(__file__).resolve().parents[2]
out=root/'paper/revisions/q3_c5_20260927/qa'
out.mkdir(exist_ok=True)
doc=fitz.open(root/'paper/output/main_v1.29.pdf')
targets=[]
for i,p in enumerate(doc):
    text=p.get_text()
    if any(k in text for k in ('Q3-C5','预选中继位置','固定站点下的联合时间模型')):
        targets.append(i+1)
        p.get_pixmap(matrix=fitz.Matrix(1.3,1.3)).save(out/f'page_{i+1}.png')
for start in range(0,len(doc),16):
    sheet=Image.new('RGB',(4*315,4*462),'#cccccc')
    draw=ImageDraw.Draw(sheet)
    for k in range(start,min(start+16,len(doc))):
        pix=doc[k].get_pixmap(matrix=fitz.Matrix(.5,.5))
        im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
        im.thumbnail((305,433))
        x=(k-start)%4*315+5;y=(k-start)//4*462+22
        sheet.paste(im,(x,y));draw.text((x,y-18),str(k+1),fill='black')
    sheet.save(out/f'overview_{start//16+1}.png')
hashes=json.loads((out.parent/'q4_hashes.json').read_text())
assert all(hashlib.sha256((root/p).read_bytes()).hexdigest()==h for p,h in hashes.items())
old=(out.parent/'abstract.tex').read_text(encoding='utf8');new=(root/'paper/src/abstract.tex').read_text(encoding='utf8')
assert old[old.index('针对问题四，'):]==new[new.index('针对问题四，'):]
old=(out.parent/'section9.tex').read_text(encoding='utf8');new=(root/'paper/src/section9.tex').read_text(encoding='utf8')
assert old[old.index('独立分组方面，'):]==new[new.index('独立分组方面，'):]
print(json.dumps(dict(pages=len(doc),changed_content_pages=targets,q4_unchanged=True),ensure_ascii=False))
