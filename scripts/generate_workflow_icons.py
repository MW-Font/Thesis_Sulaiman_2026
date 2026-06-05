"""
Fig 4.1 / 1.1 — Forest Sensitivity Index (FSI) methodology workflow
with vector icons drawn from matplotlib primitives (no external assets).

This supersedes the plain-box workflow previously generated in fix_figures.py.
Outputs:
  Graphs/Fig4.1_methodology_workflow.png
  Graphs/Fig1.1_methodology_workflow.png
"""
import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import (FancyBboxPatch, FancyArrowPatch,
                                Rectangle, Polygon, Circle, Arc)

GRAPHS_DIR = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Graphs"
DPI = 350
os.makedirs(GRAPHS_DIR, exist_ok=True)

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman"]

# ── Vector-icon helpers ────────────────────────────────────────────
def icon_satellite(ax, cx, cy, s=1.0, fc="#2c3e50"):
    w, h = 0.18*s, 0.16*s
    ax.add_patch(Rectangle((cx - w/2, cy - h/2), w, h, fc=fc, ec=fc, zorder=11))
    pw, ph = 0.26*s, 0.08*s
    ax.add_patch(Rectangle((cx - w/2 - pw, cy - ph/2), pw, ph,
                           fc="#95a5a6", ec=fc, lw=0.6, zorder=11))
    ax.add_patch(Rectangle((cx + w/2, cy - ph/2), pw, ph,
                           fc="#95a5a6", ec=fc, lw=0.6, zorder=11))
    ax.plot([cx, cx], [cy + h/2, cy + h/2 + 0.09*s], color=fc, lw=1.2, zorder=11)
    ax.add_patch(Circle((cx, cy + h/2 + 0.10*s), 0.018*s, fc=fc, zorder=11))

def icon_satellite_sar(ax, cx, cy, s=1.0, fc="#2c3e50"):
    icon_satellite(ax, cx, cy + 0.10*s, s*0.85, fc)
    for r in (0.10, 0.15, 0.20):
        ax.add_patch(Arc((cx, cy - 0.15*s), 2*r*s, 2*r*s,
                         theta1=30, theta2=150, ec=fc, lw=1.2, zorder=11))

def icon_cloud(ax, cx, cy, s=1.0, fc="#2c3e50"):
    for dx, dy, r in [(-0.11, 0, 0.085), (-0.03, 0.06, 0.100),
                      (0.08, 0.02, 0.095), (0.14, -0.03, 0.075),
                      (0, -0.04, 0.085), (-0.08, -0.04, 0.075)]:
        ax.add_patch(Circle((cx + dx*s, cy + dy*s), r*s, fc=fc, ec=fc, zorder=11))

def icon_rain_cloud(ax, cx, cy, s=1.0, fc="#2c3e50"):
    icon_cloud(ax, cx, cy + 0.07*s, s*0.95, fc)
    for dx in (-0.08, 0, 0.08):
        ax.add_patch(Polygon([
            (cx + dx*s, cy - 0.02*s),
            (cx + (dx - 0.025)*s, cy - 0.13*s),
            (cx + (dx + 0.025)*s, cy - 0.13*s),
        ], fc=fc, ec=fc, zorder=11))

def icon_trees(ax, cx, cy, s=1.0, n=2):
    if n == 1:
        configs = [(0.0, 0.0, 1.00, "#1e5b2e")]
    else:
        configs = [(-0.09, 0.00, 1.00, "#1e5b2e"),
                   (0.10, -0.02, 0.85, "#2d7a3e")]
    for ox, oy, sc, col in configs:
        ax.add_patch(Polygon([
            (cx + ox*s,              cy + 0.18*sc*s),
            (cx + (ox - 0.10*sc)*s,  cy - 0.04*s),
            (cx + (ox + 0.10*sc)*s,  cy - 0.04*s),
        ], fc=col, ec=col, zorder=11))
        ax.add_patch(Rectangle((cx + (ox - 0.022)*s, cy - 0.13*s),
                                0.044*s, 0.09*s,
                                fc="#5c3a1e", ec="#5c3a1e", zorder=11))

def icon_tree_in_grid(ax, cx, cy, s=1.0, fc="#2c3e50"):
    gw, gh = 0.36*s, 0.30*s
    for i in range(5):
        x = cx - gw/2 + i*(gw/4)
        ax.plot([x, x], [cy - gh/2, cy + gh/2], color=fc, lw=0.7, alpha=0.5, zorder=10)
    for j in range(4):
        y = cy - gh/2 + j*(gh/3)
        ax.plot([cx - gw/2, cx + gw/2], [y, y], color=fc, lw=0.7, alpha=0.5, zorder=10)
    icon_trees(ax, cx, cy, s*0.9, n=1)

