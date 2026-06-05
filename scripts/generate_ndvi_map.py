import numpy as np
import rasterio
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as mticker
from matplotlib.colors import ListedColormap, BoundaryNorm

# ── Config ──────────────────────────────────────────────────────────
INPUT_TIF  = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Claude\Sulaiman_NDVI_2019_10m.tif"
OUTPUT_PNG = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Maps\Sulaiman_NDVI_2019_10m.png"
DPI = 350

# ── Read raster ─────────────────────────────────────────────────────
src = rasterio.open(INPUT_TIF)
data = src.read(1).astype(float)
bounds = src.bounds
extent = [bounds.left, bounds.right, bounds.bottom, bounds.top]
data[data <= 0] = np.nan

W = bounds.right - bounds.left   # ~0.4 deg
H = bounds.top - bounds.bottom   # ~0.4 deg

# ── Classification ──────────────────────────────────────────────────
classes = [0.00, 0.15, 0.30, 0.45, 0.65, 0.87]
colors  = ["#d73027", "#fc8d59", "#fee08b", "#66bd63", "#1a9850"]
labels  = [
    "Very Low (0.00 \u2013 0.15)",
    "Low (0.15 \u2013 0.30)",
    "Moderate (0.30 \u2013 0.45)",
    "High (0.45 \u2013 0.65)",
    "Very High (0.65 \u2013 0.87)",
]
cmap = ListedColormap(colors)
norm = BoundaryNorm(classes, cmap.N)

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

ax.set_xlim(bounds.left, bounds.right)
ax.set_ylim(bounds.bottom, bounds.top)

im = ax.imshow(data, extent=extent, cmap=cmap, norm=norm,
               interpolation="nearest", origin="upper")

# ── Title ───────────────────────────────────────────────────────────
ax.set_title("NDVI \u2014 Sulaiman Range (2019)",
             fontsize=14, fontweight="bold", pad=14)

# ── Ticks on all 4 sides ───────────────────────────────────────────
ax.xaxis.set_major_locator(mticker.MultipleLocator(0.1))
ax.yaxis.set_major_locator(mticker.MultipleLocator(0.1))
ax.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_lon))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_lat))

ax.tick_params(axis="both", which="major", labelsize=7, direction="out",
               length=4, width=0.5,
               top=True, bottom=True, left=True, right=True,
               labeltop=True, labelbottom=True, labelleft=True, labelright=True)

# Border
for spine in ax.spines.values():
    spine.set_linewidth(0.8)
    spine.set_color("black")

# ── Scale bar (bottom-left) ─────────────────────────────────────────
lat_mid = (bounds.bottom + bounds.top) / 2
km_per_deg = 111.32 * np.cos(np.radians(lat_mid))

sb_x0 = bounds.left + 0.02 * W
sb_y  = bounds.bottom + 0.04 * H
bar_h = 0.003

segments_km = [0, 10, 20, 40, 60, 80]
for i in range(len(segments_km) - 1):
    x0 = sb_x0 + segments_km[i] / km_per_deg
    x1 = sb_x0 + segments_km[i + 1] / km_per_deg
    # Clip to data extent
    if x1 > bounds.right:
        break
    fc = "black" if i % 2 == 0 else "white"
    ax.fill_between([x0, x1], sb_y - bar_h, sb_y + bar_h,
                    facecolor=fc, edgecolor="black", linewidth=0.5, zorder=5)
    # Tick label
    if i == 0:
        ax.text(x0, sb_y - bar_h - 0.004, str(segments_km[i]),
                ha="center", va="top", fontsize=5, zorder=5)
    ax.text(x1, sb_y - bar_h - 0.004, str(segments_km[i+1]),
            ha="center", va="top", fontsize=5, zorder=5)

# "Km" label
mid_x = sb_x0 + (min(segments_km[-1], (bounds.right - sb_x0) * km_per_deg) / km_per_deg) / 2
ax.text(mid_x, sb_y - bar_h - 0.013, "Km",
        ha="center", va="top", fontsize=6, fontstyle="italic", zorder=5)

# ── North arrow (bold arrow style like the original) ────────────────
# Old position ~38% from bottom, legend ~6% from bottom
# Halfway ≈ 22% from bottom
na_x = bounds.left + 0.78 * W
na_y_base = bounds.bottom + 0.24 * H
arrow_len = 0.08 * H
half_w = 0.015 * W

# Main north-pointing arrow: two triangles (left=black, right=white)
tri_left = plt.Polygon([
    [na_x, na_y_base + arrow_len],          # tip
    [na_x - half_w, na_y_base],             # bottom-left
    [na_x, na_y_base + arrow_len * 0.2],    # center notch
], closed=True, facecolor="black", edgecolor="black", linewidth=0.6, zorder=10)

tri_right = plt.Polygon([
    [na_x, na_y_base + arrow_len],          # tip
    [na_x + half_w, na_y_base],             # bottom-right
    [na_x, na_y_base + arrow_len * 0.2],    # center notch
], closed=True, facecolor="white", edgecolor="black", linewidth=0.6, zorder=10)

ax.add_patch(tri_left)
ax.add_patch(tri_right)

# "N" above arrow
ax.text(na_x, na_y_base + arrow_len + 0.008, "N",
        ha="center", va="bottom", fontsize=13, fontweight="bold", zorder=10)

# ── Legend ──────────────────────────────────────────────────────────
legend_patches = [mpatches.Patch(facecolor=colors[i], edgecolor="black",
                                  linewidth=0.5, label=labels[i])
                  for i in range(len(labels))]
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
