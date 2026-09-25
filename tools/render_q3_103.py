"""Render the Q3-103 route and schedule figures from the archived solution."""

from __future__ import annotations

import json
from pathlib import Path
import re

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np
import openpyxl
from scipy.io import loadmat


ROOT = Path(__file__).resolve().parents[2]
PAPER = ROOT / "paper"
SOURCE = ROOT / "outputs/task3_teammate_103/best.json"
DEM = next((ROOT / "dataset").rglob("*DEM.mat"))
SITES = next((ROOT / "dataset").rglob("*调度中心与服务区.xlsx"))
OUT = PAPER / "figures"

plt.rcParams.update({
    "font.family": "Microsoft YaHei",
    "axes.unicode_minus": False,
    "font.size": 8.5,
    "pdf.fonttype": 42,
})

solution = json.loads(SOURCE.read_text(encoding="utf-8"))["solution"]
transport = solution["transport"]["sorties"]
relays = solution["relay_sorties"]
book = openpyxl.load_workbook(SITES, read_only=True, data_only=True)
nodes = {}
for row in book.active.values:
    if isinstance(row[0], str) and re.fullmatch(r"(?:O01|S\d{3})", row[0]):
        nodes[row[0]] = (float(row[2]), float(row[3]))
assert len(nodes) == 16 and len(transport) == 22 and len(relays) == 5

colors = {"A": "#3e658f", "B": "#538b72", "C": "#be805e"}

# Figure 1: actual Q3-103 routes and selected stations on the grayscale DEM.
terrain = loadmat(DEM)
z = terrain["dem"]
lon = terrain["longitude"].ravel()
lat = terrain["latitude"].ravel()
fig, ax = plt.subplots(figsize=(9.1, 6.8), constrained_layout=True)
ax.imshow(
    np.ma.masked_invalid(z),
    extent=(lon.min(), lon.max(), lat.min(), lat.max()),
    origin="upper" if lat[0] > lat[-1] else "lower",
    cmap="Greys",
    vmin=np.nanpercentile(z, 4),
    vmax=np.nanpercentile(z, 98),
    interpolation="bilinear",
    alpha=0.75,
    zorder=0,
)
for item in transport:
    points = [nodes["O01"]] + [nodes[x] for x in item["route"]["stop_ids"]] + [nodes["O01"]]
    ax.plot(*zip(*points), color=colors[item["drone_type_id"]], lw=1.0, alpha=0.64, zorder=2)
for node_id, (x, y) in nodes.items():
    if node_id == "O01":
        ax.scatter(x, y, marker="*", s=130, color="#151a20", zorder=5)
        ax.annotate("O01", (x, y), xytext=(5, -13), textcoords="offset points", weight="bold")
    else:
        ax.scatter(x, y, s=16, color="#182029", zorder=4)
        ax.annotate(node_id.replace("S00", "S0").replace("S0", "S", 1), (x, y),
                    xytext=(4, 4), textcoords="offset points", fontsize=7,
                    bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.72, "pad": 0.4})
for item in relays:
    site = item["site"]
    x, y = site["lon"], site["lat"]
    ax.scatter(x, y, marker="^", s=75, facecolor="#a64c3d", edgecolor="black", lw=0.6, zorder=7)
    ax.annotate(site["site_id"], (x, y), xytext=(5, -10), textcoords="offset points",
                color="#7a3027", fontsize=7.2, weight="bold",
                bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.85, "pad": 0.6})
ax.set_xlim(109.155, 109.294)
ax.set_ylim(22.998, 23.091)
ax.set_xlabel("经度 / °E")
ax.set_ylabel("纬度 / °N")
ax.legend(handles=[Line2D([0], [0], color=colors[k], lw=2, label=f"{k}型航线") for k in colors]
          + [Line2D([0], [0], marker="^", color="none", markerfacecolor="#a64c3d",
                    markeredgecolor="black", markersize=7, label="中继悬停点")],
          loc="upper left", ncol=2, framealpha=0.92, fontsize=7.7)
ax.grid(color="white", lw=0.3, alpha=0.5)
fig.savefig(OUT / "q3_routes.pdf")
fig.savefig(OUT / "q3_routes.png", dpi=180)
plt.close(fig)

# Figure 2: entity-level machine occupancy, with relay service marked inside occupancy.
machines = sorted({x["drone_id"] for x in transport}) + sorted({x["relay_id"] for x in relays})
fig, ax = plt.subplots(figsize=(9.1, 5.5), constrained_layout=True)
for item in transport:
    y = machines.index(item["drone_id"])
    left, width = item["start_s"] / 60, (item["return_s"] - item["start_s"]) / 60
    ax.barh(y, width, left=left, height=0.66, color=colors[item["drone_type_id"]],
            edgecolor="white", lw=0.6)
    if width >= 11:
        ax.text(left + width / 2, y, item["sortie_id"].replace("CP-", ""),
                ha="center", va="center", color="white", fontsize=6.7, weight="bold")
for item in relays:
    y = machines.index(item["relay_id"])
    left, right = item["start_s"] / 60, item["return_s"] / 60
    ax.barh(y, right - left, left=left, height=0.66, color="#b8bec7", edgecolor="white", lw=0.6)
    ax.barh(y, (item["service_end_s"] - item["service_start_s"]) / 60,
            left=item["service_start_s"] / 60, height=0.66, color="#685477")
    ax.text((left + right) / 2, y, item["sortie_id"].replace("JF-R", "R"),
            ha="center", va="center", color="white", fontsize=6.7, weight="bold")
ax.axvline(solution["makespan_s"] / 60, color="#a64532", ls="--", lw=1)
ax.set_yticks(range(len(machines)), machines)
ax.invert_yaxis()
ax.set_xlim(0, 108)
ax.set_xticks(range(0, 109, 10))
ax.set_xlabel("自任务准备开始的时间 / min")
ax.set_ylabel("实体机")
ax.grid(axis="x", color="#d9dde2", lw=0.5)
ax.set_axisbelow(True)
ax.legend(handles=[Patch(facecolor=colors[k], label=f"{k}型运输") for k in colors]
          + [Patch(facecolor="#b8bec7", label="中继任务占用"),
             Patch(facecolor="#685477", label="中继正式服务"),
             Line2D([0], [0], color="#a64532", ls="--", lw=1, label="联合完工")],
          loc="upper center", bbox_to_anchor=(0.5, 1.16), ncol=3, fontsize=7.4, frameon=False)
fig.savefig(OUT / "q3_schedule.pdf")
fig.savefig(OUT / "q3_schedule.png", dpi=180)
plt.close(fig)

print(f"Rendered Q3-103 figures from {SOURCE}")
