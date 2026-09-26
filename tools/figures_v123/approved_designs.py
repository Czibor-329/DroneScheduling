"""The three user-approved B designs, promoted with identical visual geometry."""
from pathlib import Path
import csv,json,hashlib,warnings
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Polygon,FancyArrowPatch,Circle
from matplotlib.backends.backend_pdf import PdfPages

OUT=Path(__file__).resolve().parents[3]/'paper/figures/revisionC'
SRC=OUT/'source_data'
INK='#26323F';GRAY='#78818A';LINE='#D7DDE2'
BLUE='#285880';TEAL='#187B80';COPPER='#B8783C';PURPLE='#7862A3'
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Microsoft YaHei','Arial','DejaVu Sans'],
 'font.size':9,'axes.labelsize':9,'axes.titlesize':9,'xtick.labelsize':8,'ytick.labelsize':8,
 'legend.fontsize':9,'svg.fonttype':'none','pdf.fonttype':42,'axes.unicode_minus':False,
 'text.color':INK,'axes.labelcolor':INK,'xtick.color':GRAY,'ytick.color':GRAY,
 'axes.linewidth':.6,'axes.spines.top':False,'axes.spines.right':False,
 'figure.facecolor':'white','axes.facecolor':'white','savefig.facecolor':'white'})
FIGS=[];QA=[]

def canvas(height):return plt.figure(figsize=(165/25.4,height/25.4))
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

def icon_boxes(ax):
 ax.set(xlim=(0,34),ylim=(0,25));ax.axis('off')
 for i,x in enumerate([5,21]):
  ax.add_patch(Rectangle((x-2,2),11,21,facecolor='#EEF3F8',edgecolor=BLUE,lw=.7))
  for j,y in enumerate([5,11,17]):
   ax.add_patch(Rectangle((x,y),7,4.5,facecolor='white',edgecolor=BLUE,lw=.9))
   ax.text(x+3.5,y+2.2,str(i*3+j+1),ha='center',va='center',fontsize=8,color=BLUE)

def icon_route(ax):
 ax.set(xlim=(0,34),ylim=(0,25));ax.axis('off')
 xx=[1,6,11,17,23,29,33];yy=[3,8,4,13,7,11,3]
 ax.fill_between(xx,2,yy,color='#EEF1F1');ax.plot(xx,yy,color='#A4B4B6',lw=.8)
 nodes=[(3,5),(11,19),(27,17)]
 for p,q in [(nodes[0],nodes[1]),(nodes[1],nodes[2]),(nodes[2],nodes[0])]:arrow(ax,p,q,color=TEAL,lw=1.0)
 for i,(x,y) in enumerate(nodes):
  ax.scatter(x,y,s=27 if i==0 else 22,marker='s' if i==0 else 'o',facecolors='white',edgecolors=TEAL,lw=1,zorder=5)
 for (x,y),label,offset in zip(nodes,['O','S1','S2'],[(1,-4),(-2,3),(2,2)]):ax.text(x+offset[0],y+offset[1],label,fontsize=8,color=TEAL,ha='center')

def icon_relay(ax):
 ax.set(xlim=(0,34),ylim=(0,25));ax.axis('off')
 xx=[1,8,16,22,33];yy=[3,4,10,4,3]
 ax.fill_between(xx,1,yy,color='#F4EFEA');ax.plot(xx,yy,color='#C4B3A2',lw=.8)
 origin=(3,4);relay=(17,20);service=(31,4)
 arrow(ax,origin,relay,COPPER,lw=1.0,style='<->');arrow(ax,relay,service,COPPER,lw=1.0,style='<->')
 ax.scatter(*origin,marker='s',s=24,color=COPPER,zorder=5);ax.scatter(*relay,marker='D',s=31,color=COPPER,zorder=5);ax.scatter(*service,s=24,color=COPPER,zorder=5)
 ax.text(3,.1,'网关',ha='center',fontsize=8);ax.text(17,23,'中继',ha='center',fontsize=8);ax.text(31,.1,'服务区',ha='center',fontsize=8)

def icon_groups(ax):
 ax.set(xlim=(0,34),ylim=(0,25));ax.axis('off')
 ax.add_patch(Rectangle((1,2),19,21,facecolor='#F0ECF6',edgecolor=PURPLE,lw=.85))
 ax.text(10.5,19,'G1',ha='center',fontsize=8,color=PURPLE)
 for x in [4,8.2,12.4,16.6]:
  for y in [7,12]:ax.add_patch(Rectangle((x-1.25,y-1.25),2.5,2.5,facecolor=PURPLE,edgecolor='white',lw=.4))
 for y,label in [(14,'G2'),(2,'G3')]:
  ax.add_patch(Rectangle((23,y),10,9,facecolor='#F7F5FA',edgecolor=PURPLE,lw=.85))
  ax.text(28,y+6,label,ha='center',fontsize=8,color=PURPLE)
  ax.add_patch(Rectangle((26.8,y+1),2.4,2.4,facecolor=PURPLE,edgecolor='white',lw=.4))

