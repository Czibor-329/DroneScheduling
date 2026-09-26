"""Raw-data physical primitives for reproducible figures; no historical-output reads."""
from pathlib import Path
from collections import Counter,defaultdict
import math,json
import numpy as np
import openpyxl,rasterio
from pyproj import Geod

def find_data_root():
    for ancestor in Path(__file__).resolve().parents:
        if (ancestor/'dataset/无人机应急物资运输基础数据').is_dir():
            return ancestor
    raise FileNotFoundError('The provided dataset folder must exist in an ancestor directory.')

ROOT=find_data_root()
HERE=Path(__file__).parent
DATA=ROOT/'dataset/无人机应急物资运输基础数据'
def book(name):return openpyxl.load_workbook(DATA/name,data_only=True)
ws=book('调度中心与服务区.xlsx').active
nodes={}
for r in [3]+list(range(7,22)):
    code,name,lon,lat,z,*_=list(ws.values)[r-1]
    nodes[code]={'lon':lon,'lat':lat,'ground':z,'z':z+(0 if code=='O01' else 30)}
ws=book('运输无人机数据.xlsx').active
types={}
for r in range(3,6):
    v=[c.value for c in ws[r]]
    keys=['id','name','mass','capacity','volume','speed','range_empty','range_full','energy','reserve_pct','prep','load','handoff','per_box','up','down','eta','down_eta']
    types[v[0]]=dict(zip(keys,v))
for r in range(20,23):
    g,b,t=[ws.cell(r,c).value for c in range(1,4)]
    types[g].update(batteries=b,charge_full=t,aircraft=sum(ws.cell(rr,2).value==g for rr in range(9,17)))
aircraft={ws.cell(r,1).value:ws.cell(r,2).value for r in range(9,17)}
ws=book('物资需求与配送时限.xlsx')['逐箱货箱清单']
boxes={}
for vals in list(ws.values)[1:]:
    code,dest,kind,mass,volume,first,first_due,due,weight=vals
    boxes[code]=dict(dest=dest,kind=kind,mass=mass,volume=volume,first=first=='是',first_due=first_due,due=due,weight=weight)
dem_path=next((ROOT/'dataset').rglob('*.tif'))
ras=rasterio.open(dem_path)
dem=ras.read(1)
inv=~ras.transform
geod=Geod(ellps='WGS84')
geo={}
def geometry(a,b):
    if (a,b) in geo:return geo[a,b]
    p,q=nodes[a],nodes[b]
    x0,y0=inv*(p['lon'],p['lat']);x1,y1=inv*(q['lon'],q['lat'])
    ts=[0.,1.]
    for start,end in [(x0,x1),(y0,y1)]:
        if abs(end-start)>1e-14:
            ts += [(k-start)/(end-start) for k in range(math.floor(min(start,end))+1,math.ceil(max(start,end))) if 0<(k-start)/(end-start)<1]
    ts=sorted(set(ts))
    params=[0,1]+[(s+t)/2 for s,t in zip(ts,ts[1:])]
    cells={(math.floor(y0+t*(y1-y0)),math.floor(x0+t*(x1-x0))) for t in params}
    elevations=[float(dem[r,c]) for r,c in cells]
    assert all(z!=ras.nodata for z in elevations)
    high=max(elevations)
    h=max(high+50,p['z'],q['z'])
    dist=geod.inv(p['lon'],p['lat'],q['lon'],q['lat'])[2]
    ans=dict(distance=dist,terrain_max=high,cruise=h,up=h-p['z'],down=h-q['z'],cells=len(cells),endpoint_protection=h>high+50+1e-9)
    geo[a,b]=ans
    return ans
def segment(a,b,g,payload):
    t=types[g];z=geometry(a,b)
    ran=t['range_empty']-(t['range_empty']-t['range_full'])*(payload/t['capacity'])**1.5
    horizontal=t['energy']*z['distance']/ran
    climb=(t['mass']+payload)*9.80665*z['up']/(3.6e6*t['eta'])
    sec=z['up']/t['up']+z['distance']/t['speed']+z['down']/t['down']
    return sec,horizontal+climb,horizontal,climb
def charge(g,soc):
    return types[g]['charge_full']*(.65*(.9-soc)/.9+.35 if soc<.9 else .35*(1-soc)/.1)
def replay(g,route,ids,start=0.,mass_scale=1.,volume_scale=1.,energy_scale=1.):
    t=types[g]
    load=sum(boxes[b]['mass'] for b in ids)*mass_scale
    volume=sum(boxes[b]['volume'] for b in ids)*volume_scale
    sec=start+t['prep']+len(ids)*t['load'];energy=0;delivery={};legs=[]
    for a,b in zip(route,route[1:]):
        st,e,eh,eu=segment(a,b,g,load)
        legs.append(dict(origin=a,destination=b,payload=load,seconds=st,energy=e*energy_scale))
        sec+=st;energy+=e*energy_scale
        local=[bb for bb in ids if boxes[bb]['dest']==b]
        if b!='O01':
            sec+=t['handoff']+len(local)*t['per_box']
            delivery.update({bb:sec for bb in local})
            load-=sum(boxes[bb]['mass'] for bb in local)*mass_scale
    soc=1-energy/t['energy']
    return dict(mass=sum(boxes[b]['mass'] for b in ids)*mass_scale,volume=volume,return_time=sec,duration=sec-start,energy=energy,soc=soc,charge=charge(g,soc),delivery=delivery,legs=legs)
def peak(intervals):
    events=[]
    for a,b in intervals:events.extend([(a,1),(b,-1)])
    now=best=0
    for _,v in sorted(events):now+=v;best=max(best,now)
    return best
