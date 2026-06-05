"""
Regenerate Figure 3.1 (study area map - fixed panel b cartography),
Figure 3.2 (DEM with hillshade - fixed cartography),
and Figure 4.1/1.1 (methodology workflow - fixed arrows + text).
"""
import os
import gc
import sys
import subprocess
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.colors import LightSource
import matplotlib.ticker as mticker
import rasterio

try:
    import contextily as ctx
    HAS_BASEMAP = True
except ImportError:
    HAS_BASEMAP = False

DEM_PATH = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Claude\Sulaiman_DEM_10m.tif"

GRAPHS_DIR = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Graphs"
DPI = 350


# ═══════════════════════════════════════════════════════════════════
# FIGURE 3.1 — STUDY AREA LOCATION MAP (fixed panel b)
# ═══════════════════════════════════════════════════════════════════
print("Figure 3.1: rebuilding with proper cartographic style on panel (b)...")

# Pakistan outline (same approximation as before)
pakistan_outline = [
    (60.88, 25.16), (61.87, 26.24), (62.35, 26.54), (62.76, 26.82),
    (63.23, 26.86), (63.94, 27.33), (64.48, 28.27), (65.05, 28.59),
    (65.44, 28.64), (66.40, 29.33), (66.35, 29.49), (66.56, 30.02),
    (66.25, 30.72), (66.72, 31.21), (66.93, 31.31), (67.03, 31.69),
    (67.68, 31.30), (68.39, 31.94), (68.79, 31.62), (69.26, 31.70),
    (69.32, 32.27), (69.69, 33.11), (70.32, 33.35), (70.87, 33.99),
    (71.16, 34.35), (71.12, 34.73), (71.63, 35.15), (71.54, 35.71),
    (71.26, 36.07), (71.85, 36.50), (72.92, 36.72), (73.95, 36.87),
    (74.92, 37.04), (75.16, 37.13), (75.47, 37.01), (75.88, 36.67),
    (76.04, 35.83), (75.76, 34.60), (75.26, 34.31), (74.40, 34.03),
    (73.78, 33.22), (74.17, 32.74), (74.17, 32.49), (75.26, 32.30),
    (74.40, 31.70), (74.04, 30.98), (73.90, 30.26), (73.34, 30.07),
    (72.83, 29.02), (72.40, 28.79), (71.78, 28.04), (70.76, 27.91),
    (69.52, 26.93), (70.17, 26.49), (69.60, 26.11), (68.84, 26.31),
    (68.24, 25.60), (67.80, 24.72), (67.15, 24.76), (66.37, 25.43),
    (65.54, 25.06), (64.52, 24.93), (62.80, 25.13), (61.65, 25.11),
    (60.88, 25.16),
]

fig = plt.figure(figsize=(15, 9), dpi=DPI)
gs = fig.add_gridspec(1, 2, width_ratios=[1.1, 1.5], wspace=0.18)

# Shared DMS lat/lon formatters
def fmt_lon(x, pos):
    d = abs(x); deg = int(d); mi = int(round((d - deg) * 60))
    return f"{deg}°{mi:02d}'{'E' if x >= 0 else 'W'}"
def fmt_lat(y, pos):
    d = abs(y); deg = int(d); mi = int(round((d - deg) * 60))
    return f"{deg}°{mi:02d}'{'N' if y >= 0 else 'S'}"

# ── Panel (a) — Pakistan overview ──────────────────────────────────
ax1 = fig.add_subplot(gs[0])
ax1.set_xlim(59, 78)
ax1.set_ylim(23, 38)
ax1.set_aspect("equal")

# Esri WorldImagery satellite basemap behind the polygons
try:
    import contextily as ctx
    ctx.add_basemap(ax1, crs="EPSG:4326",
                    source=ctx.providers.Esri.WorldImagery,
                    alpha=0.55, zorder=0, attribution=False)
except Exception as e:
    print(f"  basemap fetch failed for panel (a): {e}")

# GADM Pakistan ADM1 (provincial boundaries)
import geopandas as gpd
provinces_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "gadm41_PAK_1.shp")
if os.path.exists(provinces_path):
    pak_provinces = gpd.read_file(provinces_path)
    # Internal provincial boundaries (thin gray)
    pak_provinces.boundary.plot(ax=ax1, color="#404040", linewidth=0.5,
                                 alpha=0.85, zorder=2)
    # Country outline (dissolved)
    pak_provinces.dissolve().boundary.plot(ax=ax1, color="black",
                                            linewidth=1.4, zorder=3)
