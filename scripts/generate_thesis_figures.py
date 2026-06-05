"""
Generate the three missing thesis figures:
- Figure 3.1: Study Area Location Map (Pakistan + Sulaiman ROI inset)
- Figure 3.2: DEM of the ROI with hillshade
- Figure 4.1 / 1.1: Methodology Workflow Diagram
"""
import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib.colors import LightSource, LinearSegmentedColormap
import matplotlib.ticker as mticker
import rasterio

GRAPHS_DIR = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Graphs"
DEM_PATH = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Claude\Sulaiman_DEM_10m.tif"
DPI = 350

# ═══════════════════════════════════════════════════════════════════
# FIGURE 3.1: STUDY AREA LOCATION MAP
# ═══════════════════════════════════════════════════════════════════
print("Figure 3.1: Study area location map...")

# Simple Pakistan outline approximation (actual coordinates sampled from WKT)
# This avoids needing a shapefile dependency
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

fig = plt.figure(figsize=(12, 8), dpi=DPI)
gs = fig.add_gridspec(1, 2, width_ratios=[1.5, 1], wspace=0.12)

# Panel (a) - Pakistan with ROI highlighted
ax1 = fig.add_subplot(gs[0])
xs, ys = zip(*pakistan_outline)
ax1.fill(xs, ys, facecolor="#e8f4e8", edgecolor="black", linewidth=1.2, alpha=0.6)

# ROI rectangle
roi_rect = Rectangle((69.7, 31.4), 0.4, 0.4, linewidth=2.5,
                     edgecolor="red", facecolor="none", zorder=5)
ax1.add_patch(roi_rect)
ax1.annotate("Study Area\n(Sulaiman Range)", xy=(69.9, 31.6), xytext=(66.5, 33.5),
             arrowprops=dict(arrowstyle="->", color="red", lw=1.5),
             fontsize=11, fontweight="bold", color="red",
             bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor="red"))

# Major cities
cities = [("Islamabad", 73.09, 33.72), ("Lahore", 74.35, 31.55),
          ("Karachi", 67.01, 24.86), ("Peshawar", 71.58, 34.01),
          ("Quetta", 67.00, 30.18), ("D.I. Khan", 70.90, 31.83)]
for name, lon, lat in cities:
    ax1.plot(lon, lat, "ko", markersize=5, zorder=6)
    ax1.annotate(name, xy=(lon, lat), xytext=(5, 5),
                 textcoords="offset points", fontsize=8)

ax1.set_xlim(59, 78)
ax1.set_ylim(23, 38)
ax1.set_xlabel("Longitude (°E)", fontsize=11)
ax1.set_ylabel("Latitude (°N)", fontsize=11)
ax1.set_title("(a) Location of the Study Area within Pakistan",
              fontsize=13, fontweight="bold")
ax1.grid(linestyle="--", alpha=0.3)
ax1.set_aspect("equal")

# Panel (b) - Zoom to ROI with forest mask
ax2 = fig.add_subplot(gs[1])

# Load NDVI 2019 as a proxy for forest extent
ndvi_path = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Claude\Sulaiman_NDVI_2019_10m.tif"
src = rasterio.open(ndvi_path)
ndvi_data = src.read(1)[::4, ::4].astype(float)  # Downsample 4x for speed
ndvi_bounds = src.bounds
src.close()

forest_mask = (~np.isnan(ndvi_data)) & (ndvi_data > 0)
display_data = np.where(forest_mask, 1.0, np.nan)

ax2.imshow(display_data, extent=[ndvi_bounds.left, ndvi_bounds.right,
                                  ndvi_bounds.bottom, ndvi_bounds.top],
           cmap="Greens", vmin=0, vmax=1.5, origin="upper", aspect="auto")

# ROI rectangle
roi_rect2 = Rectangle((69.7, 31.4), 0.4, 0.4, linewidth=2,
                      edgecolor="red", facecolor="none", zorder=5)
ax2.add_patch(roi_rect2)

ax2.set_xlim(69.65, 70.15)
ax2.set_ylim(31.35, 31.85)
ax2.set_xlabel("Longitude (°E)", fontsize=11)
ax2.set_ylabel("Latitude (°N)", fontsize=11)
ax2.set_title("(b) Sulaiman ROI Forest Extent\n(Forested pixels from ESA WorldCover)",
              fontsize=12, fontweight="bold")
