"""Approved B visual system for the manuscript's non-Q3 scientific figures."""
from pathlib import Path
import json, warnings, hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
from matplotlib.text import Text
from matplotlib.transforms import Bbox
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'paper/figures/revisionC'
SRC = OUT / 'source_data'
OUT.mkdir(parents=True, exist_ok=True)
INK='#26323F'; GRAY='#78818A'; LINE='#D7DDE2'
BLUE='#285880'; TEAL='#187B80'; COPPER='#B8783C'; PURPLE='#7862A3'
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Microsoft YaHei','Arial','DejaVu Sans'],
 'font.size':9,'axes.labelsize':9,'axes.titlesize':9,'xtick.labelsize':8,'ytick.labelsize':8,
 'legend.fontsize':9,'svg.fonttype':'none','pdf.fonttype':42,'axes.unicode_minus':False,
 'text.color':INK,'axes.labelcolor':INK,'xtick.color':GRAY,'ytick.color':GRAY,
 'axes.linewidth':.6,'axes.spines.top':False,'axes.spines.right':False,
 'figure.facecolor':'white','axes.facecolor':'white','savefig.facecolor':'white'})

def canvas(height): return plt.figure(figsize=(165/25.4,height/25.4))
def axmm(fig,x,y,w,h):
    fw,fh=fig.get_size_inches()*25.4
    return fig.add_axes([x/fw,y/fh,w/fw,h/fh])
def txt(fig,x,y,t,**kw):
    fw,fh=fig.get_size_inches()*25.4
    return fig.text(x/fw,y/fh,t,**kw)
def line(fig,p,q,**kw):
    fw,fh=fig.get_size_inches()*25.4
    fig.add_artist(plt.Line2D([p[0]/fw,q[0]/fw],[p[1]/fh,q[1]/fh],transform=fig.transFigure,**kw))
def rect(fig,x,y,w,h,fc):
    fw,fh=fig.get_size_inches()*25.4
    fig.add_artist(Rectangle((x/fw,y/fh),w/fw,h/fh,transform=fig.transFigure,facecolor=fc,edgecolor='none',zorder=-5))
def arrow(ax,p,q,color=GRAY,lw=.85,style='-|>'):
    ax.add_patch(FancyArrowPatch(p,q,arrowstyle=style,mutation_scale=7,color=color,lw=lw))

def export(fig,name):
    """Save editable vector originals and print/preview assets with local QA."""
    # Manuscript captions are the single source of figure titles. Retain panel
    # names, numerical callouts, axis labels and legends at their original size.
    fw,fh=fig.get_size_inches()*25.4
    removed=[]
    if name in ['common_model_uses','q1_batch_selection','q1_dp_reuse','q2_resource_chain','q2_flow']:
        for ax in fig.axes:
            for t in list(ax.texts):
                if t.get_position()[1]<=10 and t.get_fontsize()<=8:
                    removed.append(t.get_text());t.remove()
    for t in list(fig.texts):
        x,y=t.get_position();x*=fw;y*=fh
        if (t.get_fontsize()>=13 and y>fh-16) or (abs(x-6)<.1 and t.get_fontsize()==9 and y>=fh-25) or (x<25 and y<=16 and t.get_fontsize()<=8):
            removed.append(t.get_text());t.remove()
    trim={'roadmap':22,'arc_geometry':9,'common_model_uses':20,'q1_batch_selection':9,
          'q1_dp_reuse':12,'q1_components':21,'q1_reserve_boundaries':12,
          'q2_resource_chain':20,'q2_flow':9,'q2_delivery_improvement':24,
          'q2_robustness':24,'q2_R1_routes':24,'q2_R1_drone_gantt':24,
          'q2_R1_battery_gantt':24,'q4_mechanism':20,'q4_results':18}.get(name,0)
    bottom={'q2_delivery_improvement':13,'q2_robustness':10,'q2_R1_routes':9,
            'q2_R1_drone_gantt':9,'q2_R1_battery_gantt':9,'q4_results':10}.get(name,0)
    box=Bbox.from_extents(0,bottom/25.4,fw/25.4,(fh-trim)/25.4)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        fig.canvas.draw()
        renderer=fig.canvas.get_renderer()
        bounds=Bbox.from_extents(0,fig.bbox.height*bottom/fh,fig.bbox.width,fig.bbox.height*(fh-trim)/fh)
        outside=[]
        for obj in fig.findobj(match=Text):
            if not obj.get_visible() or not obj.get_text().strip(): continue
            b=obj.get_window_extent(renderer)
            if b.x0 < bounds.x0-1 or b.x1 > bounds.x1+1 or b.y0 < bounds.y0-1 or b.y1 > bounds.y1+1:
                outside.append(obj.get_text())
        for ext in ['pdf','svg']: fig.savefig(OUT/f'{name}.{ext}',bbox_inches=box)
        fig.savefig(OUT/f'{name}.png',dpi=200,bbox_inches=box)
        fig.savefig(OUT/f'{name}.tiff',dpi=600,bbox_inches=box,pil_kwargs={'compression':'tiff_lzw'})
        with Image.open(OUT/f'{name}.png') as im:
            im.convert('L').save(OUT/f'{name}_gray.png')
        missing=sorted(set(str(w.message) for w in caught if 'Glyph' in str(w.message)))
    texts=[o.get_text() for o in fig.findobj(match=Text) if o.get_visible()]
    forbidden=[t for t in texts if any(x in t for x in ['R1+','R1plus','复算','.csv','.xlsx','.json'])]
    qa={'name':name,'size_mm':[fw,fh-trim-bottom],'removed_redundant_headers_and_footnotes':removed,'text_outside_canvas':outside,
        'missing_glyphs':missing,'forbidden_visible_terms':forbidden,
        'svg_editable_text':'<text' in (OUT/f'{name}.svg').read_text(encoding='utf-8'),
        'pdf_sha256':hashlib.sha256((OUT/f'{name}.pdf').read_bytes()).hexdigest()}
    (OUT/f'{name}_qa.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf-8')
    if missing or outside or forbidden: print(json.dumps(qa,ensure_ascii=False))
    return qa