def roadmap():
 fig=canvas(125)
 txt(fig,6,117,'四问递进，共用一套物理基础',fontsize=13,fontweight='bold',va='center')
 txt(fig,6,108,'模型示意：整箱组批 → 时间调度 → 通信协同 → 独立配置',fontsize=9,color=GRAY,va='center')
 centers=[23.25,62.75,102.25,141.75]
 stages=[('01','单点组批',BLUE,icon_boxes,'完整箱组精确覆盖\nPareto动态规划','最少架次\n能耗与累计作业量'),
         ('02','运输调度',TEAL,icon_route,'多点候选路线\n机体与电池双链','逐箱交付时刻\n实体设备安排'),
         ('03','通信协同',COPPER,icon_relay,'中继任务安排\n连续链路认证','运输—通信\n联合任务基线'),
         ('04','独立分区',PURPLE,icon_groups,'原子单元与区间峰值\n分区完整枚举','分型设备缺口\n工作量均衡代价')]
 for x,(num,title,color,icon,method,result) in zip(centers,stages):
  txt(fig,x-16,97,num,fontsize=9,color=color,fontweight='bold')
  txt(fig,x-9,97,title,fontsize=10,fontweight='bold')
  line(fig,(x-16,93),(x+16,93),color=color,lw=1.8)
  icon(axmm(fig,x-17,64,34,25))
  txt(fig,x,56,method,fontsize=9,color=GRAY,ha='center',va='center',linespacing=1.65)
  line(fig,(x-13,46),(x+13,46),color=LINE,lw=.65)
  txt(fig,x,37,result,fontsize=9,ha='center',va='center',linespacing=1.65)
 # A narrow shared base replaces a second row of explanatory boxes.
 rect(fig,6,10,153,14,INK)
 txt(fig,10,17,'共同物理基础',color='white',fontsize=9,fontweight='bold',va='center')
 for x,t in [(61,'距离与地形净空'),(106,'逐段时间与能耗'),(145,'资源占用')]:txt(fig,x,17,t,color='white',fontsize=8,ha='center',va='center')
 txt(fig,6,4,'80箱需求 · 15个服务区 · 地形、机型与链路参数',fontsize=8,color=GRAY,va='center')
 export(fig,'roadmap')

def reserve():
 with (SRC/'q1_reserve_scan.csv').open(encoding='utf-8-sig') as h:rows=list(csv.DictReader(h))
 limits=json.loads((SRC/'q1_boundaries.json').read_text(encoding='utf8'));a=limits['reserve_18_pct'];b=limits['reserve_all_pct']
 x=np.array([float(r['reserve_pct']) for r in rows if r['feasible']=='True']);y=np.array([int(r['trips']) for r in rows if r['feasible']=='True'])
 fig=canvas(113)
 txt(fig,6,105,'两条边界，决定运输方案的适用范围',fontsize=13,fontweight='bold',va='center')
 ax=axmm(fig,17,21,141,61)
 ax.set(xlim=(-.6,40.6),ylim=(17,27.8),xticks=[0,10,20,30,40],yticks=[18,20,22,24,26],ylabel='最低运输架次 / 次',xlabel='共同返航余量 / %')
 ax.tick_params(length=2.5,pad=4);ax.xaxis.labelpad=7
 for lo,hi,color in [(0,a,'#EAF1F7'),(a,b,'#FAEFDF'),(b,40.6,'#EFEAF5')]:ax.axvspan(lo,hi,color=color,zorder=0)
 for yy in [18,20,22,24,26]:ax.axhline(yy,color='white',lw=.8,zorder=0)
 for boundary,color in [(a,BLUE),(b,COPPER)]:ax.axvline(boundary,color=color,ls=(0,(4,3)),lw=1.25,zorder=2)
 ax.scatter(x[x<=a],y[x<=a],s=26,c=BLUE,edgecolor='white',lw=.6,zorder=3)
 ax.scatter(x[x>a],y[x>a],s=30,c=COPPER,edgecolor='white',lw=.6,zorder=3)
 for xx,yy,size in [(20,18,12),(25,19,10),(30,20,12),(35,25,12)]:
  ax.annotate(str(yy),(xx,yy),xytext=(-4 if xx==35 else 0,8),textcoords='offset points',ha='right' if xx==35 else 'center',fontsize=size,fontweight='bold',color=INK)
 ax.text(11.5,27.1,'保持18架次',fontsize=9,ha='center',color=BLUE,fontweight='bold')
 ax.text(29.2,27.1,'必须增加架次',fontsize=9,ha='center',color=COPPER,fontweight='bold')
 ax.text(37.9,27.1,'不可行',fontsize=9,ha='center',color=PURPLE,fontweight='bold')
 ax.text(37.9,21.6,'无解',fontsize=12,ha='center',color=PURPLE,fontweight='bold')
 # Critical values have their own hierarchy above the chart, aligned to the exact x positions.
 for boundary,value,label,color in [(a,'23.0891%','维持18架次的余量上限',BLUE),(b,'35.2683%','完成全部运输的余量上限',COPPER)]:
  x_mm=17+141*(boundary+.6)/41.2
  txt(fig,x_mm,94,value,fontsize=12,fontweight='bold',color=color,ha='center',va='center')
  txt(fig,x_mm,87,label,fontsize=8,color=GRAY,ha='center',va='center')
 txt(fig,17,5,'安全余量继续增加时，增加架次最终也无法弥补单箱的运输限制。',fontsize=8,color=GRAY,va='center')
 export(fig,'q1_reserve_boundaries')