else:
    # Fallback to hard-coded outline
    xs, ys = zip(*pakistan_outline)
    ax1.fill(xs, ys, facecolor="none", edgecolor="black", linewidth=1.4, zorder=3)

roi_rect = Rectangle((69.7, 31.4), 0.4, 0.4, linewidth=2.5,
                     edgecolor="red", facecolor="none", zorder=5)
ax1.add_patch(roi_rect)
ax1.annotate("Study Area\n(Sulaiman Range)", xy=(69.9, 31.6), xytext=(66.5, 33.8),
             arrowprops=dict(arrowstyle="->", color="red", lw=1.5),
             fontsize=10, fontweight="bold", color="red",
             bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor="red"))

cities = [("Islamabad", 73.09, 33.72), ("Lahore", 74.35, 31.55),
          ("Karachi", 67.01, 24.86), ("Peshawar", 71.58, 34.01),
          ("Quetta", 67.00, 30.18), ("D.I. Khan", 70.90, 31.83)]
for name, lon, lat in cities:
    ax1.plot(lon, lat, "ko", markersize=5, zorder=6)
    ax1.annotate(name, xy=(lon, lat), xytext=(5, 5),
                 textcoords="offset points", fontsize=8,
                 bbox=dict(boxstyle="round,pad=0.18", facecolor="white",
                           edgecolor="none", alpha=0.75))

# No coordinate ticks or labels on panel (a)
ax1.set_xticks([])
ax1.set_yticks([])

# 500 km scale bar (bottom-left over the Arabian Sea area)
km_per_deg_a = 111.32 * np.cos(np.radians(30.5))
sb_a_x0 = 60.0
sb_a_y  = 24.4
sb_a_len_deg = 500.0 / km_per_deg_a
ticks_km_a = [0, 100, 200, 300, 400, 500]
tick_h_a = 0.20
ax1.plot([sb_a_x0, sb_a_x0 + sb_a_len_deg], [sb_a_y, sb_a_y],
         color="black", linewidth=1.5, zorder=10)
for km in ticks_km_a:
    x = sb_a_x0 + km / km_per_deg_a
    ax1.plot([x, x], [sb_a_y - tick_h_a, sb_a_y + tick_h_a],
             color="black", linewidth=1.0, zorder=10)
    ax1.text(x, sb_a_y + tick_h_a + 0.10, str(km), ha="center",
             fontsize=7, fontweight="bold", zorder=10,
             bbox=dict(boxstyle="round,pad=0.12", facecolor="white",
                       edgecolor="none", alpha=0.85))
ax1.text(sb_a_x0 + sb_a_len_deg + 0.60, sb_a_y + tick_h_a + 0.10, "Km",
         ha="left", fontsize=7, fontweight="bold", zorder=10,
         bbox=dict(boxstyle="round,pad=0.12", facecolor="white",
                   edgecolor="none", alpha=0.85))

# Title inside the map frame (top-centre)
ax1.text(0.5, 0.97,
         "(a) Location of the Study Area within Pakistan",
         transform=ax1.transAxes, fontsize=10, fontweight="bold",
         ha="center", va="top", zorder=15,
         bbox=dict(facecolor="white", edgecolor="black", linewidth=0.8,
                   boxstyle="round,pad=0.3"))
# NO gridlines
ax1.grid(False)

# ── Panel (b) — Sulaiman ROI with full cartographic elements ──────
ax2 = fig.add_subplot(gs[1])
ax2.set_facecolor("white")

ndvi_path = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Claude\Sulaiman_NDVI_2019_10m.tif"
src = rasterio.open(ndvi_path)
ndvi_data = src.read(1)[::4, ::4].astype(float)
ndvi_bounds = src.bounds
src.close()

forest_mask = (~np.isnan(ndvi_data)) & (ndvi_data > 0)
display_data = np.where(forest_mask, 1.0, np.nan)

ax2.imshow(display_data,
           extent=[ndvi_bounds.left, ndvi_bounds.right,
                   ndvi_bounds.bottom, ndvi_bounds.top],
           cmap="Greens", vmin=0, vmax=1.5, origin="upper")