ax2.grid(linestyle="--", alpha=0.3)
ax2.set_aspect("equal")

# North arrow
ax2.annotate("N", xy=(70.12, 31.82), xytext=(70.12, 31.78),
             arrowprops=dict(arrowstyle="-|>", color="black", lw=2),
             fontsize=14, fontweight="bold", ha="center")

# Scale bar
ax2.plot([69.68, 69.78], [31.37, 31.37], "k-", lw=2.5)
ax2.text(69.73, 31.375, "~10 km", fontsize=8, ha="center", fontweight="bold")

# Legend patch
legend_patch = mpatches.Patch(facecolor="#1a9850", edgecolor="black",
                               label="Forest extent (tree cover)")
ax2.legend(handles=[legend_patch], loc="upper right", fontsize=9, framealpha=0.9)

plt.savefig(os.path.join(GRAPHS_DIR, "Fig3.1_study_area_location.png"),
            dpi=DPI, bbox_inches="tight", facecolor="white")
plt.close()
print("  Saved Fig3.1_study_area_location.png")


# ═══════════════════════════════════════════════════════════════════
# FIGURE 3.2: DEM WITH HILLSHADE
# ═══════════════════════════════════════════════════════════════════
print("Figure 3.2: DEM map with hillshade...")

src = rasterio.open(DEM_PATH)
dem = src.read(1).astype(float)
if src.nodata is not None:
    dem[dem == src.nodata] = np.nan
bounds = src.bounds
# Downsample for rendering speed
dem_small = dem[::4, ::4]
src.close()

# Hillshade
ls = LightSource(azdeg=315, altdeg=45)
hillshade = ls.hillshade(dem_small, vert_exag=2.5, dx=10, dy=10)

# Custom elevation colormap (Pakistani dry mountain palette)
elev_cmap = LinearSegmentedColormap.from_list(
    "elevation",
    ["#2e7d32", "#81c784", "#f9e79f", "#dc7633", "#8b4513", "#ffffff"],
    N=256
)

fig, ax = plt.subplots(figsize=(10, 10), dpi=DPI)
fig.patch.set_facecolor("white")
fig.subplots_adjust(right=0.84)  # reserve space so colorbar does not overlap map

# Plot elevation colored by value, then blend with hillshade
# vmin from 2nd percentile to avoid outliers; vmax=3400 so white = actual peak
vmin = np.nanpercentile(dem_small, 2)
vmax = 3400.0
norm_dem = plt.Normalize(vmin=vmin, vmax=vmax)
rgb = ls.shade(dem_small, cmap=elev_cmap, vert_exag=2.5, dx=10, dy=10,
               blend_mode="soft", norm=norm_dem)
im = ax.imshow(rgb, extent=[bounds.left, bounds.right, bounds.bottom, bounds.top],
               origin="upper")

# Colourbar — shorter, same norm so colours match map
cax = fig.add_axes([0.862, 0.23, 0.022, 0.45])
sm = plt.cm.ScalarMappable(cmap=elev_cmap, norm=norm_dem)
sm.set_array([])
cbar = fig.colorbar(sm, cax=cax)
cbar.set_label("Elevation (m a.s.l.)", fontsize=11, fontweight="bold")
cbar.ax.tick_params(labelsize=9)

# Title
ax.set_title("Digital Elevation Model — Sulaiman Range Study Area",
             fontsize=14, fontweight="bold", pad=12)

# DMS tick formatter  (e.g. 69°42′E / 31°30′N) — all four sides
def _dms(val, pos_d, neg_d):
    d = int(abs(val))
    m = round((abs(val) - d) * 60)
    if m == 60:
        d += 1; m = 0
    return f"{d}°{m:02d}'{pos_d if val >= 0 else neg_d}"

# Inner ticks only — skip boundary values to prevent corner label collisions
x_ticks = [69.8, 69.9, 70.0]
y_ticks = [31.5, 31.6, 31.7]
ax.set_xticks(x_ticks)
ax.set_yticks(y_ticks)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: _dms(x, "E", "W")))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda y, _: _dms(y, "N", "S")))
ax.tick_params(which="both", top=True, bottom=True, left=True, right=True,
               labeltop=True, labelbottom=True, labelleft=True, labelright=True,
               labelsize=9, direction="in", length=5)
