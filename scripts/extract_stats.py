"""
Extract comprehensive statistics from all Sulaiman Range GeoTIFFs
for thesis graphs and tables.
"""
import os, glob, re
import numpy as np
import rasterio
import pandas as pd

TIF_DIR = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Claude"
OUT_DIR = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Tables"
os.makedirs(OUT_DIR, exist_ok=True)

files = sorted(glob.glob(os.path.join(TIF_DIR, "Sulaiman_*.tif")))

# ── 1. Per-file summary statistics ──────────────────────────────────
print("Extracting summary statistics...")
rows = []
for f in files:
    name = os.path.basename(f).replace(".tif", "")
    src = rasterio.open(f)
    data = src.read(1).astype(float)
    nodata = src.nodata
    if nodata is not None:
        data[data == nodata] = np.nan
    valid = data[~np.isnan(data) & ~np.isinf(data) & (data != 0)]
    if len(valid) == 0:
        valid = data[~np.isnan(data) & ~np.isinf(data)]

    # Extract variable and year
    year_match = re.search(r"(20\d{2})", name)
    year = int(year_match.group(1)) if year_match else None
    var_name = re.sub(r"Sulaiman_|_\d{4}_10m|_10m|_Map_10m_Final|_10m_Final", "", name)

    pcts = np.percentile(valid, [5, 10, 25, 50, 75, 90, 95])
    rows.append({
        "Variable": var_name,
        "Year": year,
        "Count": len(valid),
        "Min": np.min(valid),
        "Max": np.max(valid),
        "Mean": np.mean(valid),
        "Median": np.median(valid),
        "Std": np.std(valid),
        "P5": pcts[0], "P10": pcts[1], "P25": pcts[2],
        "P50": pcts[3], "P75": pcts[4], "P90": pcts[5], "P95": pcts[6],
    })
    src.close()

df_stats = pd.DataFrame(rows)
df_stats.to_csv(os.path.join(OUT_DIR, "summary_statistics.csv"), index=False)
df_stats.to_excel(os.path.join(OUT_DIR, "summary_statistics.xlsx"), index=False)
print(f"  Saved summary_statistics.csv/xlsx ({len(df_stats)} rows)")

# ── 2. Pixel-level sampling for correlation & scatter plots ─────────
print("Sampling pixels for correlation analysis...")
# Use NDVI 2019 as reference grid, sample every Nth pixel
ref_file = os.path.join(TIF_DIR, "Sulaiman_NDVI_2019_10m.tif")
ref_src = rasterio.open(ref_file)
ref_data = ref_src.read(1).astype(float)
ref_mask = ~np.isnan(ref_data) & (ref_data > 0)

# Get indices of valid pixels
valid_idx = np.argwhere(ref_mask)
# Random sample 20,000 pixels
np.random.seed(42)
if len(valid_idx) > 20000:
    sample_idx = valid_idx[np.random.choice(len(valid_idx), 20000, replace=False)]
else:
    sample_idx = valid_idx

rows_i, cols_i = sample_idx[:, 0], sample_idx[:, 1]

# Variables to sample (yearly ones)
yearly_vars = ["NDVI", "NDMI", "RVI", "Mean_Temp", "Seasonal_Precip",
               "Soil_Moisture", "Total_ET"]
years = [2019, 2021, 2023, 2025]

pixel_data = {}
for var in yearly_vars:
    for year in years:
        fname = f"Sulaiman_{var}_{year}_10m.tif"
        fpath = os.path.join(TIF_DIR, fname)
        if os.path.exists(fpath):
            src = rasterio.open(fpath)
            d = src.read(1).astype(float)
            vals = d[rows_i, cols_i]
            vals[vals == 0] = np.nan
            pixel_data[f"{var}_{year}"] = vals
            src.close()

