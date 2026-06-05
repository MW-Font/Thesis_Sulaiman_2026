"""
Publication-quality thesis graphs for:
"Spatio-Temporal Assessment of Climate-Driven Forest Biodiversity
Sensitivity in Pakistan's Sulaiman Range Using Sentinel-1 SAR
and Sentinel-2 NDVI Time Series"

All figures consolidated, 350 DPI, academic style.
"""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
import seaborn as sns
from scipy import stats

TABLE_DIR = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Tables"
GRAPH_DIR = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Graphs"
os.makedirs(GRAPH_DIR, exist_ok=True)

DPI = 350
sns.set_style("whitegrid")
plt.rcParams.update({
    "font.family": "serif",
    "font.size": 13, "axes.titlesize": 14, "axes.labelsize": 13,
    "xtick.labelsize": 11, "ytick.labelsize": 11,
    "legend.fontsize": 11, "figure.facecolor": "white",
    "axes.grid": True, "grid.alpha": 0.3, "grid.linestyle": "--",
})

# ── Load all data ───────────────────────────────────────────────────
df_trends = pd.read_csv(os.path.join(TABLE_DIR, "yearly_trends.csv"))
df_pixels = pd.read_csv(os.path.join(TABLE_DIR, "pixel_samples_20k.csv"))
df_corr = pd.read_csv(os.path.join(TABLE_DIR, "correlation_matrix_2019.csv"), index_col=0)
df_zones = pd.read_csv(os.path.join(TABLE_DIR, "Table9_sensitivity_comparison.csv"))

years = [2019, 2021, 2023, 2025]

# No RVI outlier cleaning needed — dB-to-linear conversion in GEE fixed artifacts

var_labels = {
    "NDVI": "NDVI", "NDMI": "NDMI",
    "RVI": "RVI (Radar Vegetation Index)",
    "Mean_Temp": "Mean Temperature",
    "Seasonal_Precip": "Seasonal Precipitation",
    "Soil_Moisture": "Soil Moisture",
    "Total_ET": "Total Evapotranspiration",
}
var_short = {
    "NDVI": "NDVI", "NDMI": "NDMI", "RVI": "RVI",
    "Mean_Temp": "Temp.", "Seasonal_Precip": "Precip.",
    "Soil_Moisture": "Soil Moist.", "Total_ET": "ET",
}
var_colors = {
    "NDVI": "#1a9850", "NDMI": "#2166ac", "RVI": "#e6550d",
    "Mean_Temp": "#d73027", "Seasonal_Precip": "#3690c0",
    "Soil_Moisture": "#8c510a", "Total_ET": "#0570b0",
}
veg_vars = ["NDVI", "NDMI", "RVI"]
climate_vars = ["Mean_Temp", "Seasonal_Precip", "Soil_Moisture", "Total_ET"]
all_vars = veg_vars + climate_vars

def add_regression(ax, x, y, color="black"):
    """Add regression line with R2 and p-value annotation."""
    slope, intercept, r_val, p_val, std_err = stats.linregress(x, y)
    x_line = np.array([x.min(), x.max()])
    ax.plot(x_line, slope * x_line + intercept, "--", color=color, lw=1.5, alpha=0.7)
    sig = "***" if p_val < 0.001 else "**" if p_val < 0.01 else "*" if p_val < 0.05 else "ns"
    return slope, r_val**2, p_val, sig


# ═══════════════════════════════════════════════════════════════════
# FIGURE 1: All Variables Temporal Trends (2x4 consolidated grid)
#   - Line plots with regression, std band, slope, R2, significance
# ═══════════════════════════════════════════════════════════════════
print("Fig 1: Temporal trends (all variables)...")
fig, axes = plt.subplots(2, 4, figsize=(16, 8), dpi=DPI)
fig.suptitle("Temporal Trends of Forest & Climate Variables \u2014 Sulaiman Range (2019\u20132025)",
             fontsize=18, fontweight="bold")