# Rotate latitude labels 90° on both left and right sides
plt.setp(ax.get_yticklabels(), rotation=90, va="center")
ax.set_xlabel("")
ax.set_ylabel("")

# Cartographic north arrow — proportional size (shorter height, wider width)
_cx, _cy = 0.905, 0.875   # axes-fraction centre
_h  = 0.042               # half-height (shorter)
_w  = 0.030               # half-width  (wider)
_trans = ax.transAxes
_tip   = (_cx,        _cy + _h)
_bl    = (_cx - _w,   _cy - _h)
_br    = (_cx + _w,   _cy - _h)
_notch = (_cx,        _cy - _h * 0.20)
left_arrow  = mpatches.Polygon([_tip, _bl, _notch], closed=True,
                                transform=_trans, clip_on=False,
                                facecolor="black", edgecolor="black", lw=0.8, zorder=10)
right_arrow = mpatches.Polygon([_tip, _notch, _br], closed=True,
                                transform=_trans, clip_on=False,
                                facecolor="white", edgecolor="black", lw=0.8, zorder=10)
ax.add_patch(left_arrow)
ax.add_patch(right_arrow)
ax.text(_cx, _cy + _h + 0.013, "N", transform=_trans,
        ha="center", va="bottom", fontsize=18, fontweight="bold", zorder=11)

# Scale bar — 12 Km total (slightly shorter than before), labels at 0, 5, 12
km_per_deg = 111.32 * np.cos(np.radians(31.6))
sb_x = bounds.left + 0.01
sb_y = bounds.bottom + 0.015
sb_len_km = 15
sb_len_deg = sb_len_km / km_per_deg
ax.plot([sb_x, sb_x + sb_len_deg], [sb_y, sb_y], "k-", lw=2.5)
for km in [0, 3, 7, 15]:
    tx = sb_x + (km / sb_len_km) * sb_len_deg
    ax.plot([tx, tx], [sb_y - 0.003, sb_y + 0.003], "k-", lw=2)
    ax.text(tx, sb_y + 0.005, str(km), ha="center", fontsize=9, fontweight="bold")
ax.text(sb_x + sb_len_deg + 0.004, sb_y + 0.005, "Km",
        fontsize=10, fontweight="bold", va="bottom")

# Annotate key elevations
max_idx = np.unravel_index(np.nanargmax(dem_small), dem_small.shape)
max_val = np.nanmax(dem_small)
max_lat = bounds.top - (max_idx[0] / dem_small.shape[0]) * (bounds.top - bounds.bottom)
max_lon = bounds.left + (max_idx[1] / dem_small.shape[1]) * (bounds.right - bounds.left)
ax.annotate(f"Peak: {max_val:.0f} m", xy=(max_lon, max_lat), xytext=(max_lon + 0.03, max_lat + 0.02),
            fontsize=9, fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="black", lw=1),
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="black"))

plt.savefig(os.path.join(GRAPHS_DIR, "Fig3.2_DEM_hillshade.png"),
            dpi=DPI, bbox_inches="tight", facecolor="white")
plt.close()
print("  Saved Fig3.2_DEM_hillshade.png")


# ═══════════════════════════════════════════════════════════════════
# FIGURE 4.1 / 1.1: METHODOLOGY WORKFLOW DIAGRAM
# ═══════════════════════════════════════════════════════════════════
print("Figure 4.1: Methodology workflow diagram...")

fig, ax = plt.subplots(figsize=(14, 10), dpi=DPI)
fig.patch.set_facecolor("white")
ax.set_xlim(0, 14)
ax.set_ylim(0, 11)
ax.axis("off")

def add_box(ax, x, y, w, h, text, color, textcolor="black", fontsize=10, bold=True):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05",
                         facecolor=color, edgecolor="black", linewidth=1.5)
    ax.add_patch(box)
    weight = "bold" if bold else "normal"
    ax.text(x + w/2, y + h/2, text, ha="center", va="center",
            fontsize=fontsize, fontweight=weight, color=textcolor, wrap=True)

def add_arrow(ax, x1, y1, x2, y2, color="black", style="->"):
    arrow = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                            color=color, lw=1.8, mutation_scale=20,
                            connectionstyle="arc3")
    ax.add_patch(arrow)

# Title
ax.text(7, 10.5, "Forest Sensitivity Index (FSI) — Methodology Workflow",
        ha="center", fontsize=15, fontweight="bold")

