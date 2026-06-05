"""
Generic Sulaiman Range map generator.
Usage:  python generate_map.py <input.tif> [output.png]
If output is omitted, saves to ../Maps/ with the same base name.
"""
import sys, os, re
import numpy as np
import rasterio
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as mticker
from matplotlib.colors import ListedColormap, BoundaryNorm

# ── Parse args ──────────────────────────────────────────────────────
if len(sys.argv) < 2:
    print("Usage: python generate_map.py <input.tif> [output.png]")
    sys.exit(1)

INPUT_TIF = os.path.abspath(sys.argv[1])
basename = os.path.splitext(os.path.basename(INPUT_TIF))[0]

if len(sys.argv) >= 3:
    OUTPUT_PNG = sys.argv[2]
else:
    # Default: save to Maps/ folder next to the Claude/ folder
    project_root = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001"
    maps_dir = os.path.join(project_root, "Maps")
    os.makedirs(maps_dir, exist_ok=True)
    OUTPUT_PNG = os.path.join(maps_dir, basename + ".png")

DPI = 350

# ── Auto-detect variable and year from filename ─────────────────────
# Expected pattern: Sulaiman_<Variable>_<Year>_10m.tif  or  Sulaiman_<Variable>_Map_10m.tif
name_lower = basename.lower()

# Extract year if present
year_match = re.search(r"(20\d{2})", basename)
year = year_match.group(1) if year_match else None

