import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import numpy as np, rasterio, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from rasterio.enums import Resampling
import warnings; warnings.filterwarnings('ignore')

BASE = r'D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Claude'
OUT  = r'D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Thesis\Figure_FSI_Validation.png'

# Load rasters
with rasterio.open(f'{BASE}/Sulaiman_5Class_KMeans_Map_10m.tif') as src:
    fsi = src.read(1).astype(float); fsi[fsi<=0] = np.nan

with rasterio.open(f'{BASE}/Sulaiman_DEM_10m.tif') as src:
    dem = src.read(1, out_shape=fsi.shape, resampling=Resampling.bilinear).astype(float)
    dem[dem<=0] = np.nan

with rasterio.open(f'{BASE}/Sulaiman_NDVI_2025_10m.tif') as src:
    ndvi25 = src.read(1, out_shape=fsi.shape, resampling=Resampling.bilinear).astype(float)
    ndvi25[ndvi25<-1] = np.nan

with rasterio.open(f'{BASE}/Sulaiman_NDVI_2019_10m.tif') as src:
    ndvi19 = src.read(1, out_shape=fsi.shape, resampling=Resampling.bilinear).astype(float)
    ndvi19[ndvi19<-1] = np.nan

TIERS   = [1, 2, 3, 4, 5]
LABELS  = ['Tier 1\n(Good)', 'Tier 2\n(Mod. Good)', 'Tier 3\n(Marg. Good)', 'Tier 4\n(Moderate)', 'Tier 5\n(High Sens.)']
COLORS  = ['#2166ac', '#74add1', '#abd9e9', '#fdae61', '#d73027']

# Sample per tier
elev_bt, ndvi25_bt, ndvi19_bt = [], [], []
rng = np.random.default_rng(42)
for tier in TIERS:
    m = (fsi==tier) & np.isfinite(dem) & np.isfinite(ndvi25)
    idx = np.where(m.ravel())[0]
    if len(idx) > 20000: idx = rng.choice(idx, 20000, replace=False)
    elev_bt.append(dem.ravel()[idx])
    ndvi25_bt.append(ndvi25.ravel()[idx])
    m19 = (fsi==tier) & np.isfinite(ndvi19)
    idx19 = np.where(m19.ravel())[0]
    if len(idx19) > 20000: idx19 = rng.choice(idx19, 20000, replace=False)
    ndvi19_bt.append(ndvi19.ravel()[idx19])

elev_means   = [np.mean(v) for v in elev_bt]
ndvi25_means = [np.mean(v) for v in ndvi25_bt]
ndvi19_means = [np.mean(v) for v in ndvi19_bt]
pixel_counts = [int(np.sum(fsi==t)) for t in TIERS]
total_px     = sum(pixel_counts)
pct          = [c/total_px*100 for c in pixel_counts]

# Figure
fig, axes = plt.subplots(1, 3, figsize=(15, 5.5))
fig.suptitle(
    'FSI Tier Validation: Topographic and Spectral Consistency\n'
    'Sulaiman Range, Pakistan  |  Sentinel-1/2 Pipeline  |  n = 750,166 forested pixels',
    fontsize=12, fontweight='bold', y=1.01
)

x = np.arange(len(TIERS))

# Panel A: Elevation boxplots
ax = axes[0]
bp = ax.boxplot(elev_bt, positions=x, widths=0.5, patch_artist=True,
                medianprops=dict(color='black', linewidth=2),
                whiskerprops=dict(linewidth=1.2), capprops=dict(linewidth=1.2),
                flierprops=dict(marker='.', alpha=0.15, markersize=2))
for patch, c in zip(bp['boxes'], COLORS):
    patch.set_facecolor(c)
ax.set_xticks(x); ax.set_xticklabels(LABELS, fontsize=9)
ax.set_ylabel('Elevation (m a.s.l.)', fontsize=10)
ax.set_title('(a) Elevation by FSI Tier', fontsize=11, fontweight='bold')
for i, m in enumerate(elev_means):
    ax.text(i, m+60, f'{int(m)}m', ha='center', va='bottom', fontsize=8, fontweight='bold')
