"""Q3-C4: caption-free, data-driven figures in the approved B palette."""
import csv,json
from collections import Counter
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import FancyBboxPatch,Patch
from matplotlib.lines import Line2D
from matplotlib.colors import ListedColormap
from style_b import *

def rows(name):
    with (SRC/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def save(fig,name):
    q=export(fig,name);assert not q['missing_glyphs'] and not q['text_outside_canvas'],q
    plt.close(fig)
def clean(ax,axis='x'):
    ax.set_axisbelow(True);ax.grid(axis=axis,color=LINE,lw=.55)
    for s in ax.spines.values():s.set_color(LINE)
    ax.tick_params(length=2)
def card(ax,x,y,w,h,text,color=BLUE):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.3,rounding_size=1.4',
        fc=color+'12',ec=color,lw=.8))
    ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=9,linespacing=1.6,color=INK)
def concepts():
    # Physical sizes in mm; keep 9 pt text while reducing padding and spacing.
    def panel(w,h):
        f=plt.figure(figsize=(w/25.4,h/25.4));a=axmm(f,1,1,w-2,h-2)
        a.set(xlim=(0,w-2),ylim=(0,h-2));a.axis('off');return f,a
    f,a=panel(140,49)
    labels=['Q2-C1运输方案\n运输邻域候选','固定离地300 m\n回传 · 基础能耗','连续覆盖认证\n逐段区间证明','联合调度\n时刻 · 站点 · 服务','方案可行性检验\n时限 · 资源 · 通信']
    coords=[(2,30),(51,30),(100,30),(76,2),(27,2)]
    for i,((x,y),s) in enumerate(zip(coords,labels)):
        card(a,x,y,36,15,s,[BLUE,TEAL,TEAL,PURPLE,COPPER][i])
        a.text(x+1,y+12.5,str(i+1).zfill(2),fontsize=6,color=GRAY)
    for p,q in [((38,37.5),(51,37.5)),((87,37.5),(100,37.5)),((118,29),(96,18)),((76,9.5),(63,9.5))]:arrow(a,p,q)
    a.text(118,22,'已认证候选',fontsize=8,color=TEAL,ha='center')
    a.text(7,9.5,'输出',color=COPPER,ha='center',va='center');arrow(a,(26,9.5),(14,9.5),COPPER)
    a.annotate('',xy=(20,29.5),xytext=(44,18),arrowprops=dict(arrowstyle='->',color=GRAY,connectionstyle='angle,angleA=90,angleB=180,rad=5',linestyle='--'))
    a.text(4,22,'未通过：更新候选',fontsize=8,color=GRAY)
    save(f,'q3_flow')
    f,a=panel(120,35)
    for y,mode in [(22,'直连'),(2,'单跳中继')]:
        a.text(1,y+4.5,mode,color=TEAL if y==22 else PURPLE,va='center',fontsize=9,fontweight='bold')
        card(a,22,y,20,9,'运输机',BLUE);card(a,95,y,22,9,'网关 G01',TEAL)
    arrow(a,(43,26.5),(94,26.5),TEAL,style='<->');a.text(68.5,29,'双向直连链路',ha='center',fontsize=8,color=TEAL)
    card(a,59,2,20,9,'中继机',PURPLE)
    arrow(a,(43,6.5),(58,6.5),PURPLE,style='<->');arrow(a,(80,6.5),(94,6.5),PURPLE,style='<->')
    a.text(50,13,'接入',ha='center',fontsize=8);a.text(87,13,'回传',ha='center',fontsize=8)
    save(f,'q3_links')
    f,a=panel(150,74)
    card(a,1,55,42,14,'依次检查各提供者\n计算全区间距离上界',BLUE)
    card(a,55,55,46,14,'第一级：最坏遮挡界\n距离上界 + 10 dB 合格？',TEAL)
    card(a,116,57,30,10,'生成区间证书',TEAL)
    arrow(a,(44,62),(54,62));arrow(a,(102,62),(115,62),TEAL);a.text(108,65,'是',fontsize=8)
    card(a,55,29,46,14,'第二级：逐像元包络\n全段无遮挡且损耗合格？',TEAL)
    arrow(a,(78,54),(78,44));a.text(81,48,'否',fontsize=8)
    a.annotate('',xy=(131,56),xytext=(102,36),arrowprops=dict(arrowstyle='->',color=TEAL,connectionstyle='angle,angleA=0,angleB=90,rad=5'))
    a.text(115,39,'是',fontsize=8)
    card(a,55,5,46,10,'区间长度 ≤ 0.05 s？',COPPER)
    arrow(a,(78,28),(78,16));a.text(81,21,'均未通过',fontsize=7)
    card(a,116,5,30,10,'拒绝该候选',COPPER);arrow(a,(102,10),(115,10),COPPER);a.text(108,13,'是',fontsize=8)
    card(a,1,3,42,14,'二分并递归认证\n两子区间均通过才接受',PURPLE)
    arrow(a,(54,10),(44,10),PURPLE);a.text(48,13,'否',fontsize=8)
    arrow(a,(22,18),(22,54),PURPLE)
    save(f,'q3_cert')

