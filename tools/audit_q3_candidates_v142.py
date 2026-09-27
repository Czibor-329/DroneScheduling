"""Read-only audit of archived C5 candidates; no optimization is rerun."""
from pathlib import Path
import sys, json
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'scripts')]
from audit_rerun_q3 import context
from src.task3_cpsat import terrain_candidates
from src.relay import relay_mission_metric

def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))

scenario, net = context()
base = read('outputs/q3_97_search/spatial/sites.json')
local = read('outputs/q3_97_search/local_sites/sites.json')
changes = read('outputs/q3_97_search/local_sites/site_changes.json')
seed = read('outputs/task3_teammate_103/best.json')['solution']['relay_sorties']
key = lambda s: (round(s['lon'], 10), round(s['lat'], 10), round(s['altitude_m'], 5))
base_xy = {(round(s['lon'], 10), round(s['lat'], 10)) for s in base}
offsets = {(round(r['site']['lon']+dx,10),round(r['site']['lat']+dy,10))
           for r in seed for dx in (-.004,-.002,0,.002,.004)
           for dy in (-.004,-.002,0,.002,.004)}
coarse = terrain_candidates(scenario, net)
dense = terrain_candidates(scenario, net, grid_step_deg=.003)
coarse_xy = {(round(s.lon,10),round(s.lat,10)) for s in coarse}
dense_xy = {(round(s.lon,10),round(s.lat,10)) for s in dense}
centers = [c['old_site'] for c in changes if c['mission'] in ('JF-R002','JF-R003','JF-R005')]
coords = set()
for s in centers:
    for dx in range(-16,17):
        for dy in range(-16,17):
            row,col = net.dem._row_col(s['lon']+dx*.0005,s['lat']+dy*.0005)
            coords.add((net.dem.tie_lon+col*net.dem.pixel_width_deg,
                        net.dem.tie_lat-row*net.dem.pixel_height_deg))
counts = Counter(key(s) for s in local)
energies = [relay_mission_metric(scenario.relay_types[0],scenario.dispatch_center,
             s['lon'],s['lat'],s['altitude_m'],0,net.dem,net.projector).reserve_feasible for s in local]
report = dict(base_records=len(base), local_added=len(local)-len(base),
    total_records=len(local), unique_combinations=len(counts),
    duplicate_records=len(local)-len(counts),
    duplicate_groups=sum(n>1 for n in counts.values()),
    base_prefix_matches=local[:len(base)]==base,
    outside_coarse_and_offsets=len(base_xy-coarse_xy-offsets),
    outside_dense_coarse_and_offsets=len(base_xy-dense_xy-coarse_xy-offsets),
    local_centers=centers, local_xy_after_snap=len(coords),
    local_raw_height_combinations=len(coords)*3,
    backhaul_rejected_local=len(coords)*3-(len(local)-len(base)),
    energy_accepted=sum(energies), energy_rejected=len(local)-sum(energies),
    backhaul_nonnegative=all(s['backhaul_margin_db']>=0 for s in local),
    unique_base=len({key(s) for s in base}),
    local_xy_match=all((round(s['lon'],10),round(s['lat'],10)) in
        {(round(x,10),round(y,10)) for x,y in coords} for s in local[len(base):]))
out=ROOT/'paper/revisions/v1.42_candidate_audit.json'
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