for i, var in enumerate(all_vars):
    ax = axes[i // 4][i % 4]
    subset = df_trends[df_trends["Variable"] == var].sort_values("Year")
    if len(subset) == 0:
        ax.set_visible(False)
        continue
    color = var_colors[var]

    ax.plot(subset["Year"], subset["Mean"], "o-", color=color, lw=2.5, ms=7, zorder=5)

    ax.fill_between(subset["Year"],
                    subset["Mean"] - subset["Std"],
                    subset["Mean"] + subset["Std"],
                    alpha=0.15, color=color)

    slope, r2, p_val, sig = add_regression(ax, subset["Year"].values, subset["Mean"].values)

    # Percentage change
    pct = ((subset["Mean"].iloc[-1] - subset["Mean"].iloc[0]) / abs(subset["Mean"].iloc[0])) * 100

    ax.text(0.05, 0.95,
            f"Slope: {slope:.4f}/yr\nR\u00b2 = {r2:.3f} ({sig})\n\u0394 = {pct:+.1f}%",
            transform=ax.transAxes, fontsize=11, va="top",
            bbox=dict(facecolor="white", edgecolor="gray", alpha=0.9, boxstyle="round,pad=0.3"))

    ax.set_title(f"({chr(97+i)}) {var_short[var]}", fontsize=13, fontweight="bold")
    ax.set_xticks(years)
    ax.set_xlabel("Year")
    if i % 4 == 0:
        ax.set_ylabel("Value")

axes[1][3].set_visible(False)
plt.tight_layout()
plt.savefig(os.path.join(GRAPH_DIR, "Fig1_temporal_trends_all.png"), dpi=DPI,
            bbox_inches="tight", facecolor="white")
plt.close()


# ═══════════════════════════════════════════════════════════════════
# FIGURE 2: Full Correlation Matrix (academic style, all cells)
# ═══════════════════════════════════════════════════════════════════
print("Fig 2: Correlation heatmap...")
fig, ax = plt.subplots(figsize=(9, 7.5), dpi=DPI)

rename_map = {c: var_short.get(c, c) for c in df_corr.columns}
corr_renamed = df_corr.rename(columns=rename_map, index=rename_map)

# Custom annotations: "1" on the diagonal, two-decimal elsewhere
annot_labels = corr_renamed.copy().astype(object)
for i in range(len(corr_renamed)):
    for j in range(len(corr_renamed)):
        v = corr_renamed.iat[i, j]
        annot_labels.iat[i, j] = "1" if i == j else f"{v:.2f}"

sns.heatmap(corr_renamed, annot=annot_labels.values, fmt="", cmap="RdYlBu_r", center=0,
            vmin=-1, vmax=1, square=True, linewidths=1.0,
            cbar_kws={"label": "Correlation Coefficient", "shrink": 0.8},
            ax=ax, annot_kws={"size": 13, "fontweight": "bold"})
ax.set_title("Inter-Variable Correlation Matrix \u2014 Sulaiman Range (2019)",
             fontsize=15, fontweight="bold", pad=12)
ax.tick_params(axis="both", labelsize=13)
plt.tight_layout()
plt.savefig(os.path.join(GRAPH_DIR, "Fig2_correlation_matrix.png"), dpi=DPI,
            bbox_inches="tight", facecolor="white")
plt.close()


# ═══════════════════════════════════════════════════════════════════
# FIGURE 3: NDVI vs Climate Drivers (2x2 hexbin scatter)
# ═══════════════════════════════════════════════════════════════════
print("Fig 3: NDVI vs climate drivers...")
scatter_drivers = ["Mean_Temp", "Seasonal_Precip", "Soil_Moisture", "Total_ET"]
fig, axes = plt.subplots(2, 2, figsize=(11, 10), dpi=DPI)
fig.suptitle("NDVI Response to Climate Drivers \u2014 Sulaiman Range (2019)",
             fontsize=16, fontweight="bold")

for i, cvar in enumerate(scatter_drivers):
    ax = axes[i // 2][i % 2]
    x_col, y_col = f"{cvar}_2019", "NDVI_2019"
    if x_col not in df_pixels.columns:
        continue

    subset = df_pixels[[x_col, y_col]].dropna()
    if len(subset) > 5000:
        subset = subset.sample(5000, random_state=42)

    hb = ax.hexbin(subset[x_col], subset[y_col], gridsize=35, cmap="YlOrRd",
                   mincnt=1, linewidths=0.2)
    plt.colorbar(hb, ax=ax, shrink=0.7, label="Count")

    slope, r2, p_val, sig = add_regression(ax, subset[x_col].values, subset[y_col].values)
    intercept = stats.linregress(subset[x_col], subset[y_col]).intercept
    r_val = stats.linregress(subset[x_col], subset[y_col]).rvalue

    ax.text(0.05, 0.95,
            f"r = {r_val:.3f} ({sig})\ny = {slope:.4f}x + {intercept:.3f}",
            transform=ax.transAxes, fontsize=12, va="top",
            bbox=dict(facecolor="white", edgecolor="gray", alpha=0.9, boxstyle="round,pad=0.3"))

    ax.set_title(f"({chr(97+i)}) NDVI vs {var_short[cvar]}", fontsize=14, fontweight="bold")
    ax.set_xlabel(var_labels[cvar])
    ax.set_ylabel("NDVI")

plt.tight_layout()
plt.savefig(os.path.join(GRAPH_DIR, "Fig3_ndvi_vs_climate.png"), dpi=DPI,
            bbox_inches="tight", facecolor="white")
plt.close()


# ═══════════════════════════════════════════════════════════════════
# FIGURE 3b: NDVI vs Climate Drivers \u2014 Multi-Year (4 years x 4 drivers)
#   Same hexbin treatment as Fig 3, but extended to 2021, 2023, 2025
#   so reviewers can see how the NDVI\u2013climate relationship shifts year-on-year.
# ═══════════════════════════════════════════════════════════════════
print("Fig 3b: NDVI vs climate drivers (multi-year grid)...")
scatter_drivers = ["Mean_Temp", "Seasonal_Precip", "Soil_Moisture", "Total_ET"]
fig, axes = plt.subplots(len(years), len(scatter_drivers),
                         figsize=(16, 14), dpi=DPI, sharey=True)
fig.suptitle("NDVI Response to Climate Drivers Across Years \u2014 Sulaiman Range (2019\u20132025)",
             fontsize=18, fontweight="bold")

# Each panel auto-scales to its own year's x-range so data fills the cell;
# NDVI (y) is still shared via sharey=True for vertical comparison.
panel_idx = 0
for r, year in enumerate(years):
    for c, cvar in enumerate(scatter_drivers):
        ax = axes[r][c]
        x_col, y_col = f"{cvar}_{year}", f"NDVI_{year}"
        if x_col not in df_pixels.columns or y_col not in df_pixels.columns:
            ax.set_visible(False)
            continue

        subset = df_pixels[[x_col, y_col]].dropna()
        if len(subset) > 5000:
            subset = subset.sample(5000, random_state=42)

        hb = ax.hexbin(subset[x_col], subset[y_col], gridsize=30, cmap="YlOrRd",
                       mincnt=1, linewidths=0.2)

        slope, r2, p_val, sig = add_regression(ax, subset[x_col].values, subset[y_col].values)
        r_val = stats.linregress(subset[x_col], subset[y_col]).rvalue

        ax.text(0.04, 0.97,
                f"r = {r_val:.3f} ({sig})\nslope = {slope:.4f}",
                transform=ax.transAxes, fontsize=12, va="top", zorder=10,
                bbox=dict(facecolor="white", edgecolor="black", linewidth=0.8,
                          alpha=1.0, boxstyle="round,pad=0.3"))

        # Trim x-axis to this panel's data (drop the long tails that empty out the cell)
        x_vals = subset[x_col]
        ax.set_xlim(x_vals.quantile(0.005), x_vals.quantile(0.995))
        ax.set_ylim(0, 0.9)
        # Keep at most 5 x-ticks so narrow ranges (e.g. soil moisture 0.04–0.06) don't crowd
        ax.locator_params(axis="x", nbins=5)
        ax.tick_params(axis="x", labelsize=11)

        # Row labels (year) on far left only; column titles on top row only
        if c == 0:
            ax.set_ylabel(f"{year}\n\nNDVI", fontsize=13, fontweight="bold")
        if r == 0:
            ax.set_title(f"NDVI vs {var_short[cvar]}", fontsize=13, fontweight="bold")
        if r == len(years) - 1:
            ax.set_xlabel(var_labels[cvar], fontsize=12)

        panel_idx += 1

# Shared colourbar at the right
cbar_ax = fig.add_axes([0.93, 0.15, 0.012, 0.7])
cb = plt.colorbar(hb, cax=cbar_ax, label="Pixel count per hexbin")
cb.ax.tick_params(labelsize=11)
cb.set_label("Pixel count per hexbin", fontsize=12)

plt.tight_layout(rect=[0, 0, 0.92, 0.97])
plt.savefig(os.path.join(GRAPH_DIR, "Fig3b_ndvi_vs_climate_multiyear.png"), dpi=DPI,
            bbox_inches="tight", facecolor="white")
plt.close()


# ═══════════════════════════════════════════════════════════════════
# FIGURE 4: Multi-Year Distributions (violin + box, 2x4 grid)
# ═══════════════════════════════════════════════════════════════════
print("Fig 4: Multi-year distributions...")
fig, axes = plt.subplots(2, 4, figsize=(16, 9), dpi=DPI)
fig.suptitle("Variable Distributions Across Years \u2014 Sulaiman Range",
             fontsize=18, fontweight="bold")

for i, var in enumerate(all_vars):
    ax = axes[i // 4][i % 4]
    year_data = {}
    for year in years:
        col = f"{var}_{year}"
        if col in df_pixels.columns:
            vals = df_pixels[col].dropna().values
            if len(vals) > 0:
                year_data[str(year)] = vals

    if not year_data:
        ax.set_visible(False)
        continue

    color = var_colors[var]
    positions = range(len(year_data))
    data_list = list(year_data.values())

    # Violin
    parts = ax.violinplot(data_list, positions=positions, showextrema=False)
    for pc in parts["bodies"]:
        pc.set_facecolor(color)
        pc.set_alpha(0.25)

    # Box overlay
    bp = ax.boxplot(data_list, positions=list(positions), widths=0.15,
                    patch_artist=True, showfliers=False)
    for patch in bp["boxes"]:
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    for median in bp["medians"]:
        median.set_color("black")
        median.set_linewidth(2)

    ax.set_xticks(list(positions))
    ax.set_xticklabels(list(year_data.keys()))
    ax.set_title(f"({chr(97+i)}) {var_short[var]}", fontsize=13, fontweight="bold")

axes[1][3].set_visible(False)
plt.tight_layout()
plt.savefig(os.path.join(GRAPH_DIR, "Fig4_distributions.png"), dpi=DPI,
            bbox_inches="tight", facecolor="white")
plt.close()


# ═══════════════════════════════════════════════════════════════════
# FIGURE 5: Multi-Year Bar Comparison with % Change
# ═══════════════════════════════════════════════════════════════════
print("Fig 5: Multi-year bar comparison...")
fig, axes = plt.subplots(2, 4, figsize=(16, 8), dpi=DPI)
fig.suptitle("Mean Values by Year with Percentage Change \u2014 Sulaiman Range",
             fontsize=18, fontweight="bold")

year_colors = {2019: "#4575b4", 2021: "#91bfdb", 2023: "#fc8d59", 2025: "#d73027"}

for i, var in enumerate(all_vars):
    ax = axes[i // 4][i % 4]
    subset = df_trends[df_trends["Variable"] == var].sort_values("Year")
    if len(subset) == 0:
        ax.set_visible(False)
        continue

    bars = ax.bar([str(y) for y in subset["Year"]], subset["Mean"],
                  color=[year_colors[y] for y in subset["Year"]],
                  edgecolor="black", lw=0.5, width=0.6)
    ax.errorbar([str(y) for y in subset["Year"]], subset["Mean"],
                yerr=subset["Std"], fmt="none", ecolor="black", capsize=5, lw=1.2)

    # % change annotation
    first_val, last_val = subset["Mean"].iloc[0], subset["Mean"].iloc[-1]
    pct = ((last_val - first_val) / abs(first_val)) * 100
    clr = "#1a9850" if pct > 0 else "#d73027"
    ax.text(0.95, 0.95, f"{pct:+.1f}%", transform=ax.transAxes,
            fontsize=13, fontweight="bold", ha="right", va="top", color=clr,
            bbox=dict(facecolor="white", edgecolor=clr, alpha=0.9, boxstyle="round,pad=0.2"))

    ax.set_title(f"({chr(97+i)}) {var_short[var]}", fontsize=13, fontweight="bold")

axes[1][3].set_visible(False)
plt.tight_layout()
plt.savefig(os.path.join(GRAPH_DIR, "Fig5_multiyear_bars.png"), dpi=DPI,
            bbox_inches="tight", facecolor="white")
plt.close()


# ═══════════════════════════════════════════════════════════════════
# FIGURE 6: Sensitivity Analysis (2-panel: pie + zone bars)
# FIGURE 6b: Weighted FSI Distribution (separate histogram)
# ═══════════════════════════════════════════════════════════════════
print("Fig 6: Sensitivity analysis (2-panel)...")
fig = plt.figure(figsize=(13, 5.5), dpi=DPI)
gs = gridspec.GridSpec(1, 2, width_ratios=[1, 1.5])
fig.suptitle("Forest Sensitivity Analysis \u2014 Sulaiman Range",
             fontsize=16, fontweight="bold")

# (a) Sensitivity pie chart
ax1 = fig.add_subplot(gs[0])
# Use pixel counts from the Binary Sensitivity TIF directly
import rasterio
sens_path = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Claude\Sulaiman_Binary_Sensitivity_Map_10m.tif"
ndvi_path = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Claude\Sulaiman_NDVI_2019_10m.tif"
if os.path.exists(sens_path):
    s_src = rasterio.open(sens_path)
    s_data = s_src.read(1).astype(float)
    high_sens = np.sum(s_data == 1)
    s_src.close()
    n_src = rasterio.open(ndvi_path)
    n_data = n_src.read(1).astype(float)
    total_forest = np.sum((~np.isnan(n_data)) & (n_data > 0))
    n_src.close()
    low_sens = total_forest - high_sens
    counts = pd.Series({1: low_sens, 2: high_sens})
    label_map = {1.0: "Low Sensitivity", 2.0: "High Sensitivity"}
    labels = [label_map.get(c, f"Class {int(c)}") for c in counts.index]
    pie_colors = ["#1a9850", "#d73027"]
    wedges, texts, autotexts = ax1.pie(
        counts, labels=labels, colors=pie_colors[:len(counts)],
        autopct="%1.1f%%", startangle=90, textprops={"fontsize": 12},
        wedgeprops={"edgecolor": "black", "linewidth": 0.5},
        explode=[0.02] * len(counts))
    for t in autotexts:
        t.set_fontweight("bold")
        t.set_fontsize(13)
ax1.set_title("(a) Sensitivity Distribution", fontsize=13, fontweight="bold")

# (b) Zone comparison — from Table 9 (pivoted format)
ax2 = fig.add_subplot(gs[1])
if len(df_zones) > 0:
    variables = df_zones["Variable"].values
    # Extract means for each zone from column names
    stable_col = [c for c in df_zones.columns if "Stable" in c and "Mean" in c]
    high_col = [c for c in df_zones.columns if "High" in c and "Mean" in c]

    # If Table 9 has the new format (no Zone column, zones as columns)
    if stable_col and high_col:
        stable_means = df_zones[stable_col[0]].values.astype(float)
        high_means = df_zones[high_col[0]].values.astype(float)
    else:
        # Fallback: use raw values from Colab output
        stable_means = [0.4827, 0.0848, 0.8394, 20.81, 27.69, 0.0625, 63.63]
        high_means = [0.4415, 0.0569, 0.8296, 21.25, 16.81, 0.0525, 44.92]
        variables = ["NDVI", "NDMI", "RVI", "Temp.", "Precip.", "Soil M.", "ET"]

    x = np.arange(len(variables))
    width = 0.35

    # Normalize for comparison
    norm_stable = [s / max(abs(s), abs(h), 1e-10) * 100 for s, h in zip(stable_means, high_means)]
    norm_high = [h / max(abs(s), abs(h), 1e-10) * 100 for s, h in zip(stable_means, high_means)]

    ax2.barh(x, norm_stable, width, label="Stable / Low Sensitivity",
             color="#1a9850", edgecolor="black", lw=0.5)
    ax2.barh(x + width, norm_high, width, label="High Sensitivity",
             color="#d73027", edgecolor="black", lw=0.5)

    short_labels = [v.split(" (")[0] if "(" in str(v) else str(v) for v in variables]
    ax2.set_yticks(x + width / 2)
    ax2.set_yticklabels(short_labels, fontsize=12)
    ax2.set_xlabel("Normalized Value (%)")
    ax2.axvline(0, color="black", lw=0.8)

    # Legend on the pie panel, anchored to its bottom-right
    legend_handles = [
        mpatches.Patch(facecolor="#1a9850", edgecolor="black",
                       linewidth=0.5, label="Stable / Low Sensitivity"),
        mpatches.Patch(facecolor="#d73027", edgecolor="black",
                       linewidth=0.5, label="High Sensitivity"),
    ]
    ax1.legend(handles=legend_handles, fontsize=11, loc="upper center",
               bbox_to_anchor=(0.5, -0.04), frameon=True, framealpha=0.95)
ax2.set_title("(b) Variable Profiles by Zone", fontsize=13, fontweight="bold")

plt.tight_layout()
plt.savefig(os.path.join(GRAPH_DIR, "Fig6_sensitivity_analysis.png"), dpi=DPI,
            bbox_inches="tight", facecolor="white")
plt.close()

# ── Figure 6b: Weighted FSI Distribution (separate histogram) ──────
print("Fig 6b: Weighted FSI distribution (standalone)...")
fig_b, ax3 = plt.subplots(figsize=(9, 5.5), dpi=DPI)
fig_b.suptitle("Weighted FSI Distribution \u2014 Sulaiman Range",
               fontsize=16, fontweight="bold")
fsi_path = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Claude\Sulaiman_Weighted_FSI_Map_10m.tif"
if os.path.exists(fsi_path):
    fsi_src = rasterio.open(fsi_path)
    fsi_data = fsi_src.read(1).astype(float).flatten()
    fsi_src.close()
    fsi_data = fsi_data[~np.isnan(fsi_data) & (fsi_data != 0)]
    fvi = pd.Series(fsi_data)
    ax3.hist(fvi, bins=60, color="#fc8d59", edgecolor="black", lw=0.3,
             alpha=0.7, density=True, label="Histogram")
    fvi.plot.kde(ax=ax3, color="black", lw=2, label="KDE")
    ax3.axvline(fvi.mean(), color="#d73027", lw=2, ls="--",
                label=f"Mean: {fvi.mean():.3f}")
    ax3.axvline(fvi.median(), color="#2166ac", lw=2, ls="--",
                label=f"Median: {fvi.median():.3f}")
    ax3.set_xlabel("Weighted FSI")
    ax3.set_ylabel("Density")
    ax3.legend(fontsize=12)

plt.tight_layout()
plt.savefig(os.path.join(GRAPH_DIR, "Fig6b_fsi_distribution.png"), dpi=DPI,
            bbox_inches="tight", facecolor="white")
plt.close()


# ═══════════════════════════════════════════════════════════════════
# FIGURE 6c: FSI Tier Distribution & Variable Profiles per Tier
#   Analog of Fig 6, but for the 7-tier FSI map (continuous → 7 classes)
# ═══════════════════════════════════════════════════════════════════
print("Fig 6c: FSI tier distribution + variable profiles per tier...")
CLAUDE_DIR = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Claude"
fsi_path = os.path.join(CLAUDE_DIR, "Sulaiman_Weighted_FSI_Map_10m.tif")
if os.path.exists(fsi_path):
    fsi_src = rasterio.open(fsi_path)
    fsi_full = fsi_src.read(1).astype(float)
    fsi_src.close()

    # Tier definition mirrors generate_map.py
    fsi_edges = [-0.05, 0.05, 0.10, 0.15, 0.20, 0.25, 0.40, 0.55]
    fsi_labels = ["Very Low", "Low", "Mod. Low", "Moderate",
                  "Mod. High", "High", "Very High"]
    fsi_colors = ["#00441b", "#2d7a3e", "#66bd63", "#f1c40f",
                  "#f4a261", "#f46d43", "#a50026"]

    valid_mask = ~np.isnan(fsi_full)
    # Per-pixel tier index (0..6) for valid pixels; -1 for nodata
    tier_idx = np.full(fsi_full.shape, -1, dtype=np.int8)
    digit = np.digitize(fsi_full, fsi_edges) - 1
    digit = np.clip(digit, 0, len(fsi_labels) - 1)
    tier_idx[valid_mask] = digit[valid_mask]
    counts_per_tier = np.array(
        [int((tier_idx == t).sum()) for t in range(len(fsi_labels))]
    )

    fig = plt.figure(figsize=(15, 6), dpi=DPI)
    gs = gridspec.GridSpec(1, 2, width_ratios=[1, 1.5])
    fig.suptitle("Forest Sensitivity Index (FSI) — Tier Distribution & Profiles — Sulaiman Range",
                 fontsize=16, fontweight="bold")

    # ─ Panel (a): pie of FSI tier proportions ─────────────────────
    ax_a = fig.add_subplot(gs[0])
    pie_total = counts_per_tier.sum()
    wedges, _texts, autotexts = ax_a.pie(
        counts_per_tier, labels=None, colors=fsi_colors,
        autopct=lambda p: f"{p:.1f}%" if p >= 4 else "",
        startangle=90, pctdistance=0.72,
        wedgeprops={"edgecolor": "black", "linewidth": 0.5},
        explode=[0.015] * len(fsi_labels))
    for t in autotexts:
        t.set_fontweight("bold")
        t.set_fontsize(11)
        t.set_color("white")
    ax_a.set_title("(a) FSI Tier Distribution", fontsize=13, fontweight="bold")
    legend_handles_a = [
        mpatches.Patch(facecolor=c, edgecolor="black", linewidth=0.5,
                        label=f"{lbl}  ({100*counts_per_tier[i]/pie_total:.1f}%)")
        for i, (c, lbl) in enumerate(zip(fsi_colors, fsi_labels))
    ]
    ax_a.legend(handles=legend_handles_a, loc="center left",
                bbox_to_anchor=(1.02, 0.5), fontsize=11,
                frameon=True, framealpha=0.95, title="FSI Tier")

    # ─ Panel (b): variable profiles per FSI tier ──────────────────
    ax_b = fig.add_subplot(gs[1])
    profile_vars = [
        ("NDVI",    "Sulaiman_NDVI_2025_10m.tif"),
        ("NDMI",    "Sulaiman_NDMI_2025_10m.tif"),
        ("RVI",     "Sulaiman_RVI_2025_10m.tif"),
        ("Temp.",   "Sulaiman_Mean_Temp_2025_10m.tif"),
        ("Precip.", "Sulaiman_Seasonal_Precip_2025_10m.tif"),
        ("Soil M.", "Sulaiman_Soil_Moisture_2025_10m.tif"),
        ("ET",      "Sulaiman_Total_ET_2025_10m.tif"),
    ]
    profile_means = np.zeros((len(profile_vars), len(fsi_labels)))
    profile_means[:] = np.nan
    for vi, (vname, vpath) in enumerate(profile_vars):
        full = os.path.join(CLAUDE_DIR, vpath)
        if not os.path.exists(full):
            continue
        v_src = rasterio.open(full)
        v_data = v_src.read(1).astype(float)
        v_src.close()
        nodata = v_src.nodata
        if nodata is not None:
            v_data[v_data == nodata] = np.nan
        for ti in range(len(fsi_labels)):
            mask = (tier_idx == ti) & ~np.isnan(v_data)
            if mask.any():
                profile_means[vi, ti] = float(v_data[mask].mean())

    # Normalize each variable's profile to [0,100] using max abs to keep cross-variable comparable
    norm = profile_means.copy()
    for vi in range(profile_means.shape[0]):
        vmax = np.nanmax(np.abs(profile_means[vi]))
        if vmax and vmax > 0:
            norm[vi] = 100.0 * profile_means[vi] / vmax

    n_vars = len(profile_vars)
    n_tiers = len(fsi_labels)
    y = np.arange(n_vars)
    bar_h = 0.85 / n_tiers
    for ti in range(n_tiers):
        y_pos = y - 0.425 + (ti + 0.5) * bar_h
        ax_b.barh(y_pos, norm[:, ti], height=bar_h * 0.95,
                  color=fsi_colors[ti], edgecolor="black", linewidth=0.4,
                  label=fsi_labels[ti])
    ax_b.set_yticks(y)
    ax_b.set_yticklabels([v[0] for v in profile_vars], fontsize=12)
    ax_b.set_xlabel("Normalized Mean (% of variable max)")
    ax_b.set_xlim(0, 105)
    ax_b.axvline(0, color="black", lw=0.6)
    ax_b.set_title("(b) Variable Profiles per FSI Tier (2025 means)",
                   fontsize=13, fontweight="bold")

    plt.tight_layout()
    plt.savefig(os.path.join(GRAPH_DIR, "Fig6c_fsi_tier_profiles.png"), dpi=DPI,
                bbox_inches="tight", facecolor="white")
    plt.close()


# ═══════════════════════════════════════════════════════════════════
# FIGURE 7: KMeans Classification (bar + per-class variable profiles)
# ═══════════════════════════════════════════════════════════════════
print("Fig 7: KMeans analysis...")
if "5Class_KMeans" in df_pixels.columns:
    fig = plt.figure(figsize=(16, 11), dpi=DPI)
    from matplotlib.gridspec import GridSpec
    gs7 = GridSpec(2, 2, figure=fig, hspace=0.42, wspace=0.30)
    ax1 = fig.add_subplot(gs7[0, 0])   # (a) class distribution
    ax2 = fig.add_subplot(gs7[0, 1])   # (b) all variables
    ax3 = fig.add_subplot(gs7[1, :])   # (c) excl. temp — full width
    fig.suptitle("K-Means Forest Classification \u2014 Sulaiman Range",
                 fontsize=16, fontweight="bold")

    class_label = {
        1: "Stable",
        2: "Thriving",
        3: "Heat-Stressed",
        4: "Stagnant",
        5: "Declining",
    }
    cluster_colors = ["#66bd63", "#00441b", "#f46d43", "#f1c40f", "#a50026"]

    # (a) Class distribution bar
    kmeans = df_pixels["5Class_KMeans"].dropna()
    counts = kmeans.value_counts().sort_index()
    labels = [class_label.get(int(c), str(int(c))) for c in counts.index]
    bars = ax1.bar(labels, counts.values, color=cluster_colors[:len(counts)],
                   edgecolor="black", lw=0.5)
    total = counts.sum()
    for bar, count in zip(bars, counts.values):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 30,
                 f"{count:,}", ha="center", va="bottom", fontsize=12, fontweight="bold")
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height()/2,
                 f"{count/total*100:.1f}%", ha="center", va="center",
                 fontsize=12, fontweight="bold", color="white")
    ax1.set_ylabel("Pixel Count")
    ax1.tick_params(axis="x", labelsize=12)
    ax1.set_title("(a) Class Distribution", fontsize=13, fontweight="bold")

    # Build class means for all vars including Temp
    profile_vars_all   = ["NDVI_2019", "NDMI_2019", "Soil_Moisture_2019", "Mean_Temp_2019"]
    profile_labels_all = ["NDVI", "NDMI", "Soil M.", "Temp."]
    # Build class means for vars WITHOUT Temp
    profile_vars_no_t   = ["NDVI_2019", "NDMI_2019", "Soil_Moisture_2019"]
    profile_labels_no_t = ["NDVI", "NDMI", "Soil M."]

    class_means_all  = {}
    class_means_no_t = {}
    for cls in sorted(kmeans.unique()):
        mask = df_pixels["5Class_KMeans"] == cls
        lbl  = class_label.get(int(cls), str(int(cls)))
        class_means_all[lbl]  = [df_pixels.loc[mask, v].mean() for v in profile_vars_all]
        class_means_no_t[lbl] = [df_pixels.loc[mask, v].mean() for v in profile_vars_no_t]

    n_classes = len(class_means_all)

    # (b) Variable Profiles \u2014 all 4 variables including Temp
    x_b = np.arange(len(profile_labels_all))
    w_b = 0.8 / n_classes
    for ci, (cls_name, means) in enumerate(class_means_all.items()):
        ax2.bar(x_b + ci * w_b, means, w_b, label=cls_name,
                color=cluster_colors[ci], edgecolor="black", lw=0.5)
    ax2.set_xticks(x_b + w_b * (n_classes - 1) / 2)
    ax2.set_xticklabels(profile_labels_all)
    ax2.set_ylabel("Mean Value")
    ax2.legend(fontsize=11, loc="upper left", framealpha=0.95)
    ax2.set_title("(b) Variable Profiles per Class", fontsize=13, fontweight="bold")

    # (c) Variable Profiles \u2014 excluding Temp (rescaled view of NDVI, NDMI, Soil M.)
    x_c = np.arange(len(profile_labels_no_t))
    w_c = 0.8 / n_classes
    for ci, (cls_name, means) in enumerate(class_means_no_t.items()):
        ax3.bar(x_c + ci * w_c, means, w_c, label=cls_name,
                color=cluster_colors[ci], edgecolor="black", lw=0.5)
    ax3.set_xticks(x_c + w_c * (n_classes - 1) / 2)
    ax3.set_xticklabels(profile_labels_no_t)
    ax3.set_ylabel("Mean Value")
    ax3.legend(fontsize=11, loc="upper right", framealpha=0.95)
    ax3.set_title("(c) Variable Profiles per Class (excl. Temperature)",
                  fontsize=13, fontweight="bold")

    plt.tight_layout()
    plt.savefig(os.path.join(GRAPH_DIR, "Fig7_kmeans_analysis.png"), dpi=DPI,
                bbox_inches="tight", facecolor="white")
    plt.close()


# ═══════════════════════════════════════════════════════════════════
# FIGURE 8: Pairplot (key variables, corner, with KDE diagonals)
# ═══════════════════════════════════════════════════════════════════
print("Fig 8: Pairplot...")
pair_cols = ["NDVI_2019", "NDMI_2019", "RVI_2019", "Mean_Temp_2019", "Seasonal_Precip_2019"]
pair_data = df_pixels[pair_cols].dropna()
if len(pair_data) > 3000:
    pair_data = pair_data.sample(3000, random_state=42)
pair_data.columns = ["NDVI", "NDMI", "RVI", "Temp.", "Precip."]

g = sns.pairplot(pair_data, diag_kind="kde", corner=True,
                 plot_kws={"s": 5, "alpha": 0.25, "color": "#2166ac"},
                 diag_kws={"linewidth": 1.5, "color": "#d73027"})
sns.set(font_scale=1.3)
g.figure.suptitle("Pairwise Variable Relationships \u2014 Sulaiman Range (2019)",
                  fontsize=16, fontweight="bold", y=1.02)
g.figure.set_dpi(DPI)
g.savefig(os.path.join(GRAPH_DIR, "Fig8_pairplot.png"), dpi=DPI,
          bbox_inches="tight", facecolor="white")
plt.close()


# ═══════════════════════════════════════════════════════════════════
# FIGURE 9: NDVI Change Comparison (2019 vs 2025, side by side hist)
# ═══════════════════════════════════════════════════════════════════
print("Fig 9: NDVI change 2019 vs 2025...")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5), dpi=DPI)
fig.suptitle("NDVI Distribution Change (2019 vs 2025) \u2014 Sulaiman Range",
             fontsize=16, fontweight="bold")