def tradeoff():
    d=rows('q3_candidates.csv');f=canvas(78);a=axmm(f,22,17,133,56)
    for r in d:
        chosen=r['candidate']=='Q3-C4';x=float(r['minutes']);y=float(r['energy_kwh'])
        a.scatter(x,y,s=105 if chosen else 50,marker='*' if chosen else 'o',c=COPPER if chosen else BLUE,zorder=4)
        a.annotate(r['candidate'],(x,y),xytext=(7,7 if chosen else -14),textcoords='offset points',fontsize=9,color=COPPER if chosen else BLUE,fontweight='bold' if chosen else 'normal')
    a.set(xlabel='联合完工时间 / min',ylabel='运输与中继总能耗 / kWh',xlim=(102,118),ylim=(69,70.16))
    clean(a,'both');save(f,'q3_tradeoff')

def mapbase():
    f=canvas(104);a=axmm(f,19,16,126,78);z=np.load(SRC/'q2_route_terrain_visualization.npz');b=z['bounds']
    im=a.imshow(z['elevation_m'],extent=[b[0],b[2],b[1],b[3]],cmap='Greys',vmin=0,vmax=800,alpha=.4,zorder=0)
    a.set(xlim=(b[0],b[2]),ylim=(b[1],b[3]),xlabel='经度 / °E',ylabel='纬度 / °N',xticks=[109.18,109.22,109.26],yticks=[23.01,23.04,23.07])
    a.ticklabel_format(useOffset=False,style='plain');a.set_aspect(1/np.cos(np.deg2rad(23.04)))
    cb=f.colorbar(im,cax=axmm(f,151,33,2.5,37),ticks=[0,400,800]);cb.outline.set_visible(False);cb.ax.tick_params(labelsize=8,length=2)
    cb.ax.set_title('高程\n/ m',fontsize=8,pad=8)
    return f,a
OFF={'O01':(-4,-12),'S001':(5,5),'S002':(5,-7),'S003':(-3,-13),'S004':(4,-3),'S005':(5,-3),'S006':(4,-8),'S007':(-5,5),'S008':(-2,6),'S009':(5,5),'S010':(-2,-13),'S011':(-6,-11),'S012':(5,3),'S013':(5,-4),'S014':(4,-4),'S015':(-5,4)}
def nodes(a,blind=False):
    for r in rows('q3_nodes.csv'):
        k=r['node'];x=float(r['lon']);y=float(r['lat']);bad=r['direct_available']=='False'
        a.scatter(x,y,marker='s' if k=='O01' else ('x' if blind and bad else 'o'),s=28 if k=='O01' else 20,color=INK if k=='O01' else (COPPER if blind and bad else TEAL),zorder=6)
        dx,dy=OFF[k]
        if not blind and k=='O01':dx,dy=-9,7
        if not blind and k=='S011':dx,dy=4,6
        t=a.annotate(k,(x,y),xytext=(dx,dy),textcoords='offset points',fontsize=8,ha='right' if dx<0 else 'left',zorder=8)
        t.set_path_effects([pe.withStroke(linewidth=2.7,foreground='white')])
def maps():
    f,a=mapbase();z=np.load(SRC/'q3_direct_grid.npz')
    a.pcolormesh(z['lon'],z['lat'],z['available'],cmap=ListedColormap([COPPER,TEAL]),alpha=.24,shading='nearest',vmin=0,vmax=1,rasterized=True,zorder=1)
    nodes(a,True);f.legend(handles=[Patch(fc=COPPER,alpha=.4,label='直连不合格'),Patch(fc=TEAL,alpha=.4,label='直连合格')],loc='upper center',ncol=2,frameon=False,bbox_to_anchor=(.5,1.01),fontsize=8)
    save(f,'q3_blind_map')
    f,a=mapbase();nd={r['node']:(float(r['lon']),float(r['lat'])) for r in rows('q3_nodes.csv')};seen=set()
    colors=dict(A=BLUE,B=TEAL,C=COPPER);styles=dict(A='-',B='--',C=':')
    for r in rows('q4_transport_tasks.csv'):
        route=['O01']+r['services'].split(',')+['O01'];g=r['kind']
        for p,q in zip(route,route[1:]):
            k=(g,*sorted([p,q]))
            if k in seen:continue
            seen.add(k);a.plot([nd[p][0],nd[q][0]],[nd[p][1],nd[q][1]],c=colors[g],ls=styles[g],lw=1.25,zorder=2)
    nodes(a)
    for i,r in enumerate(rows('q3_relay_tasks.csv')):
        x=float(r['lon']);y=float(r['lat']);a.scatter(x,y,c=PURPLE,marker='^',s=45,zorder=7)
        offsets=[(10,-3),(-10,12),(14,18),(-12,-2),(-7,9)]
        dx,dy=offsets[i]
        t=a.annotate(r['task'],(x,y),xytext=(dx,dy),textcoords='offset points',ha='right' if dx<0 else 'left',fontsize=8,color=PURPLE,zorder=9,arrowprops=dict(arrowstyle='-',color=PURPLE,lw=.55))
        t.set_path_effects([pe.withStroke(linewidth=2.5,foreground='white')])
    f.legend(handles=[Line2D([],[],c=colors[g],ls=styles[g],label=g+'型') for g in 'ABC']+[Line2D([],[],c=PURPLE,marker='^',ls='',label='中继站点')],loc='upper center',ncol=4,frameon=False,bbox_to_anchor=(.5,1.01),fontsize=8)
    save(f,'q3_routes')

