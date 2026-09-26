"""Full-page manuscript roadmap: inputs, four model pipelines and validation."""
from style_b import *

fig=canvas(232)
ax=axmm(fig,0,0,165,232)
ax.set(xlim=(0,165),ylim=(0,232));ax.axis('off')
def box(x,y,w,h,fc,ec=LINE):
    ax.add_patch(Rectangle((x,y),w,h,facecolor=fc,edgecolor=ec,lw=.65))
def text(x,y,s,size=8.6,color=INK,weight='normal',ha='left'):
    ax.text(x,y,s,fontsize=size,color=color,weight=weight,ha=ha,va='center',linespacing=1.45)
def down(y1,y2,label=None):
    arrow(ax,(82.5,y1),(82.5,y2),GRAY,1)
    if label:text(87,y1+(y2-y1)/2,label,7.7,GRAY)

box(1,205,163,26,'#F0F3F5')
text(5,226,'共同输入与物理计算',10,INK,'bold')
text(5,219,'80箱需求与时限 · 15个服务区 · DEM · 三型运输机 · 电池 · 中继与链路参数',8.3)
text(5,211,'穿越像元 → 地形净空与三阶段飞行 → 逐段剩余载荷与能耗 → SOC及充电占用',8.3)
down(205,200)
stages=[
 (160,40,BLUE,'01  单点往返：安全载荷与整箱组批',
  [('可行批次','往返能耗单调性\n二分安全载荷\n枚举机型与非空箱组'),
   ('精确求解','逐区状态压缩DP\n同状态非支配筛选\n跨区合并完整前沿'),
   ('结果与核验','质量／体积／SOC\n18架次下界与构造\n余量扫描及单箱边界')],
  '输出：Q1-C1／C2；架次、能耗、累计作业量及安全余量边界'),
 (108,43,TEAL,'02  多点运输：路线选择与共享资源排程',
  [('候选与时限','箱数组合＋访问顺序\n逐点交付偏移\n医疗／首批／普通时限'),
   ('联合求解','机体、电池独立建链\nMILP逐阶段优化\n比较十种政策目标'),
   ('解码与核验','还原80箱及设备编号\n核验充电接续与时限\n能耗扰动后再排程')],
  '输出：交付与返航指标、能源代价、逐箱和逐台设备时刻表'),
 (51,47,COPPER,'03  连续通信：运输与中继联合调度',
  [('路线与站点','Q2-C1运输邻域候选\n节点／中点／地形锚点\n300 m高度启发式初筛'),
   ('认证与排程','双向预算＋区间上界\n地形包络／递归二分\n联合安排出动和服务'),
   ('全程复核','运输与中继资源排他\n逐箱时限、SOC与能耗\n区间证书及最紧裕量')],
  '输出：Q3-C4，22个运输＋5个中继任务；1287个区间通过认证'),
 (1,40,PURPLE,'04  固定任务分区：最低独立配置与均衡代价',
  [('分区与复制','多点联系传递闭包\n形成10个不可拆单元\n跨组中继按需复制'),
   ('完整枚举','两组511／三组9330种\n各型占用区间峰值\n构造达到峰值的编号'),
   ('比较与选择','分型需求及库存缺口\n工作量CV与复制能耗\n均衡阈值敏感性')],
  '输出：两组／三组配置、1／3件最低缺口及均衡要求下的增配代价')]
for y,h,col,title,steps,out in stages:
    box(1,y,163,h,'white',col)
    box(1,y+h-8,163,8,col,col)
    text(5,y+h-4,title,9.5,'white','bold')
    mid=y+(h-8+9)/2
    for x,(head,body) in zip([5,60,115],steps):
        text(x,mid+7,head,9,col,'bold')
        text(x,mid-3,body,8.2)
    arrow(ax,(51,mid-2),(57,mid-2),col)
    arrow(ax,(106,mid-2),(112,mid-2),col)
    ax.plot([5,160],[y+8,y+8],color=LINE,lw=.6)
    text(5,y+4,out,7.8,col)
down(160,151,'单点方案作为构造基础，允许重新组批')
down(108,98,'以Q2-C1生成运输邻域，再联合调整时刻')
down(51,41,'冻结Q3-C4的路线、任务时刻与通信关系')
export(fig,'roadmap_detailed')