# Determine variable name for title and classification
# 7-class quantile-based breaks derived from actual data distributions
CLASSIFICATIONS = {
    "ndvi": {
        "title": "NDVI",
        "classes": [0.08, 0.25, 0.33, 0.40, 0.50, 0.60, 0.70, 0.87],
        "colors": ["#a50026", "#d73027", "#fc8d59", "#e6b800", "#66bd63", "#1a9850", "#006837"],
        "labels": [
            "Very Low (0.08 \u2013 0.25)",
            "Low (0.25 \u2013 0.33)",
            "Mod. Low (0.33 \u2013 0.40)",
            "Moderate (0.40 \u2013 0.50)",
            "Mod. High (0.50 \u2013 0.60)",
            "High (0.60 \u2013 0.70)",
            "Very High (0.70 \u2013 0.87)",
        ],
    },
    "ndmi": {
        "title": "NDMI",
        "classes": [-0.20, -0.06, 0.00, 0.05, 0.10, 0.16, 0.24, 0.50],
        "colors": ["#a50026", "#d73027", "#fc8d59", "#e6b800", "#66bd63", "#1a9850", "#006837"],
        "labels": [
            "Very Low (-0.20 \u2013 -0.06)",
            "Low (-0.06 \u2013 0.00)",
            "Mod. Low (0.00 \u2013 0.05)",
            "Moderate (0.05 \u2013 0.10)",
            "Mod. High (0.10 \u2013 0.16)",
            "High (0.16 \u2013 0.24)",
            "Very High (0.24 \u2013 0.50)",
        ],
    },
    "rvi": {
        "title": "RVI",
        "classes": [0.05, 0.35, 0.55, 0.70, 0.83, 0.95, 1.10, 1.40],
        "colors": ["#a50026", "#d73027", "#fc8d59", "#e6b800", "#66bd63", "#1a9850", "#006837"],
        "labels": [
            "Very Low (0.05 \u2013 0.35)",
            "Low (0.35 \u2013 0.55)",
            "Mod. Low (0.55 \u2013 0.70)",
            "Moderate (0.70 \u2013 0.83)",
            "Mod. High (0.83 \u2013 0.95)",
            "High (0.95 \u2013 1.10)",
            "Very High (1.10 \u2013 1.40)",
        ],
    },
    "mean_temp": {
        "title": "Mean Temperature (\u00b0C)",
        "classes": [17.5, 19.0, 20.0, 20.5, 21.0, 21.5, 22.0, 23.5],
        "colors": ["#2166ac", "#4393c3", "#92c5de", "#e0c48a", "#f4a582", "#d6604d", "#b2182b"],
        "labels": [
            "Coolest (17.5 \u2013 19.0)",
            "Cool (19.0 \u2013 20.0)",
            "Mild-Cool (20.0 \u2013 20.5)",
            "Mild (20.5 \u2013 21.0)",
            "Mild-Warm (21.0 \u2013 21.5)",
            "Warm (21.5 \u2013 22.0)",
            "Warmest (22.0 \u2013 23.5)",
        ],
    },
    "seasonal_precip": {
        "title": "Seasonal Precipitation (mm)",
        "classes": [10, 14, 18, 22, 26, 30, 34, 38],
        "colors": ["#d4e9f7", "#74a9cf", "#3690c0", "#0570b0", "#045a8d", "#023858", "#011636"],
        "labels": [
            "Very Low (10 \u2013 14)",
            "Low (14 \u2013 18)",
            "Mod. Low (18 \u2013 22)",
            "Moderate (22 \u2013 26)",
            "Mod. High (26 \u2013 30)",
            "High (30 \u2013 34)",
            "Very High (34 \u2013 38)",
        ],
    },
    "soil_moisture": {
        "title": "Soil Moisture (m\u00b3/m\u00b3)",
        "classes": [0.038, 0.048, 0.055, 0.065, 0.080, 0.095, 0.110, 0.125],
        "colors": ["#a50026", "#d73027", "#fc8d59", "#e6b800", "#66bd63", "#1a9850", "#006837"],
        "labels": [
            "Very Low (0.038 \u2013 0.048)",
            "Low (0.048 \u2013 0.055)",
            "Mod. Low (0.055 \u2013 0.065)",
            "Moderate (0.065 \u2013 0.080)",
            "Mod. High (0.080 \u2013 0.095)",
            "High (0.095 \u2013 0.110)",
            "Very High (0.110 \u2013 0.125)",
        ],
    },
    "total_et": {
        "title": "Total Evapotranspiration (mm)",
        "classes": [35, 42, 50, 58, 68, 80, 100, 125],
        "colors": ["#d4e9f7", "#74a9cf", "#3690c0", "#0570b0", "#045a8d", "#023858", "#011636"],
        "labels": [
            "Very Low (35 \u2013 42)",
            "Low (42 \u2013 50)",
            "Mod. Low (50 \u2013 58)",
            "Moderate (58 \u2013 68)",
            "Mod. High (68 \u2013 80)",
            "High (80 \u2013 100)",
            "Very High (100 \u2013 125)",
        ],
    },
    "5class_kmeans": {
        "title": "Land Cover (K-Means 5-Class)",
        "classes": [0.5, 1.5, 2.5, 3.5, 4.5, 5.5],
        "colors": ["#66bd63", "#00441b", "#f46d43", "#f1c40f", "#a50026"],
        "labels": [
            "Stable", "Thriving", "Heat-Stressed", "Stagnant", "Declining",
        ],
    },
    "vulnerability": {
        "title": "Forest Sensitivity",
        "classes": [0.5, 1.5, 2.5, 3.5],
        "colors": ["#1a9850", "#e6b800", "#d73027"],
        "labels": [
            "Low Sensitivity",
            "Moderate Sensitivity",
            "High Sensitivity",
        ],
    },
    "binary_sensitivity": {
        "title": "Binary Forest Sensitivity",
        "classes": [0.5, 1.5, 2.5],
        "colors": ["#1a9850", "#d73027"],
        "labels": [
            "Low Sensitivity",
            "High Sensitivity",
        ],
    },
    "weighted_fsi": {
        "title": "Weighted Forest Sensitivity Index (FSI)",
        "classes": [-0.05, 0.05, 0.10, 0.15, 0.20, 0.25, 0.40, 0.55],
        "colors": ["#00441b", "#2d7a3e", "#66bd63", "#f1c40f", "#f4a261", "#f46d43", "#a50026"],
        "labels": [
            "Very Low (\u22120.05 \u2013 0.05)",
            "Low (0.05 \u2013 0.10)",
            "Mod. Low (0.10 \u2013 0.15)",
            "Moderate (0.15 \u2013 0.20)",
            "Mod. High (0.20 \u2013 0.25)",
            "High (0.25 \u2013 0.40)",
            "Very High (0.40 \u2013 0.55)",
        ],
    },
}

# Match variable from filename
var_key = None
for key in CLASSIFICATIONS:
    if key in name_lower:
        var_key = key
        break

if var_key is None:
    # Fallback: auto-classify from data range
    print(f"Warning: Unknown variable in '{basename}', using auto-range classification.")
    src_tmp = rasterio.open(INPUT_TIF)
    d_tmp = src_tmp.read(1).astype(float)
    d_tmp[d_tmp <= 0] = np.nan
    vmin, vmax = float(np.nanmin(d_tmp)), float(np.nanmax(d_tmp))
    src_tmp.close()
    step = (vmax - vmin) / 5
    cfg = {
        "title": basename.replace("_", " "),
        "classes": [round(vmin + i * step, 2) for i in range(6)],
        "colors": ["#d73027", "#fc8d59", "#e6b800", "#66bd63", "#1a9850"],
        "labels": [f"Class {i+1}" for i in range(5)],
    }
else:
    cfg = CLASSIFICATIONS[var_key]

# Build title
title_var = cfg["title"]
title = f"{title_var} \u2014 Sulaiman Range"
if year:
    title += f" ({year})"