pad_x = 0.02 * (ndvi_bounds.right - ndvi_bounds.left)
pad_y = 0.02 * (ndvi_bounds.top - ndvi_bounds.bottom)
ax2.set_xlim(ndvi_bounds.left - pad_x, ndvi_bounds.right + pad_x)
ax2.set_ylim(ndvi_bounds.bottom - pad_y, ndvi_bounds.top + pad_y)
ax2.set_aspect("equal")

# Red ROI border using actual raster bounds
W2 = ndvi_bounds.right - ndvi_bounds.left
H2 = ndvi_bounds.top  - ndvi_bounds.bottom
roi_rect2 = Rectangle((ndvi_bounds.left, ndvi_bounds.bottom), W2, H2,
                       linewidth=2, edgecolor="red", facecolor="none", zorder=5)
ax2.add_patch(roi_rect2)

# DMS ticks on all four sides (every 0.1°)
ax2.xaxis.set_major_locator(mticker.MultipleLocator(0.1))
ax2.yaxis.set_major_locator(mticker.MultipleLocator(0.1))
ax2.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_lon))
ax2.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_lat))
ax2.tick_params(axis="both", labelsize=8, direction="out", length=4, width=0.5,
                top=True, bottom=True, left=True, right=True,
                labeltop=True, labelbottom=True, labelleft=False, labelright=False)
# Rotated latitude labels on both sides
for yt in np.arange(31.4, 31.85, 0.1):
    label = fmt_lat(yt, None)
    ax2.annotate(label, xy=(0.0, yt), xycoords=("axes fraction", "data"),
                 xytext=(-6, 0), textcoords="offset points",
                 fontsize=8, rotation=90, ha="right", va="center",
                 annotation_clip=False)
    ax2.annotate(label, xy=(1.0, yt), xycoords=("axes fraction", "data"),
                 xytext=(6, 0), textcoords="offset points",
                 fontsize=8, rotation=90, ha="left", va="center",
                 annotation_clip=False)
ax2.grid(False)

# Spine box
for spine in ax2.spines.values():
    spine.set_linewidth(0.8)
    spine.set_color("black")

# Title inside the map frame
ax2.text(0.5, 0.97,
         "(b) Sulaiman ROI Forest Extent",
         transform=ax2.transAxes, fontsize=11, fontweight="bold",
         ha="center", va="top", zorder=15,
         bbox=dict(facecolor="white", edgecolor="black", linewidth=0.8,
                   boxstyle="round,pad=0.3"))

# Scale bar — 10 km, bottom-left
km_per_deg_b = 111.32 * np.cos(np.radians(31.6))
sb_b_x0 = ndvi_bounds.left + 0.04 * W2
sb_b_y   = ndvi_bounds.bottom + 0.06 * H2
sb_b_len = 10.0 / km_per_deg_b
tick_h_b = 0.004
ax2.plot([sb_b_x0, sb_b_x0 + sb_b_len], [sb_b_y, sb_b_y],
         color="black", linewidth=1.5, zorder=10)
for km in [0, 5, 10]:
    x = sb_b_x0 + km / km_per_deg_b
    ax2.plot([x, x], [sb_b_y - tick_h_b, sb_b_y + tick_h_b],
             color="black", linewidth=1.0, zorder=10)
    ax2.text(x, sb_b_y + tick_h_b + 0.003, str(km), ha="center",
             fontsize=7, fontweight="bold", zorder=10,
             bbox=dict(boxstyle="round,pad=0.12", facecolor="white",
                       edgecolor="none", alpha=0.85))
ax2.text(sb_b_x0 + sb_b_len + 0.010, sb_b_y + tick_h_b + 0.003, "Km",
         ha="left", fontsize=7, fontweight="bold", zorder=10,
         bbox=dict(boxstyle="round,pad=0.12", facecolor="white",
                   edgecolor="none", alpha=0.85))

# North arrow — top-right inside frame
na_b_x      = ndvi_bounds.left + 0.95 * W2
na_b_y_base = ndvi_bounds.bottom + 0.91 * H2
na_b_h      = 0.050 * H2
na_b_half_w = 0.017 * W2
ax2.add_patch(plt.Polygon(
    [[na_b_x, na_b_y_base + na_b_h],
     [na_b_x - na_b_half_w, na_b_y_base],
     [na_b_x, na_b_y_base + na_b_h * 0.2]],
    closed=True, facecolor="black", edgecolor="black", linewidth=0.6, zorder=10))