def icon_cloud_crossed(ax, cx, cy, s=1.0, fc="#2c3e50"):
    icon_cloud(ax, cx, cy, s*0.9, fc)
    ax.plot([cx - 0.18*s, cx + 0.18*s], [cy - 0.15*s, cy + 0.15*s],
            color="#e74c3c", lw=2.8, zorder=12, solid_capstyle="round")

def icon_waveform(ax, cx, cy, s=1.0, fc="#2c3e50"):
    xs = np.linspace(cx - 0.22*s, cx + 0.22*s, 80)
    ys = cy + 0.09*s * np.sin((xs - cx) / (0.22*s) * 2.3*np.pi)
    ax.plot(xs, ys, color=fc, lw=1.8, zorder=11)
    ax.plot([cx - 0.24*s, cx + 0.24*s], [cy, cy],
            color=fc, lw=0.7, alpha=0.35, zorder=10)

def icon_grid(ax, cx, cy, s=1.0, fc="#2c3e50"):
    gw, gh = 0.36*s, 0.26*s
    for i in range(5):
        x = cx - gw/2 + i*(gw/4)
        ax.plot([x, x], [cy - gh/2, cy + gh/2], color=fc, lw=1.0, zorder=10)
    for j in range(4):
        y = cy - gh/2 + j*(gh/3)
        ax.plot([cx - gw/2, cx + gw/2], [y, y], color=fc, lw=1.0, zorder=10)
    ax.add_patch(Rectangle((cx - gw/2 + gw/4, cy - gh/2 + gh/3),
                            gw/4, gh/3, fc=fc, alpha=0.25, zorder=11))
    ax.annotate("", xy=(cx + gw/4, cy), xytext=(cx - gw/4, cy),
                arrowprops=dict(arrowstyle="->", color="#e74c3c", lw=1.4),
                zorder=12)

def icon_clip(ax, cx, cy, s=1.0, fc="#2c3e50"):
    pts = [(cx - 0.20*s, cy + 0.04*s), (cx - 0.08*s, cy + 0.15*s),
           (cx + 0.14*s, cy + 0.10*s), (cx + 0.19*s, cy - 0.03*s),
           (cx + 0.08*s, cy - 0.16*s), (cx - 0.12*s, cy - 0.11*s)]
    ax.add_patch(Polygon(pts, fc="#74b9ff", ec=fc, lw=1.2, alpha=0.7, zorder=11))
    ax.add_patch(Rectangle((cx - 0.22*s, cy - 0.20*s), 0.45*s, 0.40*s,
                            fc="none", ec=fc, lw=1.0, ls="--", zorder=12))

def icon_trend(ax, cx, cy, s=1.0, fc="#2c3e50"):
    ax.plot([cx - 0.24*s, cx + 0.24*s], [cy - 0.17*s, cy - 0.17*s],
            color=fc, lw=0.8, zorder=10)
    ax.plot([cx - 0.24*s, cx - 0.24*s], [cy - 0.17*s, cy + 0.17*s],
            color=fc, lw=0.8, zorder=10)
    xs = np.array([cx - 0.20*s, cx - 0.09*s, cx + 0.02*s,
                   cx + 0.11*s, cx + 0.20*s])
    ys = np.array([cy - 0.11*s, cy - 0.04*s, cy - 0.06*s,
                   cy + 0.04*s, cy + 0.13*s])
    ax.plot(xs, ys, color="#e74c3c", lw=2.0, zorder=11)
    for x, y in zip(xs, ys):
        ax.add_patch(Circle((x, y), 0.018*s, fc="#e74c3c", ec="#e74c3c", zorder=12))

def icon_sample(ax, cx, cy, s=1.0, fc="#2c3e50"):
    groups = {
        "#e74c3c": [(-0.17, 0.08), (-0.12, 0.13), (-0.18, 0.14), (-0.10, 0.05)],
        "#f39c12": [(0.03, 0.08),  (-0.03, 0.14), (0.08, 0.13),  (-0.01, 0.04)],
        "#2ecc71": [(-0.15, -0.10),(-0.05, -0.13),(-0.10, -0.05),(-0.02, -0.07)],
        "#3498db": [(0.10, -0.09), (0.17, -0.13), (0.13, -0.04), (0.05, -0.13)],
    }
    for col, pts in groups.items():
        for dx, dy in pts:
            ax.add_patch(Circle((cx + dx*s, cy + dy*s), 0.019*s,
                                 fc=col, ec=col, zorder=11))
    ax.add_patch(Rectangle((cx - 0.22*s, cy - 0.18*s), 0.42*s, 0.36*s,
                            fc="none", ec=fc, lw=1.0, ls="--", zorder=10))