# Also sample derived products
for derived in ["Weighted_FVI", "5Class_KMeans", "Vulnerability"]:
    for pattern in glob.glob(os.path.join(TIF_DIR, f"Sulaiman_{derived}*10m*.tif")):
        src = rasterio.open(pattern)
        d = src.read(1).astype(float)
        vals = d[rows_i, cols_i]
        nodata = src.nodata
        if nodata is not None:
            vals[vals == nodata] = np.nan
        col_name = os.path.basename(pattern).replace("Sulaiman_", "").replace("_10m.tif", "").replace("_10m_Final.tif", "").replace("_Map", "")
        pixel_data[col_name] = vals
        src.close()

df_pixels = pd.DataFrame(pixel_data)
df_pixels.to_csv(os.path.join(OUT_DIR, "pixel_samples_20k.csv"), index=False)
print(f"  Saved pixel_samples_20k.csv ({len(df_pixels)} rows, {len(df_pixels.columns)} cols)")

# ── 3. Yearly mean trends table ─────────────────────────────────────
print("Building yearly trends table...")
trend_rows = []
for var in yearly_vars:
    for year in years:
        subset = df_stats[(df_stats["Variable"] == var) & (df_stats["Year"] == year)]
        if len(subset) > 0:
            trend_rows.append({
                "Variable": var,
                "Year": year,
                "Mean": subset.iloc[0]["Mean"],
                "Median": subset.iloc[0]["Median"],
                "Std": subset.iloc[0]["Std"],
                "Min": subset.iloc[0]["Min"],
                "Max": subset.iloc[0]["Max"],
            })

df_trends = pd.DataFrame(trend_rows)
df_trends.to_csv(os.path.join(OUT_DIR, "yearly_trends.csv"), index=False)
df_trends.to_excel(os.path.join(OUT_DIR, "yearly_trends.xlsx"), index=False)
print(f"  Saved yearly_trends.csv/xlsx ({len(df_trends)} rows)")

# ── 4. Correlation matrix (using 2019 data) ─────────────────────────
print("Computing correlation matrix...")
corr_cols = [f"{v}_2019" for v in yearly_vars if f"{v}_2019" in df_pixels.columns]
df_corr = df_pixels[corr_cols].dropna()
corr_matrix = df_corr.corr()
corr_matrix.columns = [c.replace("_2019", "") for c in corr_matrix.columns]
corr_matrix.index = [c.replace("_2019", "") for c in corr_matrix.index]
corr_matrix.to_csv(os.path.join(OUT_DIR, "correlation_matrix_2019.csv"))
print(f"  Saved correlation_matrix_2019.csv")

# ── 5. Vulnerability zone statistics ────────────────────────────────
print("Computing vulnerability zone statistics...")
if "Vulnerability" in df_pixels.columns:
    vuln = df_pixels.copy()
    vuln = vuln.dropna(subset=["Vulnerability"])
    vuln["Zone"] = vuln["Vulnerability"].map({1: "Low Vulnerability", 2: "High Vulnerability"})
    zone_stats = []
    for zone_name in ["Low Vulnerability", "High Vulnerability"]:
        zone_data = vuln[vuln["Zone"] == zone_name]
        for var in yearly_vars:
            col = f"{var}_2019"
            if col in zone_data.columns:
                vals = zone_data[col].dropna()
                zone_stats.append({
                    "Zone": zone_name,
                    "Variable": var,
                    "Mean": vals.mean(),
                    "Median": vals.median(),
                    "Std": vals.std(),
                    "Count": len(vals),
                })
    df_zones = pd.DataFrame(zone_stats)
    df_zones.to_csv(os.path.join(OUT_DIR, "vulnerability_zone_stats.csv"), index=False)
    df_zones.to_excel(os.path.join(OUT_DIR, "vulnerability_zone_stats.xlsx"), index=False)
    print(f"  Saved vulnerability_zone_stats.csv/xlsx")

print("\n✓ All extractions complete!")
print(f"  Output directory: {OUT_DIR}")