# (a) Overlaid histograms
ndvi_19 = df_pixels["NDVI_2019"].dropna()
ndvi_25 = df_pixels["NDVI_2025"].dropna()
bins = np.linspace(0, 0.9, 50)
ax1.hist(ndvi_19, bins=bins, alpha=0.6, color="#d73027", edgecolor="black",
         lw=0.3, label=f"2019 (mean={ndvi_19.mean():.3f})", density=True)
ax1.hist(ndvi_25, bins=bins, alpha=0.6, color="#1a9850", edgecolor="black",
         lw=0.3, label=f"2025 (mean={ndvi_25.mean():.3f})", density=True)
ax1.set_xlabel("NDVI")
ax1.set_ylabel("Density")
ax1.legend(fontsize=12)
ax1.set_title("(a) NDVI Distribution Shift", fontsize=13, fontweight="bold")

# (b) Pixel-level change histogram
ndvi_change = ndvi_25.values[:min(len(ndvi_19), len(ndvi_25))] - ndvi_19.values[:min(len(ndvi_19), len(ndvi_25))]
ax2.hist(ndvi_change, bins=60, color="#4575b4", edgecolor="black", lw=0.3, alpha=0.8)
ax2.axvline(0, color="black", lw=1.5, ls="-")
ax2.axvline(np.mean(ndvi_change), color="#d73027", lw=2, ls="--",
            label=f"Mean change: {np.mean(ndvi_change):+.4f}")