def q4_tradeoff():
 d=json.loads((SRC/'q4_verified_comparison.json').read_text(encoding='utf8'))
 assert d['2']['balanced']['deficit']-d['2']['resource_priority']['deficit']==5
 assert d['3']['balanced']['deficit']-d['3']['resource_priority']['deficit']==7
 fig=canvas(120)
 txt(fig,6,112,'均衡要求使设备缺口增加5件或7件',fontsize=13,fontweight='bold',va='center')
 txt(fig,6,102,'CV下降的同时，设备缺口与总能耗上升。',fontsize=9,color=GRAY,va='center')
 legend=axmm(fig,6,91,153,7);legend.axis('off');legend.set(xlim=(0,153),ylim=(0,7))
 legend.scatter(2,3.5,s=36,c=BLUE);legend.text(6,3.5,'资源缺口优先',fontsize=9,va='center')
 legend.scatter(53,3.5,s=32,c=COPPER,marker='s');legend.text(57,3.5,'增加均衡要求：CV ≤ 0.35',fontsize=9,va='center')
 rect(fig,6,56,153,23,'#EFF4F8');rect(fig,6,30,153,23,'#F7F3ED')
 axes=[]
 for col,(left,width,key,title,lim,ticks,fmt) in enumerate([
  (27,54,'deficit','设备缺口 / 件',(0,12),[0,6,12],'{:.0f}'),
  (93,28,'cv','工作量 CV',(0,1.3),[0,.6,1.2],'{:.3f}'),
  (131,28,'energy','能耗 / kWh',(68.5,74),[69,71,73],'{:.2f}')]):
  ax=axmm(fig,left,28,width,52);axes.append(ax)
  ax.patch.set_alpha(0);ax.set(xlim=lim,ylim=(-.45,1.5),xticks=ticks,yticks=[])
  ax.spines[['top','right','left']].set_visible(False);ax.spines['bottom'].set_color(LINE);ax.tick_params(axis='x',length=2.5,pad=4)
  ax.set_title(title,loc='left',pad=8,fontsize=11 if col==0 else 9,fontweight='bold' if col==0 else 'normal',color=INK if col==0 else GRAY)
  for K,ypos in [('2',1),('3',0)]:
   base=d[K]['resource_priority'][key];alt=d[K]['balanced'][key]
   ax.plot([base,alt],[ypos,ypos],color=COPPER if col==0 else '#BCC5CD',lw=1.3 if col==0 else .9,zorder=1)
   ax.scatter(base,ypos,s=48 if col==0 else 29,color=BLUE,zorder=3)
   ax.scatter(alt,ypos,s=42 if col==0 else 26,color=COPPER,marker='s',zorder=3)
   if col==0:
    ax.annotate(f'+{int(alt-base)}件',((base+alt)/2,ypos),xytext=(0,9),textcoords='offset points',ha='center',va='bottom',fontsize=12,fontweight='bold',color=COPPER)
    for val in [base,alt]:ax.annotate(fmt.format(val),(val,ypos),xytext=(0,-10),textcoords='offset points',ha='center',va='top',fontsize=10,fontweight='bold')
   else:
    ax.annotate(fmt.format(base),(base,ypos),xytext=(0,7),textcoords='offset points',ha='center',va='bottom',fontsize=9)
    ax.annotate(fmt.format(alt),(alt,ypos),xytext=(0,-9),textcoords='offset points',ha='center',va='top',fontsize=9)
 txt(fig,10,67,'两组',fontsize=10,fontweight='bold',va='center')
 txt(fig,10,40,'三组',fontsize=10,fontweight='bold',va='center')
 txt(fig,6,12,'CV越小，各组累计工作量越接近。设备缺口按类型分别计算后求和。',fontsize=8,color=GRAY,va='center')
 txt(fig,6,5,'比较均固定22个运输任务与5个中继任务；分组后按规则复制跨组保障任务。',fontsize=8,color=GRAY,va='center')
 export(fig,'q4_results')


from style_b import export

if __name__ == '__main__':
 roadmap();reserve();q4_tradeoff();plt.close('all')