ax.set_ylim(300, 3900)
ax.axhline(np.mean(elev_means), color='grey', ls='--', lw=0.8)
ax.grid(axis='y', alpha=0.3); ax.set_axisbelow(True)
ax.annotate('Tier 5 lowest\nmean elevation\n(1,335 m)',
            xy=(4, elev_means[4]), xytext=(2.8, 700),
            arrowprops=dict(arrowstyle='->', color='darkred', lw=1.5),
            fontsize=8, color='darkred', ha='center')

# Panel B: NDVI 2019 vs 2025
ax = axes[1]
w = 0.28
ax.bar(x - w/2, ndvi19_means, width=w, color=COLORS, alpha=0.5,
       edgecolor='k', linewidth=0.7, label='NDVI 2019 (baseline)')
ax.bar(x + w/2, ndvi25_means, width=w, color=COLORS,
       edgecolor='k', linewidth=0.7, label='NDVI 2025 (end-year)', hatch='//')
ax.set_xticks(x); ax.set_xticklabels(LABELS, fontsize=9)
ax.set_ylabel('Mean NDVI', fontsize=10)
ax.set_title('(b) Mean NDVI by FSI Tier\n(optical saturation paradox)', fontsize=11, fontweight='bold')
for i in range(len(TIERS)):
    ax.text(i-w/2, ndvi19_means[i]+0.004, f'{ndvi19_means[i]:.3f}',
            ha='center', va='bottom', fontsize=7.5)
    ax.text(i+w/2, ndvi25_means[i]+0.004, f'{ndvi25_means[i]:.3f}',
            ha='center', va='bottom', fontsize=7.5)
ax.set_ylim(0.35, 0.67)
ax.legend(fontsize=8, loc='upper left')
ax.grid(axis='y', alpha=0.3); ax.set_axisbelow(True)
ax.annotate('Tier 5 highest NDVI\n= optical saturation:\nstructural decline masked',
            xy=(4, ndvi25_means[4]), xytext=(2.8, 0.62),
            arrowprops=dict(arrowstyle='->', color='red', lw=1.5),
            fontsize=7.5, color='red', ha='center')

# Panel C: Area distribution
ax = axes[2]
bars = ax.bar(x, pct, color=COLORS, edgecolor='k', linewidth=0.7, width=0.6)
ax.set_xticks(x); ax.set_xticklabels(LABELS, fontsize=9)
ax.set_ylabel('% of Total Forested Area', fontsize=10)
ax.set_title('(c) FSI Tier Area Distribution', fontsize=11, fontweight='bold')
for b, p, c in zip(bars, pct, pixel_counts):
    ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.3,
            f'{p:.1f}%\n({c//1000}k px)', ha='center', va='bottom', fontsize=8)
ax.set_ylim(0, 50)
ax.axhline(20, color='grey', ls='--', lw=0.7)
ax.grid(axis='y', alpha=0.3); ax.set_axisbelow(True)
ax.annotate('7.7% High Sensitivity\nca. 5.8 km2 canopy',
            xy=(4, pct[4]), xytext=(2.8, 32),
            arrowprops=dict(arrowstyle='->', color='darkred'),
            fontsize=8, color='darkred', ha='center')

plt.tight_layout()
fig.savefig(OUT, dpi=350, bbox_inches='tight', facecolor='white')
plt.close()
print(f'Saved: {OUT}')

# Stats table
print()
print('=== VALIDATION STATISTICS ===')
tier_labels2 = ['Good', 'Mod. Good', 'Marg. Good', 'Moderate', 'High Sens.']
print(f"{'Tier':<6} {'Label':<12} {'Pixels':>10} {'Area%':>6} {'Elev_m':>7} {'NDVI19':>7} {'NDVI25':>7}")
for i, tier in enumerate(TIERS):
    print(f"{tier:<6} {tier_labels2[i]:<12} {pixel_counts[i]:>10,} {pct[i]:>6.1f} {elev_means[i]:>7.0f} {ndvi19_means[i]:>7.4f} {ndvi25_means[i]:>7.4f}")