# ── Read raster ─────────────────────────────────────────────────────
src = rasterio.open(INPUT_TIF)
data = src.read(1).astype(float)
bounds = src.bounds
extent = [bounds.left, bounds.right, bounds.bottom, bounds.top]
nodata = src.nodata

if nodata is not None:
    data[data == nodata] = np.nan
data[np.isinf(data)] = np.nan

# Categorical rasters (5-class K-Means, binary sensitivity, vulnerability)
# often have no declared nodata — value 0 is the "outside-mask" fill.
# Treat 0 as nodata for these so the unmasked bbox doesn't render as Class 1.
if var_key in ("5class_kmeans", "binary_sensitivity", "vulnerability"):
    data[data == 0] = np.nan

W = bounds.right - bounds.left
H = bounds.top - bounds.bottom

# ── Build colormap ──────────────────────────────────────────────────
cmap = ListedColormap(cfg["colors"])
norm = BoundaryNorm(cfg["classes"], cmap.N)

# ── DMS tick formatters ─────────────────────────────────────────────
def fmt_lon(x, pos):
    d = abs(x)
    deg = int(d)
    mi = int(round((d - deg) * 60))
    hem = "E" if x >= 0 else "W"
    return f"{deg}\u00b0{mi:02d}'0\"{hem}"

def fmt_lat(y, pos):
    d = abs(y)
    deg = int(d)
    mi = int(round((d - deg) * 60))
    hem = "N" if y >= 0 else "S"
    return f"{deg}\u00b0{mi:02d}'0\"{hem}"

# ── Figure ──────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(6.5, 10), dpi=DPI)
fig.patch.set_facecolor("white")
ax.set_facecolor("white")

# Asymmetric padding: shift the data/bbox UP within the frame so the
# bottom whitespace is wide enough for the legend without the bbox edge
# cutting through the legend frame.
pad_x = 0.22 * W
pad_top = 0.16 * H
pad_bottom = 0.40 * H
pad_y = pad_bottom  # legacy alias used by scale-bar / N-arrow positioning
ax.set_xlim(bounds.left - pad_x, bounds.right + pad_x)
ax.set_ylim(bounds.bottom - pad_bottom, bounds.top + pad_top)

im = ax.imshow(data, extent=extent, cmap=cmap, norm=norm,
               interpolation="nearest", origin="upper", zorder=2)

# ── Satellite imagery basemap behind the data ──────────────────────
try:
    import contextily as ctx
    ctx.add_basemap(ax, crs=src.crs, source=ctx.providers.Esri.WorldImagery,
                    alpha=0.45, zorder=1, attribution=False)
except Exception as e:
    print(f"Basemap fetch failed: {e}")

# ── Study-area bounding box on the main map ─────────────────────────
shp_path = os.path.join(os.path.dirname(INPUT_TIF), "Sulaiman_Forest_Boundary.shp")
if os.path.exists(shp_path):
    forest_gdf = gpd.read_file(shp_path)
    sx0, sy0, sx1, sy1 = forest_gdf.total_bounds
    ax.add_patch(plt.Rectangle((sx0, sy0), sx1 - sx0, sy1 - sy0,
                                fill=False, edgecolor="black",
                                linewidth=1.6, linestyle="-", zorder=14))

# ── Title (inside the map frame, no box) ────────────────────────────
title_fontsize = 13 if len(title) < 35 else 11 if len(title) < 45 else 9.5
ax.text(0.5, 0.97, title, transform=ax.transAxes,
        fontsize=title_fontsize, fontweight="bold", ha="center", va="top", zorder=15)

# ── Ticks on all 4 sides ───────────────────────────────────────────
ax.xaxis.set_major_locator(mticker.MultipleLocator(0.1))
ax.yaxis.set_major_locator(mticker.MultipleLocator(0.1))
ax.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_lon))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_lat))
ax.tick_params(axis="both", which="major", labelsize=7, direction="out",
               length=4, width=0.5,
               top=True, bottom=True, left=True, right=True,
               labeltop=True, labelbottom=True, labelleft=False, labelright=False)

for spine in ax.spines.values():
    spine.set_linewidth(0.8)
    spine.set_color("black")

# Left-side y-axis: manually draw rotated labels (reading bottom-to-top)
view_bottom = bounds.bottom - pad_bottom
view_top = bounds.top + pad_top
tick_step = 0.1
y_ticks = np.arange(
    np.ceil(view_bottom / tick_step) * tick_step,
    view_top + tick_step / 2,
    tick_step
)
for yt in y_ticks:
    if view_bottom <= yt <= view_top:
        label_str = fmt_lat(yt, None)
        ax.annotate(label_str,
                    xy=(0.0, yt), xycoords=("axes fraction", "data"),
                    xytext=(-6, 0), textcoords="offset points",
                    fontsize=7, rotation=90, ha="right", va="center",
                    annotation_clip=False)

