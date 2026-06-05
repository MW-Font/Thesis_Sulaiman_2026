"""
2x2 composite map generator for yearly Sulaiman variables.
Panels: 2019 (top-left), 2021 (top-right), 2023 (bottom-left), 2025 (bottom-right).
Right sidebar: north arrow (top), legend (middle), scale bar (bottom).

Usage:  python generate_composite_map.py <variable_key>
  where <variable_key> is one of:
    mean_temp, ndvi, ndmi, rvi, seasonal_precip, soil_moisture, total_et
"""
import sys, os
import numpy as np
import rasterio
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as mticker
from matplotlib.colors import ListedColormap, BoundaryNorm

try:
    import geopandas as gpd
    HAS_SHP = True
except ImportError:
    HAS_SHP = False

try:
    import contextily as ctx
    HAS_BASEMAP = True
except ImportError:
    HAS_BASEMAP = False
    print("Warning: contextily not installed, skipping basemap")

# ── Args ────────────────────────────────────────────────────────────
if len(sys.argv) < 2:
    print("Usage: python generate_composite_map.py <variable_key>")
    sys.exit(1)

var_key = sys.argv[1].lower()
YEARS = [2019, 2021, 2023, 2025]

project_root = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001"
tif_dir = os.path.join(project_root, "Claude")
out_dir = os.path.join(project_root, "Composites")
os.makedirs(out_dir, exist_ok=True)

# Use Times New Roman to match thesis body text
plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman"]

DPI = 350

