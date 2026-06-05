"""
Standalone generator for Figure 3.2 — DEM with hillshade + satellite basemap.
Run directly or called by fix_figures.py via subprocess for memory isolation.
"""
import gc
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.colors import LinearSegmentedColormap, LightSource
import rasterio

try:
    import contextily as ctx
    HAS_BASEMAP = True
except ImportError:
    HAS_BASEMAP = False
    print("Warning: contextily not installed, skipping basemap")

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman"]

DEM_PATH   = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Claude\Sulaiman_DEM_10m.tif"
GRAPHS_DIR = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Graphs"
DPI = 350

print("Figure 3.2: rebuilding DEM map with thesis cartographic style...")

src = rasterio.open(DEM_PATH)
dem = src.read(1).astype(float)
if src.nodata is not None:
    dem[dem == src.nodata] = np.nan
dem_bounds = src.bounds
dem_small = dem[::4, ::4]
src.close()
gc.collect()

nan_mask_small = np.isnan(dem_small)
dem_filled = np.where(nan_mask_small, np.nanmin(dem_small), dem_small)

ls = LightSource(azdeg=315, altdeg=45)
elev_cmap = LinearSegmentedColormap.from_list(
    "elevation",
    ["#2e7d32", "#81c784", "#f9e79f", "#dc7633", "#8b4513", "#ffffff"],
    N=256,
)
rgb = ls.shade(dem_filled, cmap=elev_cmap, vert_exag=2.5, dx=10, dy=10, blend_mode="soft")
rgb[nan_mask_small, 3] = 0.0

def fmt_lon(x, pos=None):
    d = abs(x); deg = int(d); mi = int(round((d - deg) * 60))
    return f"{deg}°{mi:02d}'{'E' if x >= 0 else 'W'}"

def fmt_lat(y, pos=None):
    d = abs(y); deg = int(d); mi = int(round((d - deg) * 60))
    return f"{deg}°{mi:02d}'{'N' if y >= 0 else 'S'}"

fig3, ax3 = plt.subplots(figsize=(9, 8), dpi=DPI)
fig3.subplots_adjust(left=0.10, right=0.82, top=0.95, bottom=0.06)
fig3.patch.set_facecolor("white")
fig3.subplots_adjust(left=0.08, right=0.80, top=0.95, bottom=0.06)
ax3.set_facecolor("white")

if HAS_BASEMAP:
    try:
        ctx.add_basemap(ax3, crs="EPSG:4326",
                        source=ctx.providers.Esri.WorldImagery,
                        alpha=0.45, zorder=0, attribution=False)
    except Exception as e:
        print(f"  DEM basemap fetch failed: {e}")

ax3.imshow(
    rgb,
    extent=[dem_bounds.left, dem_bounds.right, dem_bounds.bottom, dem_bounds.top],
    origin="upper", alpha=0.82, zorder=1,
)

ax3.xaxis.set_major_locator(mticker.MultipleLocator(0.1))
ax3.yaxis.set_major_locator(mticker.MultipleLocator(0.1))
ax3.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_lon))
ax3.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_lat))

ax3.tick_params(
    axis="both", labelsize=8, direction="out", length=3.5, width=0.6,
    top=True, bottom=True, left=True, right=True,
    labeltop=True, labelbottom=True, labelleft=False, labelright=False,
)
ax3.grid(False)

view_bottom3 = dem_bounds.bottom
view_top3    = dem_bounds.top
for yt in np.arange(np.ceil(view_bottom3 / 0.1) * 0.1, view_top3 + 0.05, 0.1):
    edge_margin3 = 0.03 * (view_top3 - view_bottom3)
    if (view_bottom3 + edge_margin3) <= yt <= (view_top3 - edge_margin3):
        label = fmt_lat(yt, None)
        ax3.annotate(label, xy=(0.0, yt), xycoords=("axes fraction", "data"),
                     xytext=(-6, 0), textcoords="offset points",
                     fontsize=8, rotation=90, ha="right", va="center",
                     annotation_clip=False)
        ax3.annotate(label, xy=(1.0, yt), xycoords=("axes fraction", "data"),
                     xytext=(6, 0), textcoords="offset points",
                     fontsize=8, rotation=90, ha="left", va="center",
                     annotation_clip=False)