def icon_rf(ax, cx, cy, s=1.0):
    for ox, sc, col in [(-0.14, 1.00, "#1e5b2e"), (0.00, 0.90, "#2d7a3e"),
                        (0.14, 1.00, "#1e5b2e")]:
        ax.add_patch(Polygon([
            (cx + ox*s,              cy + 0.20*sc*s),
            (cx + (ox - 0.09*sc)*s,  cy - 0.02*s),
            (cx + (ox + 0.09*sc)*s,  cy - 0.02*s),
        ], fc=col, ec=col, zorder=11))
        ax.add_patch(Rectangle((cx + (ox - 0.018)*s, cy - 0.12*s),
                                0.036*s, 0.10*s,
                                fc="#5c3a1e", ec="#5c3a1e", zorder=11))

def icon_kmeans(ax, cx, cy, s=1.0):
    clusters = [((-0.15, 0.10), "#e74c3c"), ((0.13, 0.10), "#f39c12"),
                ((-0.13, -0.10), "#2ecc71"), ((0.14, -0.10), "#3498db")]
    offs = [(-0.04, 0.02), (0.04, 0.03), (-0.01, -0.04),
            (0.03, -0.01), (0.05, 0.04)]
    for (bx, by), col in clusters:
        for dx, dy in offs:
            ax.add_patch(Circle((cx + (bx + dx)*s, cy + (by + dy)*s),
                                 0.020*s, fc=col, ec=col, alpha=0.7, zorder=11))
        ax.add_patch(Polygon([
            (cx + bx*s,              cy + (by + 0.06)*s),
            (cx + (bx - 0.032)*s,    cy + (by - 0.008)*s),
            (cx + (bx + 0.032)*s,    cy + (by - 0.008)*s),
        ], fc="white", ec="black", lw=1.0, zorder=12))

def icon_overlay(ax, cx, cy, s=1.0, fc="#2c3e50"):
    for i, col in enumerate(["#ff7675", "#fdcb6e", "#74b9ff"]):
        dy = -0.11*s + i*0.09*s
        pts = [(cx - 0.18*s, cy + dy),
               (cx + 0.05*s, cy + dy + 0.05*s),
               (cx + 0.18*s, cy + dy + 0.02*s),
               (cx - 0.05*s, cy + dy - 0.03*s)]
        ax.add_patch(Polygon(pts, fc=col, ec=fc, lw=1.0, zorder=11 + i))

def icon_shield(ax, cx, cy, s=1.0):
    pts = [(cx - 0.16*s, cy + 0.18*s), (cx + 0.16*s, cy + 0.18*s),
           (cx + 0.16*s, cy - 0.02*s), (cx, cy - 0.22*s),
           (cx - 0.16*s, cy - 0.02*s)]
    ax.add_patch(Polygon(pts, fc="#f1c40f", ec="#2c3e50", lw=1.5, zorder=11))
    star = []
    for i in range(10):
        ang = np.pi/2 - i*np.pi/5
        r = 0.085*s if i % 2 == 0 else 0.040*s
        star.append((cx + r*np.cos(ang), cy + 0.04*s + r*np.sin(ang)))
    ax.add_patch(Polygon(star, fc="white", ec="#2c3e50", lw=0.8, zorder=12))

# ── Layout helpers ─────────────────────────────────────────────────
def add_icon_card(ax, x, y, w, h, icon_fn, title, subtitle, color,
                  title_size=15, icon_scale=1.00):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04",
                         facecolor=color, edgecolor="#2c3e50", linewidth=1.3)
    ax.add_patch(box)
    icon_fn(ax, x + w/2, y + h - 0.50, s=icon_scale)
    ax.text(x + w/2, y + h - 1.10, title, ha="center", va="top",
            fontsize=title_size, fontweight="bold", color="#1a1a1a")
    if subtitle:
        ax.text(x + w/2, y + h - 1.48, subtitle, ha="center", va="top",
                fontsize=14, color="#1a1a1a")

def add_section_header(ax, x, y, w, h, label):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04",
                         facecolor="#dfe8f3", edgecolor="#2c3e50", linewidth=1.0)
    ax.add_patch(box)
    ax.text(x + w/2, y + h/2, label, ha="center", va="center",
            fontsize=16, fontweight="bold", color="#1a365d")