# ── Variable configs (shared with generate_map_v2.py) ──────────────
CLASSIFICATIONS = {
    "ndvi": {
        "title_var": "NDVI",
        "tif_stem": "Sulaiman_NDVI_{year}_10m.tif",
        "classes": [0.08, 0.25, 0.33, 0.40, 0.50, 0.60, 0.70, 0.87],
        "colors": ["#67001f", "#a50026", "#d7301f", "#b38600", "#3e8e41", "#0d6e3a", "#00401f"],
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
        "title_var": "NDMI",
        "tif_stem": "Sulaiman_NDMI_{year}_10m.tif",
        "classes": [-0.20, -0.06, 0.00, 0.05, 0.10, 0.16, 0.24, 0.50],
        "colors": ["#67001f", "#a50026", "#d7301f", "#b38600", "#3e8e41", "#0d6e3a", "#00401f"],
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
        "title_var": "RVI",
        "tif_stem": "Sulaiman_RVI_{year}_10m.tif",
        "classes": [0.05, 0.35, 0.55, 0.70, 0.83, 0.95, 1.10, 1.40],
        "colors": ["#67001f", "#a50026", "#d7301f", "#b38600", "#3e8e41", "#0d6e3a", "#00401f"],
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
        "title_var": "Mean Temperature",
        "tif_stem": "Sulaiman_Mean_Temp_{year}_10m.tif",
        "classes": [17.5, 19.0, 20.0, 20.5, 21.0, 21.5, 22.0, 23.5],
        "colors": ["#053061", "#2166ac", "#4393c3", "#fdae61", "#f46d43", "#d73027", "#67001f"],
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
        "title_var": "Seasonal Precipitation",
        "tif_stem": "Sulaiman_Seasonal_Precip_{year}_10m.tif",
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
        "title_var": "Soil Moisture",
        "tif_stem": "Sulaiman_Soil_Moisture_{year}_10m.tif",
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
        "title_var": "Total Evapotranspiration",
        "tif_stem": "Sulaiman_Total_ET_{year}_10m.tif",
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
}

if var_key not in CLASSIFICATIONS:
    print(f"Unknown variable key '{var_key}'. Options: {list(CLASSIFICATIONS)}")
    sys.exit(1)

cfg = CLASSIFICATIONS[var_key]
overall_title = f"{cfg['title_var']} \u2014 Sulaiman Range ({YEARS[0]}\u2013{YEARS[-1]})"

# ── DMS tick formatters ─────────────────────────────────────────────
def fmt_lon(x, pos=None):
    d = abs(x)
    deg = int(d)
    mi = int(round((d - deg) * 60))
    hem = "E" if x >= 0 else "W"
    return f"{deg}\u00b0{mi:02d}'0\"{hem}"

def fmt_lat(y, pos=None):
    d = abs(y)
    deg = int(d)
    mi = int(round((d - deg) * 60))
    hem = "N" if y >= 0 else "S"
    return f"{deg}\u00b0{mi:02d}'0\"{hem}"

# ── Load 4 rasters ─────────────────────────────────────────────────
rasters = []
for year in YEARS:
    tif_path = os.path.join(tif_dir, cfg["tif_stem"].format(year=year))
    if not os.path.exists(tif_path):
        print(f"Missing: {tif_path}")
        sys.exit(1)
    src = rasterio.open(tif_path)
    data = src.read(1).astype(float)
    if src.nodata is not None:
        data[data == src.nodata] = np.nan
    data[np.isinf(data)] = np.nan
    rasters.append({
        "year": year,
        "data": data,
        "bounds": src.bounds,
        "extent": [src.bounds.left, src.bounds.right, src.bounds.bottom, src.bounds.top],
        "crs": src.crs,
    })
    src.close()

bounds = rasters[0]["bounds"]
W = bounds.right - bounds.left
H = bounds.top - bounds.bottom

# ── Build colormap ──────────────────────────────────────────────────
cmap = ListedColormap(cfg["colors"])
norm = BoundaryNorm(cfg["classes"], cmap.N)

# ── Figure + gridspec ──────────────────────────────────────────────
# Size in inches so (a) each map cell keeps the raw data aspect ratio
# (no white gap from aspect='equal'), (b) the bottom annotation strip
# has fixed inch height regardless of map size.
data_aspect = H / W  # height / width (in degrees)

MAP_W_IN = 4.3   # inches per map column
MAP_H_IN = MAP_W_IN * data_aspect
TOP_IN = 0.55        # title strip
BOTTOM_IN = 2.0      # bottom annotation strip (N arrow + legend + scale bar)
PAD_L_IN = 0.15
PAD_R_IN = 0.15
PAD_T_IN = 0.05
PAD_B_IN = 0.15

fig_w = 2 * MAP_W_IN + PAD_L_IN + PAD_R_IN
fig_h = 2 * MAP_H_IN + TOP_IN + BOTTOM_IN + PAD_T_IN + PAD_B_IN

# Fractions for map gridspec
map_left   = PAD_L_IN / fig_w
map_right  = 1 - PAD_R_IN / fig_w
map_top    = 1 - (PAD_T_IN + TOP_IN) / fig_h
map_bottom = (PAD_B_IN + BOTTOM_IN) / fig_h

fig = plt.figure(figsize=(fig_w, fig_h), dpi=DPI)
fig.patch.set_facecolor("white")

gs = fig.add_gridspec(
    2, 2,
    width_ratios=[1, 1],
    height_ratios=[1, 1],
    hspace=0.0, wspace=0.0,
    left=map_left, right=map_right, top=map_top, bottom=map_bottom,
)

# Overall title
title_y = 1 - (PAD_T_IN + TOP_IN * 0.45) / fig_h
fig.suptitle(overall_title, fontsize=16, fontweight="bold", y=title_y)

# Position map (year -> grid position)
positions = [
    (0, 0, YEARS[0]),  # top-left
    (0, 1, YEARS[1]),  # top-right
    (1, 0, YEARS[2]),  # bottom-left
    (1, 1, YEARS[3]),  # bottom-right
]

TICK_FONTSIZE = 10

# Study-area bounding box from the Sulaiman forest shapefile
shp_path = os.path.join(tif_dir, "Sulaiman_Forest_Boundary.shp")
study_bbox = None
if HAS_SHP and os.path.exists(shp_path):
    try:
        study_bbox = tuple(gpd.read_file(shp_path).total_bounds)  # (minx, miny, maxx, maxy)
    except Exception as e:
        print(f"Shapefile load failed: {e}")

for idx, (row, col, year) in enumerate(positions):
    ax = fig.add_subplot(gs[row, col])
    r = rasters[idx]

    ax.imshow(r["data"], extent=r["extent"], cmap=cmap, norm=norm,
              interpolation="nearest", origin="upper", zorder=2)
    ax.set_xlim(bounds.left, bounds.right)
    ax.set_ylim(bounds.bottom, bounds.top)

    # Study-area bounding box overlay
    if study_bbox is not None:
        sx0, sy0, sx1, sy1 = study_bbox
        ax.add_patch(plt.Rectangle((sx0, sy0), sx1 - sx0, sy1 - sy0,
                                    fill=False, edgecolor="black",
                                    linewidth=1.5, linestyle="-", zorder=15))

    # Satellite imagery basemap behind the data
    basemap_alpha = 0.35 if var_key in ("ndvi", "rvi") else 0.45
    if HAS_BASEMAP:
        try:
            ctx.add_basemap(
                ax, crs=r["crs"],
                source=ctx.providers.Esri.WorldImagery,
                alpha=basemap_alpha, zorder=1, attribution=False,
            )
        except Exception as e:
            print(f"Basemap failed for {year}: {e}")

    # No DMS coordinates on composite panels — just the frame
    ax.set_xticks([])
    ax.set_yticks([])

    for spine in ax.spines.values():
        spine.set_linewidth(0.8)
        spine.set_color("black")

    # Year label inside panel (top-left corner with small padding)
    ax.text(0.03, 0.97, str(year), transform=ax.transAxes,
            fontsize=14, fontweight="bold", ha="left", va="top",
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white",
                      edgecolor="black", linewidth=0.6, alpha=0.92),
            zorder=20)