for spine in ax3.spines.values():
    spine.set_linewidth(0.9)
    spine.set_color("black")

ax3.text(0.5, 0.97, "Digital Elevation Model — Sulaiman Range Study Area",
         transform=ax3.transAxes, ha="center", va="top",
         fontsize=13, fontweight="bold",
         bbox=dict(boxstyle="round,pad=0.35", facecolor="white",
                   edgecolor="black", linewidth=0.8), zorder=15)

na_x3       = dem_bounds.left + 0.93 * (dem_bounds.right - dem_bounds.left)
na_y3_base  = dem_bounds.bottom + 0.82 * (dem_bounds.top - dem_bounds.bottom)
arrow_h3    = 0.035 * (dem_bounds.top - dem_bounds.bottom)
half_w3     = 0.010 * (dem_bounds.right - dem_bounds.left)
tri_left3   = plt.Polygon([[na_x3, na_y3_base + arrow_h3],
                            [na_x3 - half_w3, na_y3_base],
                            [na_x3, na_y3_base + arrow_h3 * 0.2]],
                           closed=True, facecolor="black", edgecolor="black",
                           linewidth=0.5, zorder=10)
tri_right3  = plt.Polygon([[na_x3, na_y3_base + arrow_h3],
                            [na_x3 + half_w3, na_y3_base],
                            [na_x3, na_y3_base + arrow_h3 * 0.2]],
                           closed=True, facecolor="white", edgecolor="black",
                           linewidth=0.5, zorder=10)
ax3.add_patch(tri_left3)
ax3.add_patch(tri_right3)
ax3.text(na_x3, na_y3_base + arrow_h3 + 0.004, "N",
         ha="center", va="bottom", fontsize=10, fontweight="bold", zorder=10)

km_per_deg3 = 111.32 * np.cos(np.radians(31.6))
sb_x3 = dem_bounds.left + 0.04 * (dem_bounds.right - dem_bounds.left)
sb_y3 = dem_bounds.bottom + 0.04 * (dem_bounds.top - dem_bounds.bottom)
sb_len3 = 20 / km_per_deg3
ax3.plot([sb_x3, sb_x3 + sb_len3], [sb_y3, sb_y3], "k-", lw=2, zorder=10)
for km, label in [(0, "0"), (sb_len3 / 4 * km_per_deg3, "5"),
                  (sb_len3 / 2 * km_per_deg3, "10"),
                  (sb_len3 * 3 / 4 * km_per_deg3, "15"),
                  (20, "20 Km")]:
    x = sb_x3 + km / km_per_deg3
    ax3.plot([x, x], [sb_y3 - 0.002, sb_y3 + 0.002], "k-", lw=1, zorder=10)
    ax3.text(x, sb_y3 + 0.004, label, ha="center", fontsize=7, zorder=10)

max_idx = np.unravel_index(np.nanargmax(dem_small), dem_small.shape)
max_val = np.nanmax(dem_small)
max_lat = dem_bounds.top  - (max_idx[0] / dem_small.shape[0]) * (dem_bounds.top - dem_bounds.bottom)
max_lon = dem_bounds.left + (max_idx[1] / dem_small.shape[1]) * (dem_bounds.right - dem_bounds.left)
ax3.annotate(f"Peak: {max_val:.0f} m",
             xy=(max_lon, max_lat),
             xytext=(max_lon - 0.08, max_lat - 0.02),
             fontsize=9, fontweight="bold",
             arrowprops=dict(arrowstyle="->", color="black", lw=1),
             bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="black"),
             zorder=15)

cax3 = fig3.add_axes([0.86, 0.28, 0.022, 0.45])
sm3  = plt.cm.ScalarMappable(cmap=elev_cmap, norm=plt.Normalize(vmin=500, vmax=3400))
sm3.set_array([])
cbar3 = fig3.colorbar(sm3, cax=cax3)
cbar3.set_label("Elevation (m a.s.l.)", fontsize=10, fontweight="bold")
cbar3.ax.tick_params(labelsize=8)

fig3.savefig(os.path.join(GRAPHS_DIR, "Fig3.2_DEM_hillshade.png"),
             dpi=DPI, facecolor="white")
plt.close(fig3)
print("  Saved Fig3.2_DEM_hillshade.png")
