"""Freeze the selected Q3-C4 plot evidence, verified against current Q4 tasks."""
from pathlib import Path
import csv,json,hashlib,sys
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from style_b import SRC

def csvout(name,rows):
    with (SRC/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def rows(name):
    with (SRC/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))

p=ROOT/'outputs/task3_teammate_103/best.json'
raw=json.loads(p.read_text(encoding='utf8'));s=raw['solution']
assert len(s['transport']['sorties'])==22 and len(s['relay_sorties'])==5
assert abs(s['makespan_s']-6191.036693316157)<1e-8
assert abs(s['total_energy_kwh']-69.06794691222336)<1e-9
tr={r['task']:r for r in rows('q4_transport_tasks.csv')}
rr={r['task']:r for r in rows('q3_relay_tasks.csv')}
for r in s['transport']['sorties']:
    a=tr[r['sortie_id']]
    for key,field in [('start_s','start_s'),('return_s','return_s')]:assert abs(r[key]-float(a[field]))<1e-8
    assert r['route']['stop_ids']==a['services'].split(',')
for r in s['relay_sorties']:
    a=rr[r['sortie_id']]
    for key in ['start_s','return_s','service_start_s','service_end_s']:assert abs(r[key]-float(a[key]))<1e-8

trace=[dict(r) for r in s['communication'] if r['transport_sortie_id']=='CP-017']
assert len(trace)==91
t0=min(r['time_s'] for r in trace)
for r in trace:r['relative_takeoff_s']=r['time_s']-t0
csvout('q3_switch_trace.csv',trace)
intervals=raw['intervals'];assert len(intervals)==1287
csvout('q3_continuous_intervals.csv',intervals)
margin=np.array([r['margin_lower_db'] for r in intervals]);counts=np.histogram(margin,[0,.01,.1,1,5,10,20,np.inf])[0]
assert counts.tolist()==[8,39,92,497,345,127,179] and sum(counts)==1287
csvout('q3_margin_bins.csv',[{'lower_db':a,'upper_db':b,'count':int(n)} for a,b,n in zip([0,.01,.1,1,5,10,20],[.01,.1,1,5,10,20,'inf'],counts)])
csvout('q3_candidates.csv',[{'candidate':k,'minutes':m,'energy_kwh':e,'transport_trips':n,'relay_trips':r} for k,m,e,n,r in [
    ('Q3-C1',115.482154,70.046193,23,6),('Q3-C2',107.512278,69.906923,23,5),
    ('Q3-C3',109.240040,69.135018,22,5),('Q3-C4',103.183945,69.067947,22,5)]])

from src.io import load_scenario
from src.dem import GeoTiffDem
from src.geo import LocalProjector
from src.communication import gateway_endpoint,transport_endpoint,evaluate_bidirectional_link
scenario=load_scenario(ROOT/'dataset')
dem_path=next((ROOT/'dataset').rglob('*DEM.tif'))
dem=GeoTiffDem.from_geotiff(dem_path);origin=scenario.dispatch_center
projector=LocalProjector(origin.lon,origin.lat);gateway=gateway_endpoint(origin,scenario.communication)
nodes=[]
for n in [origin,*scenario.service_areas]:
    altitude=n.elevation_m+(30 if n.node_id!='O01' else 0)
    endpoint=transport_endpoint(n.node_id,n.lon,n.lat,altitude,scenario.communication)
    link=evaluate_bidirectional_link(endpoint,gateway,scenario.communication,dem,projector)
    nodes.append({'node':n.node_id,'lon':n.lon,'lat':n.lat,'operation_altitude_m':altitude,'direct_available':link.available})
csvout('q3_nodes.csv',nodes)
assert sum(not r['direct_available'] for r in nodes[1:])==12
grid=SRC/'q3_direct_grid.npz'
if not grid.exists():
    # A 120 m visualization lattice; classification at cell centers, DEM+30 m.
    b=np.load(SRC/'q2_route_terrain_visualization.npz')['bounds']
    lat0=np.mean([b[1],b[3]]);dx=120/(111320*np.cos(np.deg2rad(lat0)));dy=120/110574
    xs=np.arange(b[0],b[2]+dx/2,dx);ys=np.arange(b[1],b[3]+dy/2,dy)
    available=np.zeros((len(ys),len(xs)),dtype=np.uint8)
    for j,y in enumerate(ys):
        for i,x in enumerate(xs):
            e=transport_endpoint('GRID',x,y,dem.elevation_at(x,y)+30,scenario.communication)
            available[j,i]=evaluate_bidirectional_link(e,gateway,scenario.communication,dem,projector).available
        if j%20==0:print('direct lattice rows',j,'/',len(ys),flush=True)
    np.savez_compressed(grid,lon=xs,lat=ys,available=available)
notes={'selected_solution_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
       'current_q4_tasks_identical_to_selected_q3':True,'q3_id':'Q3-C4','transport_trips':22,'relay_trips':5,
       'makespan_s':s['makespan_s'],'energy_kwh':s['total_energy_kwh'],
       'trace_records':91,'intervals':1287,'margin_bins':counts.tolist(),'minimum_margin_db':float(min(margin)),
       'CP017_preparation_start_s':tr['CP-017']['start_s'],'CP017_takeoff_s':t0,
       'grid_step_m':120,'grid_test_height_agl_m':30,'dem_sha256':hashlib.sha256(dem_path.read_bytes()).hexdigest()}
(SRC/'q3_plot_evidence.json').write_text(json.dumps(notes,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(notes,ensure_ascii=False))