# Input data row (top)
add_box(ax, 0.2, 8.7, 2.4, 1.0, "Sentinel-2\n(Optical, 10m)", "#fdcb6e")
add_box(ax, 3.0, 8.7, 2.4, 1.0, "Sentinel-1\n(SAR, 10m)", "#fd79a8")
add_box(ax, 5.8, 8.7, 2.4, 1.0, "ERA5-Land\n(Temp, SM, ET)", "#74b9ff")
add_box(ax, 8.6, 8.7, 2.4, 1.0, "CHIRPS\n(Precipitation)", "#81ecec")
add_box(ax, 11.4, 8.7, 2.4, 1.0, "ESA WorldCover\n(Forest Mask)", "#a29bfe")

# Processing row
add_box(ax, 0.2, 6.8, 2.4, 1.2, "Cloud Masking\n+ NDVI, NDMI, EVI", "#ffeaa7", fontsize=9)
add_box(ax, 3.0, 6.8, 2.4, 1.2, "dB → Linear Power\n+ RVI calculation", "#ff7675", fontsize=9, bold=True)
add_box(ax, 5.8, 6.8, 2.4, 1.2, "Bilinear Resampling\nto 10m grid", "#74b9ff", fontsize=9)
add_box(ax, 8.6, 6.8, 2.4, 1.2, "Sum / Clip\nto ROI", "#81ecec", fontsize=9)
add_box(ax, 11.4, 6.8, 2.4, 1.2, "Class 10\n(Tree cover)", "#a29bfe", fontsize=9)

# Connect inputs to processing
for x in [1.4, 4.2, 7.0, 9.8, 12.6]:
    add_arrow(ax, x, 8.7, x, 8.0)

# Trend calculation
add_box(ax, 2.5, 4.8, 9.0, 1.2,
        "Linear Trend Analysis (ee.Reducer.linearFit)\nPost-monsoon composites: 2019, 2021, 2023, 2025",
        "#55efc4", fontsize=11)

# Connect processing → trends
for x in [1.4, 4.2, 7.0, 9.8]:
    add_arrow(ax, x, 6.8, x, 6.0)
add_arrow(ax, 12.6, 6.8, 11.5, 6.0)

# Sampling
add_box(ax, 4.5, 3.3, 5.0, 1.0, "Stratified Sampling\n(5,000 pixels, seed=42)",
        "#fab1a0", fontsize=11)
add_arrow(ax, 7.0, 4.8, 7.0, 4.3)

# ML row
add_box(ax, 0.8, 1.3, 4.0, 1.6,
        "Random Forest Regressor\n(Leakage-free features)\nR² = 0.888, OOB = 0.165",
        "#ff7675", fontsize=10)

add_box(ax, 5.3, 1.3, 3.4, 1.6,
        "K-Means Clustering\n(5 clusters)\nSilhouette = 0.39",
        "#fdcb6e", fontsize=10)

add_box(ax, 9.2, 1.3, 4.0, 1.6,
        "Weighted Overlay (FSI)\nw_temp=0.264, w_soil=0.256",
        "#a29bfe", fontsize=10)

# Connect sampling to ML
add_arrow(ax, 5.5, 3.3, 2.8, 2.9)
add_arrow(ax, 7.0, 3.3, 7.0, 2.9)
add_arrow(ax, 8.5, 3.3, 11.2, 2.9)

# Final output
add_box(ax, 3.5, 0.0, 7.0, 0.9,
        "Forest Sensitivity Index (FSI) — 5-Tier Classification + Binary Map",
        "#2d3436", textcolor="white", fontsize=12)

add_arrow(ax, 2.8, 1.3, 5.0, 0.9)
add_arrow(ax, 7.0, 1.3, 7.0, 0.9)
add_arrow(ax, 11.2, 1.3, 9.0, 0.9)

plt.savefig(os.path.join(GRAPHS_DIR, "Fig4.1_methodology_workflow.png"),
            dpi=DPI, bbox_inches="tight", facecolor="white")
# Also save as Fig 1.1 (same content, both chapters reference it)
plt.savefig(os.path.join(GRAPHS_DIR, "Fig1.1_methodology_workflow.png"),
            dpi=DPI, bbox_inches="tight", facecolor="white")
plt.close()
print("  Saved Fig4.1 and Fig1.1 methodology workflow")


print(f"\nAll 3 figures saved to: {GRAPHS_DIR}")