def gantt():
    f=canvas(105);a=axmm(f,20,16,138,78);tr=rows('q4_transport_tasks.csv');rr=rows('q3_relay_tasks.csv')
    ids=sorted(set(r['source_air'] for r in tr))+sorted(set(r['source_air'] for r in rr));colors=dict(A=BLUE,B=TEAL,C=COPPER)
    for j,k in enumerate(ids):
        if j%2==0:a.axhspan(j-.45,j+.45,color='#F4F6F8',zorder=0)
    for r in tr+rr:
        j=ids.index(r['source_air']);s=float(r['start_s'])/60;e=float(r['return_s'])/60;relay=r['kind']=='R'
        a.barh(j,e-s,left=s,height=.62,color='#E1D9EC' if relay else colors[r['kind']],zorder=3)
        if relay:
            s1=float(r['service_start_s'])/60;e1=float(r['service_end_s'])/60
            a.barh(j,e1-s1,left=s1,height=.62,color=PURPLE,zorder=4)
        a.text((s+e)/2,j,r['task'].replace('CP-','').replace('JF-R','R'),ha='center',va='center',fontsize=7.5,color='white',zorder=5)
    a.set(yticks=range(len(ids)),yticklabels=ids,xlabel='时刻 / min',xlim=(0,105),xticks=[0,20,40,60,80,100],ylim=(len(ids)-.45,-.55));clean(a)
    f.legend(handles=[Patch(fc=colors[g],label=g+'型运输') for g in 'ABC']+[Patch(fc=PURPLE,label='中继服务'),Patch(fc='#E1D9EC',label='中继准备与往返')],loc='upper center',ncol=3,frameon=False,bbox_to_anchor=(.54,1.02),fontsize=8)
    save(f,'q3_schedule')

def switch():
    d=rows('q3_switch_trace.csv');f=canvas(82);a=axmm(f,20,17,138,60)
    x=np.array([float(r['relative_takeoff_s']) for r in d]);y=np.array([float(r['direct_margin_db']) for r in d])
    a.axvspan(428.5,1710.2,color=PURPLE,alpha=.09);a.axhline(0,color=GRAY,lw=.8,ls=':')
    a.plot(x,y,c=BLUE,lw=1.3,label='网关直连',marker='o',ms=2)
    for k,col in [('JF-R003',COPPER),('JF-R005',PURPLE)]:
        z=[r for r in d if r['relay_sortie_id']==k and r['access_margin_db'] not in ('','None')]
        a.plot([float(r['relative_takeoff_s']) for r in z],[float(r['access_margin_db']) for r in z],c=col,ls='--',marker='o',ms=3,lw=1.2,label=k+'接入')
    a.annotate('0.036 dB 接入',xy=(428.5,.036),xytext=(240,26),fontsize=8,color=COPPER,arrowprops=dict(arrowstyle='->',color=COPPER,lw=.8))
    a.annotate('恢复直连',xy=(1710.2,.197),xytext=(1530,27),fontsize=8,color=BLUE,arrowprops=dict(arrowstyle='->',color=BLUE,lw=.8))
    a.set(xlim=(0,2250),ylim=(-9,63),yticks=[0,10,20,30,40,50,60],xlabel='相对起飞时刻 / s',ylabel='链路裕量 / dB');clean(a,'y');a.legend(loc='upper center',frameon=False,ncol=1,fontsize=8)
    save(f,'q3_switch')
def margins():
    d=rows('q3_margin_bins.csv');n=[int(r['count']) for r in d];assert sum(n)==1287
    f=canvas(80);a=axmm(f,35,17,122,59);labels=['[0, 0.01)','[0.01, 0.1)','[0.1, 1)','[1, 5)','[5, 10)','[10, 20)','≥ 20']
    a.barh(range(7),n,color=[COPPER]*2+[BLUE]*5,height=.62,zorder=3)
    for i,v in enumerate(n):a.text(v+7,i,str(v),va='center',fontsize=9)
    a.set(yticks=range(7),yticklabels=labels,xlabel='连续证明区间数',ylabel='裕量范围 / dB',xlim=(0,550),xticks=[0,100,200,300,400,500],ylim=(6.6,-.7));clean(a)
    a.text(300,.3,'最小裕量 0.001456 dB\n共 1287 个区间',fontsize=9,color=COPPER,linespacing=1.7)
    save(f,'q3_margin')
if __name__=='__main__':
    concepts();tradeoff();maps();gantt();switch();margins()