# ── Bottom annotation strip: N arrow | legend (2 cols) | scale bar ──
strip_left   = PAD_L_IN / fig_w
strip_right  = 1 - PAD_R_IN / fig_w
strip_bottom = PAD_B_IN / fig_h
strip_top    = (PAD_B_IN + BOTTOM_IN) / fig_h
strip_w      = strip_right - strip_left
strip_h      = strip_top - strip_bottom

# Split strip with gaps: N arrow | gap | legend | gap | scale bar
gap_w  = 0.08 * strip_w
na_w   = 0.12 * strip_w
leg_w  = 0.44 * strip_w
sb_w   = 0.28 * strip_w

na_x0  = strip_left
leg_x0 = na_x0 + na_w + gap_w
sb_x0a = leg_x0 + leg_w + gap_w

ax_north  = fig.add_axes([na_x0,  strip_bottom, na_w,  strip_h])
ax_legend = fig.add_axes([leg_x0, strip_bottom, leg_w, strip_h])
ax_scale  = fig.add_axes([sb_x0a, strip_bottom, sb_w,  strip_h])

for a in (ax_north, ax_legend, ax_scale):
    a.set_xlim(0, 1)
    a.set_ylim(0, 1)
    a.axis("off")

# ── North arrow (centered in its own axes; gap separates it from legend) ─
na_x = 0.5
na_y = 0.58       # arrow tip
arrow_len = 0.42
half_w = 0.25

tri_left = plt.Polygon([
    [na_x, na_y],
    [na_x - half_w, na_y - arrow_len],
    [na_x, na_y - arrow_len * 0.8],
], closed=True, facecolor="black", edgecolor="black", linewidth=0.6,
    transform=ax_north.transAxes, zorder=10)
tri_right = plt.Polygon([
    [na_x, na_y],
    [na_x + half_w, na_y - arrow_len],
    [na_x, na_y - arrow_len * 0.8],
], closed=True, facecolor="white", edgecolor="black", linewidth=0.6,
    transform=ax_north.transAxes, zorder=10)
ax_north.add_patch(tri_left)
ax_north.add_patch(tri_right)
ax_north.text(na_x, na_y + 0.04, "N",
              transform=ax_north.transAxes,
              ha="center", va="bottom", fontsize=14, fontweight="bold")

# ── Legend (center of strip, 2 columns) ─────────────────────────────
legend_patches = [mpatches.Patch(facecolor=cfg["colors"][i], edgecolor="black",
                                  linewidth=0.5, label=cfg["labels"][i])
                  for i in range(len(cfg["labels"]))]
leg = ax_legend.legend(
    handles=legend_patches, loc="center", bbox_to_anchor=(0.5, 0.5),
    title="Legend", title_fontsize=13,
    fontsize=13, frameon=True, fancybox=False,
    edgecolor="black", framealpha=1,
    borderpad=0.6, labelspacing=0.5,
    handlelength=1.6, handleheight=1.2,
    ncol=2, columnspacing=1.4,
)
leg.get_frame().set_linewidth(0.8)
leg.get_frame().set_facecolor("white")

# ── Scale bar (right of strip) ──────────────────────────────────────
lat_mid = (bounds.bottom + bounds.top) / 2
km_per_deg_lon = 111.32 * np.cos(np.radians(lat_mid))
ground_width_km = W * km_per_deg_lon

target_km = ground_width_km * 0.5
nice_values = [5, 10, 15, 20, 25, 30, 40, 50]
bar_total_km = nice_values[0]
for v in nice_values:
    if v <= target_km:
        bar_total_km = v
ticks_km = [0, bar_total_km // 4, bar_total_km // 2, bar_total_km]

sb_y = 0.42
sb_x0 = 0.08
sb_len = 0.74
tick_h = 0.09

ax_scale.plot([sb_x0, sb_x0 + sb_len], [sb_y, sb_y],
              color="black", linewidth=1.0,
              transform=ax_scale.transAxes, zorder=5)

for km in ticks_km:
    frac = km / bar_total_km
    x = sb_x0 + frac * sb_len
    ax_scale.plot([x, x], [sb_y - tick_h, sb_y + tick_h],
                  color="black", linewidth=1.0,
                  transform=ax_scale.transAxes, zorder=5)
    ax_scale.text(x, sb_y + tick_h + 0.05, str(km),
                  transform=ax_scale.transAxes,
                  ha="center", va="bottom", fontsize=10)

ax_scale.text(sb_x0 + sb_len + 0.05, sb_y + tick_h + 0.05, "Km",
              transform=ax_scale.transAxes,
              ha="left", va="bottom", fontsize=10.5)

# ── Save ────────────────────────────────────────────────────────────
out_path = os.path.join(out_dir, f"Sulaiman_{var_key}_Composite.png")
plt.savefig(out_path, dpi=DPI, bbox_inches="tight", facecolor="white",
            pad_inches=0.15)
plt.close()
print(f"Composite saved: {out_path} at {DPI} DPI")