# Right-side y-axis: manually draw rotated labels (reading bottom-to-top)
view_bottom = bounds.bottom - pad_bottom
view_top = bounds.top + pad_top
tick_step = 0.1
y_ticks = np.arange(
    np.ceil(view_bottom / tick_step) * tick_step,
    view_top + tick_step / 2,
    tick_step
)
for yt in y_ticks:
    if view_bottom <= yt <= view_top:
        label_str = fmt_lat(yt, None)
        ax.annotate(label_str,
                    xy=(1.0, yt), xycoords=("axes fraction", "data"),
                    xytext=(6, 0), textcoords="offset points",
                    fontsize=7, rotation=90, ha="left", va="center",
                    annotation_clip=False)

# ── Scale bar (line + tick marks, from metadata) ─────────────────────
# Compute actual ground scale from raster metadata
lat_mid = (bounds.bottom + bounds.top) / 2
km_per_deg_lon = 111.32 * np.cos(np.radians(lat_mid))
ground_width_km = W * km_per_deg_lon  # actual E-W extent in km

# Pick scale bar length: ~55% of ground width, rounded to nice number
target_km = ground_width_km * 0.55
nice_values = [5, 10, 15, 20, 25, 30, 40, 50]
bar_total_km = nice_values[0]
for v in nice_values:
    if v <= target_km:
        bar_total_km = v

# Tick positions in clean multiples of 5 (or 10 for large bars)
step = 5 if bar_total_km <= 25 else 10
ticks_km = list(range(0, bar_total_km + 1, step))
tick_h = 0.006

# Position in padded area (bottom-left); honour asymmetric vertical padding
view_left = bounds.left - pad_x
view_bottom = bounds.bottom - pad_bottom
view_W = W + 2 * pad_x
view_H = H + pad_top + pad_bottom
sb_x0 = view_left + 0.04 * view_W
sb_y  = view_bottom + 0.04 * view_H

# Main horizontal line
x_end = sb_x0 + bar_total_km / km_per_deg_lon
ax.plot([sb_x0, x_end], [sb_y, sb_y], color="black", linewidth=1.0, zorder=5)

# Perpendicular tick marks and labels
for km in ticks_km:
    x = sb_x0 + km / km_per_deg_lon
    ax.plot([x, x], [sb_y - tick_h, sb_y + tick_h], color="black",
            linewidth=1.0, zorder=5)
    ax.text(x, sb_y + tick_h + 0.003, str(km), ha="center", va="bottom",
            fontsize=6, zorder=5)

# "Km" label at end
ax.text(x_end + 0.005, sb_y + tick_h + 0.003, "Km",
        ha="left", va="bottom", fontsize=6.5, zorder=5)

# ── North arrow ─────────────────────────────────────────────────────
# Position in the padded white space (right side, between data and legend)
na_x = bounds.right + pad_x * 0.4
na_y_base = view_bottom + 0.30 * view_H
arrow_len = 0.08 * H
half_w = 0.025 * W

tri_left = plt.Polygon([
    [na_x, na_y_base + arrow_len],
    [na_x - half_w, na_y_base],
    [na_x, na_y_base + arrow_len * 0.2],
], closed=True, facecolor="black", edgecolor="black", linewidth=0.6, zorder=10)

tri_right = plt.Polygon([
    [na_x, na_y_base + arrow_len],
    [na_x + half_w, na_y_base],
    [na_x, na_y_base + arrow_len * 0.2],
], closed=True, facecolor="white", edgecolor="black", linewidth=0.6, zorder=10)

ax.add_patch(tri_left)
ax.add_patch(tri_right)

ax.text(na_x, na_y_base + arrow_len + 0.008, "N",
        ha="center", va="bottom", fontsize=13, fontweight="bold", zorder=10)

# ── Legend ──────────────────────────────────────────────────────────
legend_patches = [mpatches.Patch(facecolor=cfg["colors"][i], edgecolor="black",
                                  linewidth=0.5, label=cfg["labels"][i])
                  for i in range(len(cfg["labels"]))]
leg = ax.legend(handles=legend_patches, loc="lower right",
                title="Legend", title_fontsize=9,
                fontsize=7.5, frameon=True, fancybox=False,
                edgecolor="black", framealpha=1,
                borderpad=0.7, labelspacing=0.55,
                handlelength=1.3, handleheight=1.0)
leg.get_frame().set_linewidth(0.8)
leg.get_frame().set_facecolor("white")

# ── Save ────────────────────────────────────────────────────────────
plt.tight_layout(pad=1.5)
plt.savefig(OUTPUT_PNG, dpi=DPI, bbox_inches="tight", facecolor="white",
            pad_inches=0.15)
plt.close()
src.close()
print(f"Map saved: {OUTPUT_PNG} at {DPI} DPI")