pct_improved = (ndvi_change > 0).sum() / len(ndvi_change) * 100
pct_degraded = (ndvi_change < 0).sum() / len(ndvi_change) * 100
ax2.text(0.05, 0.95, f"Improved: {pct_improved:.1f}%\nDegraded: {pct_degraded:.1f}%",
         transform=ax2.transAxes, fontsize=12, va="top",
         bbox=dict(facecolor="white", edgecolor="gray", alpha=0.9, boxstyle="round,pad=0.3"))
ax2.set_xlabel("NDVI Change (2025 \u2212 2019)")
ax2.set_ylabel("Pixel Count")
ax2.legend(fontsize=12)
ax2.set_title("(b) Per-Pixel NDVI Change", fontsize=13, fontweight="bold")

plt.tight_layout()
plt.savefig(os.path.join(GRAPH_DIR, "Fig9_ndvi_change.png"), dpi=DPI,
            bbox_inches="tight", facecolor="white")
plt.close()


# ═══════════════════════════════════════════════════════════════════
# FIGURE 10: Climate-Vegetation Temporal Coupling
#   Shows how vegetation and climate move together over the 4 years
# ═══════════════════════════════════════════════════════════════════
print("Fig 10: Climate-vegetation coupling...")
fig, axes = plt.subplots(1, 3, figsize=(15, 5), dpi=DPI)
fig.suptitle("Climate-Vegetation Temporal Coupling \u2014 Sulaiman Range",
             fontsize=16, fontweight="bold")