ax2.add_patch(plt.Polygon(
    [[na_b_x, na_b_y_base + na_b_h],
     [na_b_x + na_b_half_w, na_b_y_base],
     [na_b_x, na_b_y_base + na_b_h * 0.2]],
    closed=True, facecolor="white", edgecolor="black", linewidth=0.6, zorder=10))
ax2.text(na_b_x, na_b_y_base + na_b_h + 0.003, "N",
         ha="center", va="bottom", fontsize=11, fontweight="bold", zorder=10,
         bbox=dict(boxstyle="round,pad=0.12", facecolor="white",
                   edgecolor="none", alpha=0.85))

# Legend — bottom-right
legend_patch = mpatches.Patch(facecolor="#1a9850", edgecolor="black",
                               label="Forest extent")
leg = ax2.legend(handles=[legend_patch], loc="lower right",
                 title="Legend", title_fontsize=8,
                 fontsize=7, frameon=True, fancybox=False,
                 edgecolor="black", framealpha=1,
                 borderpad=0.5, labelspacing=0.4)
leg.get_frame().set_linewidth(0.8)
leg.get_frame().set_facecolor("white")

plt.savefig(os.path.join(GRAPHS_DIR, "Fig3.1_study_area_location.png"),
            dpi=DPI, bbox_inches="tight", facecolor="white")
plt.close('all')
gc.collect()
print("  Saved Fig3.1_study_area_location.png")


# ═══════════════════════════════════════════════════════════════════
# FIGURE 3.2 — DEM WITH HILLSHADE
# Run separately to avoid memory pressure from Fig 3.1:
#   python generate_dem_fig.py
# ═══════════════════════════════════════════════════════════════════
print("Figure 3.2: run 'python generate_dem_fig.py' separately (memory isolation).")


# ═══════════════════════════════════════════════════════════════════
# FIGURE 4.1 / 1.1 — METHODOLOGY WORKFLOW
# Moved to generate_workflow_icons.py (icon-based version).
# Run that script to regenerate Fig4.1 and Fig1.1.
# ═══════════════════════════════════════════════════════════════════
print("Figure 4.1 / 1.1: skipped here — use generate_workflow_icons.py")
print("\nDone.")
raise SystemExit(0)
print("Figure 4.1: rebuilding workflow with aligned arrows and full final-box text...")

fig, ax = plt.subplots(figsize=(15, 11), dpi=DPI)
fig.patch.set_facecolor("white")
ax.set_xlim(0, 15)
ax.set_ylim(-0.5, 12)
ax.axis("off")

def add_box(ax, x, y, w, h, text, color, textcolor="black", fontsize=10, bold=True):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05",
                         facecolor=color, edgecolor="black", linewidth=1.5)
    ax.add_patch(box)
    weight = "bold" if bold else "normal"
    ax.text(x + w/2, y + h/2, text, ha="center", va="center",
            fontsize=fontsize, fontweight=weight, color=textcolor, wrap=True)

def add_arrow(ax, x1, y1, x2, y2, color="black"):
    arrow = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="->",
                            color=color, lw=1.8, mutation_scale=20,
                            connectionstyle="arc3")
    ax.add_patch(arrow)

# Title
ax.text(7.5, 11.5, "Forest Sensitivity Index (FSI) — Methodology Workflow",
        ha="center", fontsize=15, fontweight="bold")

# ── Row 1: Input data ───────────────────────────────────────────────
input_row_y = 9.5
input_row_h = 1.0
input_boxes = [
    (0.3, "Sentinel-2\n(Optical, 10m)", "#fdcb6e"),
    (3.25, "Sentinel-1\n(SAR, 10m)", "#fd79a8"),
    (6.2, "ERA5-Land\n(Temp, SM, ET)", "#74b9ff"),
    (9.15, "CHIRPS\n(Precipitation)", "#81ecec"),
    (12.1, "ESA WorldCover\n(Forest Mask)", "#a29bfe"),
]
input_w = 2.6
input_centers = []
for x, text, color in input_boxes:
    add_box(ax, x, input_row_y, input_w, input_row_h, text, color)
    input_centers.append(x + input_w / 2)