def add_arrow(ax, x1, y1, x2, y2, color="#2c3e50"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                  color=color, lw=2.0, mutation_scale=18,
                                  connectionstyle="arc3"))

# ── Figure canvas ──────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(17, 19), dpi=DPI)
fig.patch.set_facecolor("white")
ax.set_xlim(0, 17)
ax.axis("off")

ax.text(8.5, 21.0, "Forest Sensitivity Index (FSI) — Methodology Workflow",
        ha="center", fontsize=20, fontweight="bold", color="#1a365d")

# ── DATA SOURCES ───────────────────────────────────────────────────
sec1_y = 19.4
add_section_header(ax, 0.5, sec1_y, 16, 0.7, "DATA SOURCES")

src_y, src_h, src_w, src_gap = 16.6, 2.3, 3.00, 0.30
src_total = 5 * src_w + 4 * src_gap
src_x0 = (17 - src_total) / 2

sources = [
    (icon_satellite,     "Sentinel-2",     "Optical, 10 m",  "#fff3d0"),
    (icon_satellite_sar, "Sentinel-1",     "SAR, 10 m",      "#ffe0ec"),
    (icon_cloud,         "ERA5-Land",      "Temp, SM, ET",   "#d6e9ff"),
    (icon_rain_cloud,    "CHIRPS",         "Precipitation",  "#d4f5f0"),
    (icon_tree_in_grid,  "ESA WorldCover", "Forest Mask",    "#e6e0ff"),
]
src_centers = []
for i, (ic, t, st, col) in enumerate(sources):
    x = src_x0 + i * (src_w + src_gap)
    add_icon_card(ax, x, src_y, src_w, src_h, ic, t, st, col)
    src_centers.append(x + src_w/2)

# ── PREPROCESSING ──────────────────────────────────────────────────
sec2_y = 15.0
add_section_header(ax, 0.5, sec2_y, 16, 0.7, "PREPROCESSING")

proc_y, proc_h = 12.2, 2.3
procs = [
    (icon_cloud_crossed, "Cloud Masking",        "+ NDVI, NDMI, EVI",  "#fff3d0"),
    (icon_waveform,      "dB → Linear Power", "+ RVI calculation",  "#ffe0ec"),
    (icon_grid,          "Bilinear Resampling",  "to 10 m grid",       "#d6e9ff"),
    (icon_clip,          "Sum / Clip",           "to ROI",             "#d4f5f0"),
    (lambda ax, cx, cy, s=1.0: icon_trees(ax, cx, cy, s, n=1),
                         "Class 10",             "Tree cover",          "#e6e0ff"),
]
proc_centers = []
for i, (ic, t, st, col) in enumerate(procs):
    x = src_x0 + i * (src_w + src_gap)
    add_icon_card(ax, x, proc_y, src_w, proc_h, ic, t, st, col)
    proc_centers.append(x + src_w/2)

for cx in src_centers:
    add_arrow(ax, cx, src_y, cx, proc_y + proc_h)

# ── TREND ANALYSIS ─────────────────────────────────────────────────
sec3_y = 10.6
add_section_header(ax, 0.5, sec3_y, 16,
                   0.7, "TEMPORAL COMPOSITING & TREND ANALYSIS")

trend_y, trend_h = 8.4, 1.9
trend_x, trend_w = 3.3, 10.4
box = FancyBboxPatch((trend_x, trend_y), trend_w, trend_h,
                     boxstyle="round,pad=0.04",
                     facecolor="#cdf5e2", edgecolor="#2c3e50", linewidth=1.3)
ax.add_patch(box)
icon_trend(ax, trend_x + 1.0, trend_y + trend_h/2, s=1.4)
ax.text(trend_x + 2.25, trend_y + trend_h - 0.50,
        "Linear Trend Analysis (ee.Reducer.linearFit)",
        ha="left", va="top", fontsize=17, fontweight="bold", color="#1a1a1a")
ax.text(trend_x + 2.25, trend_y + trend_h - 1.00,
        "Post-monsoon composites: 2019, 2021, 2023, 2025",
        ha="left", va="top", fontsize=15, color="#1a1a1a")
trend_top = trend_y + trend_h
trend_center = trend_x + trend_w/2

for cx in proc_centers:
    tx = max(trend_x + 0.3, min(trend_x + trend_w - 0.3, cx))
    add_arrow(ax, cx, proc_y, tx, trend_top)