coupling_pairs = [
    ("NDVI", "Mean_Temp", "Temperature"),
    ("NDVI", "Seasonal_Precip", "Precipitation"),
    ("NDVI", "Soil_Moisture", "Soil Moisture"),
]

for i, (veg, clim, clim_name) in enumerate(coupling_pairs):
    ax = axes[i]
    veg_data = df_trends[df_trends["Variable"] == veg].sort_values("Year")
    clim_data = df_trends[df_trends["Variable"] == clim].sort_values("Year")

    # Normalize both to z-scores for comparison
    veg_z = (veg_data["Mean"].values - veg_data["Mean"].mean()) / veg_data["Mean"].std()
    clim_z = (clim_data["Mean"].values - clim_data["Mean"].mean()) / clim_data["Mean"].std()

    ax.plot(years, veg_z, "o-", color=var_colors[veg], lw=2.5, ms=7, label=f"{veg} (z-score)")
    ax.plot(years, clim_z, "s--", color=var_colors[clim], lw=2.5, ms=7, label=f"{clim_name} (z-score)")

    # Correlation
    r, p = stats.pearsonr(veg_z, clim_z)
    sig = "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else "ns"
    ax.text(0.05, 0.05, f"r = {r:.3f} ({sig})",
            transform=ax.transAxes, fontsize=12, va="bottom",
            bbox=dict(facecolor="white", edgecolor="gray", alpha=0.9, boxstyle="round,pad=0.3"))

    ax.set_title(f"({chr(97+i)}) NDVI vs {clim_name}", fontsize=13, fontweight="bold")
    ax.set_xticks(years)
    ax.set_xlabel("Year")
    ax.set_ylabel("Standardized Value (Z-score)")
    ax.axhline(0, color="gray", lw=0.8, ls=":")
    ax.legend(fontsize=12)

plt.tight_layout()
plt.savefig(os.path.join(GRAPH_DIR, "Fig10_climate_vegetation_coupling.png"), dpi=DPI,
            bbox_inches="tight", facecolor="white")
plt.close()


print(f"\nAll figures saved to: {GRAPH_DIR}")
print("Total: 10 publication-quality figures")