# ── Row 2: Processing ──────────────────────────────────────────────
proc_row_y = 7.5
proc_row_h = 1.2
proc_boxes = [
    ("Cloud Masking\n+ NDVI, NDMI, EVI", "#ffeaa7"),
    ("dB → Linear Power\n+ RVI calculation", "#ff7675"),
    ("Bilinear Resampling\nto 10m grid", "#74b9ff"),
    ("Sum / Clip to ROI", "#81ecec"),
    ("Class 10\n(Tree cover)", "#a29bfe"),
]
proc_centers = []
for i, (text, color) in enumerate(proc_boxes):
    x = input_boxes[i][0]
    add_box(ax, x, proc_row_y, input_w, proc_row_h, text, color, fontsize=9)
    proc_centers.append(x + input_w / 2)

# Arrows from inputs to processing (aligned)
for cx in input_centers:
    add_arrow(ax, cx, input_row_y, cx, proc_row_y + proc_row_h)

# ── Row 3: Trend analysis (centered, wide) ─────────────────────────
trend_y = 5.5
trend_h = 1.3
trend_x = 2.5
trend_w = 10.0
add_box(ax, trend_x, trend_y, trend_w, trend_h,
        "Linear Trend Analysis (ee.Reducer.linearFit)\nPost-monsoon composites: 2019, 2021, 2023, 2025",
        "#55efc4", fontsize=11)
trend_center_x = trend_x + trend_w / 2
trend_top_y = trend_y + trend_h

# Arrows from processing down into trend box (angled so every column connects)
for cx in proc_centers:
    # Angle down to the top of the trend box
    # Target x inside the trend box (clamped to its horizontal extent)
    target_x = max(trend_x + 0.3, min(trend_x + trend_w - 0.3, cx))
    add_arrow(ax, cx, proc_row_y, target_x, trend_top_y)

# ── Row 4: Stratified sampling ─────────────────────────────────────
samp_y = 3.8
samp_h = 1.0
samp_x = 5.0
samp_w = 5.0
add_box(ax, samp_x, samp_y, samp_w, samp_h,
        "Stratified Sampling\n(5,000 pixels, seed=42)",
        "#fab1a0", fontsize=11)
add_arrow(ax, trend_center_x, trend_y, trend_center_x, samp_y + samp_h)

# ── Row 5: ML branches ─────────────────────────────────────────────
ml_y = 1.6
ml_h = 1.6
ml_boxes = [
    (0.6, 4.0, "Random Forest Regressor\n(Leakage-free features)\nR² = 0.888, OOB = 0.165", "#ff7675"),
    (5.2, 3.6, "K-Means Clustering\n(5 clusters)\nSilhouette = 0.39", "#fdcb6e"),
    (9.4, 4.0, "Weighted Overlay (FSI)\nw_temp = 0.264, w_soil = 0.256", "#a29bfe"),
]
ml_centers = []
for x, w, text, color in ml_boxes:
    add_box(ax, x, ml_y, w, ml_h, text, color, fontsize=10)
    ml_centers.append(x + w / 2)

# Arrows from sampling to ML branches
samp_center_x = samp_x + samp_w / 2
for cx in ml_centers:
    add_arrow(ax, samp_center_x, samp_y, cx, ml_y + ml_h)

# ── Final output (wider + taller to fit full text) ─────────────────
final_y = -0.2
final_h = 1.2
final_x = 1.5
final_w = 12.0
add_box(ax, final_x, final_y, final_w, final_h,
        "Forest Sensitivity Index (FSI) —\n5-Tier Classification + Binary Sensitivity Map",
        "#2d3436", textcolor="white", fontsize=12)
final_top_y = final_y + final_h

# Arrows from ML branches to final output
for cx in ml_centers:
    add_arrow(ax, cx, ml_y, cx, final_top_y)

# Save both 4.1 and 1.1
plt.savefig(os.path.join(GRAPHS_DIR, "Fig4.1_methodology_workflow.png"),
            dpi=DPI, bbox_inches="tight", facecolor="white")
plt.savefig(os.path.join(GRAPHS_DIR, "Fig1.1_methodology_workflow.png"),
            dpi=DPI, bbox_inches="tight", facecolor="white")
plt.close()
print("  Saved Fig4.1 and Fig1.1 methodology workflow")

print("\nDone.")
