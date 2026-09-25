"""Render the paper's Q4 map from frozen partitions and the supplied DEM."""
from pathlib import Path
import json
import sys
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import rasterio
from rasterio.enums import Resampling

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.io import load_scenario

plt.rcParams.update({'font.family': 'Microsoft YaHei', 'font.size': 8.5,
                     'axes.unicode_minus': False, 'pdf.fonttype': 42})
scenario = load_scenario(ROOT / 'dataset')
nodes = {n.node_id: n for n in scenario.service_areas}
o = scenario.dispatch_center
summary = json.loads((ROOT / 'outputs/task4_R4_R2/summary.json').read_text(encoding='utf8'))
with rasterio.open(next((ROOT / 'dataset').rglob('*.tif'))) as dem:
    terrain = dem.read(1, out_shape=(900, 900), resampling=Resampling.bilinear, masked=True)
    bounds = dem.bounds
fig, axes = plt.subplots(1, 2, figsize=(7.3, 3.65), constrained_layout=True)
colors = ['#315f79', '#aa6039', '#426e54']
markers = ['o', 's', '^']
xlim = (min(n.lon for n in nodes.values())-.006, max(n.lon for n in nodes.values())+.008)
ylim = (min(n.lat for n in nodes.values())-.007, max(n.lat for n in nodes.values())+.011)
for ax, k, letter in zip(axes, (2, 3), ('a', 'b')):
    ax.imshow(terrain, extent=(bounds.left, bounds.right, bounds.bottom, bounds.top),
              origin='upper', cmap='Greys', alpha=.24, zorder=0)
    plan = summary['scenarios']['R4']['plans'][f'R4_{k}_fixed_ids_recommended']
    for i, group in enumerate(plan['groups']):
        pts = [nodes[s] for s in group['service_ids']]
        ax.scatter([n.lon for n in pts], [n.lat for n in pts], s=23,
                   marker=markers[i], c=colors[i], edgecolors='white', linewidths=.4,
                   label=f'G{i+1}', zorder=3)
        for n in pts:
            # Inward labels prevent edge clipping; full IDs match the text.
            dx = -4 if n.lon > (xlim[0]+xlim[1])/2 else 4
            dy = 4
            if n.node_id == 'S008': dx, dy = -4, -11
            if n.node_id == 'S011': dx = -4
            if n.node_id == 'S004': dx = 4
            ax.annotate(n.node_id, (n.lon, n.lat), xytext=(dx, dy), textcoords='offset points',
                        fontsize=8, ha='right' if dx < 0 else 'left', zorder=4)
    ax.scatter(o.lon, o.lat, c='black', marker='*', s=45, zorder=4)
    ax.annotate('O01', (o.lon, o.lat), xytext=(5, -8), textcoords='offset points', fontsize=8)
    ax.set(xlim=xlim, ylim=ylim, xlabel='经度 / °E', ylabel='纬度 / °N', title=f'({letter}) R4 {k}组方案')
    ax.set_aspect(1 / math.cos(math.radians(o.lat)))
    ax.tick_params(labelsize=8)
    ax.legend(loc='upper left', ncol=k, frameon=True, fontsize=8,
              handletextpad=.2, columnspacing=.6, borderpad=.2)
    ax.annotate('N', xy=(.93, .87), xytext=(.93, .72), xycoords='axes fraction',
                ha='center', arrowprops={'arrowstyle': '->', 'lw': .8}, fontsize=8)
    x, y = xlim[0]+.009, ylim[0]+.005
    dx = 2 / (111.32 * math.cos(math.radians(o.lat)))
    ax.plot([x, x+dx], [y, y], color='black', lw=1.5)
    ax.text(x+dx/2, y+.001, '2 km', ha='center', va='bottom', fontsize=8)
dest = ROOT / 'paper/figures/q4_partitions'
fig.savefig(dest.with_suffix('.pdf'))
fig.savefig(dest.with_suffix('.png'), dpi=220)