# ── STRATIFIED SAMPLING ────────────────────────────────────────────
sec4_y = 7.0
add_section_header(ax, 0.5, sec4_y, 16, 0.7, "STRATIFIED SAMPLING")

samp_y, samp_h = 4.8, 1.9
samp_x, samp_w = 5.5, 6.0
box = FancyBboxPatch((samp_x, samp_y), samp_w, samp_h,
                     boxstyle="round,pad=0.04",
                     facecolor="#ffd8c9", edgecolor="#2c3e50", linewidth=1.3)
ax.add_patch(box)
icon_sample(ax, samp_x + 1.1, samp_y + samp_h/2, s=1.4)
ax.text(samp_x + 2.4, samp_y + samp_h - 0.50,
        "Stratified Sampling",
        ha="left", va="top", fontsize=17, fontweight="bold", color="#1a1a1a")
ax.text(samp_x + 2.4, samp_y + samp_h - 1.00,
        "5,000 pixels, seed = 42",
        ha="left", va="top", fontsize=15, color="#1a1a1a")
samp_center = samp_x + samp_w/2
add_arrow(ax, trend_center, trend_y, samp_center, samp_y + samp_h)

# ── MACHINE LEARNING & OVERLAY ─────────────────────────────────────
sec5_y = 3.4
add_section_header(ax, 0.5, sec5_y, 16,
                   0.7, "MACHINE LEARNING & WEIGHTED OVERLAY")

ml_y, ml_h = 0.4, 2.6
ml_defs = [
    (icon_rf,      "Random Forest Regressor",
                   "R² = 0.888  |  OOB = 0.165\nLeakage-free features",
                   "#ffd2d1"),
    (icon_kmeans,  "K-Means Clustering",
                   "5 clusters  |  Silhouette = 0.39",
                   "#ffe8b8"),
    (icon_overlay, "Weighted Overlay (FSI)",
                   "w_temp = 0.264\nw_soil = 0.256",
                   "#d8cffd"),
]
ml_w, ml_gap = 4.8, 0.45
ml_total = 3 * ml_w + 2 * ml_gap
ml_x0 = (17 - ml_total) / 2
ml_centers = []
for i, (ic, t, st, col) in enumerate(ml_defs):
    x = ml_x0 + i * (ml_w + ml_gap)
    box = FancyBboxPatch((x, ml_y), ml_w, ml_h, boxstyle="round,pad=0.04",
                         facecolor=col, edgecolor="#2c3e50", linewidth=1.3)
    ax.add_patch(box)
    ic(ax, x + ml_w/2, ml_y + ml_h - 0.60, s=1.25)
    ax.text(x + ml_w/2, ml_y + ml_h - 1.40, t, ha="center", va="top",
            fontsize=16, fontweight="bold", color="#1a1a1a")
    ax.text(x + ml_w/2, ml_y + ml_h - 1.90, st, ha="center", va="top",
            fontsize=15, color="#1a1a1a")
    ml_centers.append(x + ml_w/2)

for cx in ml_centers:
    add_arrow(ax, samp_center, samp_y, cx, ml_y + ml_h)

# ── FINAL OUTPUT ───────────────────────────────────────────────────
final_y, final_h = -1.8, 1.6
final_x, final_w = 2.0, 13.0
box = FancyBboxPatch((final_x, final_y), final_w, final_h,
                     boxstyle="round,pad=0.04",
                     facecolor="#2d3436", edgecolor="#1a1a1a", linewidth=1.5)
ax.add_patch(box)
icon_shield(ax, final_x + 1.0, final_y + final_h/2, s=1.35)
ax.text(final_x + 2.2, final_y + final_h - 0.42,
        "Forest Sensitivity Index (FSI)",
        ha="left", va="top", fontsize=18, fontweight="bold", color="white")
ax.text(final_x + 2.2, final_y + final_h - 0.95,
        "5-Tier Classification  +  Binary Sensitivity Map",
        ha="left", va="top", fontsize=16, color="#f0f0f0")
final_top = final_y + final_h
for cx in ml_centers:
    add_arrow(ax, cx, ml_y, cx, final_top)

ax.set_ylim(final_y - 0.7, 22)

plt.savefig(os.path.join(GRAPHS_DIR, "Fig4.1_methodology_workflow.png"),
            dpi=DPI, bbox_inches="tight", facecolor="white")
plt.savefig(os.path.join(GRAPHS_DIR, "Fig1.1_methodology_workflow.png"),
            dpi=DPI, bbox_inches="tight", facecolor="white")
plt.close()
print("Saved Fig4.1 and Fig1.1 methodology workflow (icon version)")
