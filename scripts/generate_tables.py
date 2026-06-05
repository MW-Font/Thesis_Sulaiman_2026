"""
Generate all thesis-ready tables for:
"Spatio-Temporal Assessment of Climate-Driven Forest Biodiversity
Sensitivity in Sulaiman Range, Pakistan"
"""
import os
import numpy as np
import pandas as pd
from scipy import stats

TABLE_DIR = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Tables"
os.makedirs(TABLE_DIR, exist_ok=True)

df_trends = pd.read_csv(os.path.join(TABLE_DIR, "yearly_trends.csv"))
df_pixels = pd.read_csv(os.path.join(TABLE_DIR, "pixel_samples_20k.csv"))
df_corr = pd.read_csv(os.path.join(TABLE_DIR, "correlation_matrix_2019.csv"), index_col=0)

years = [2019, 2021, 2023, 2025]
veg_vars = ["NDVI", "NDMI", "RVI"]
climate_vars = ["Mean_Temp", "Seasonal_Precip", "Soil_Moisture", "Total_ET"]
all_vars = veg_vars + climate_vars


# ═══════════════════════════════════════════════════════════════════
# TABLE 1: Data Sources & Specifications
# ═══════════════════════════════════════════════════════════════════
print("Table 1: Data sources...")
data_sources = pd.DataFrame([
    {"Dataset": "Sentinel-2 SR Harmonized", "Source": "COPERNICUS/S2_SR_HARMONIZED",
     "Spatial Res.": "10 m", "Temporal Res.": "5 days", "Bands/Variables": "B2, B4, B8, B11, QA60",
     "Derived Products": "NDVI, NDMI, EVI", "Period": "Sep-Nov, 2019-2025"},
    {"Dataset": "Sentinel-1 GRD", "Source": "COPERNICUS/S1_GRD",
     "Spatial Res.": "10 m", "Temporal Res.": "12 days", "Bands/Variables": "VV, VH (IW mode)",
     "Derived Products": "RVI", "Period": "Sep-Nov, 2019-2025"},
    {"Dataset": "CHIRPS Daily Precip.", "Source": "UCSB-CHG/CHIRPS/DAILY",
     "Spatial Res.": "~5.5 km", "Temporal Res.": "Daily", "Bands/Variables": "Precipitation",
     "Derived Products": "Seasonal Precip.", "Period": "Sep-Nov, 2019-2025"},
    {"Dataset": "ERA5-Land Monthly", "Source": "ECMWF/ERA5_LAND/MONTHLY_AGGR",
     "Spatial Res.": "~11 km", "Temporal Res.": "Monthly", "Bands/Variables": "temperature_2m, total_evaporation_sum, volumetric_soil_water_layer_1",
     "Derived Products": "Mean Temp., Total ET, Soil Moisture", "Period": "Sep-Nov, 2019-2025"},
    {"Dataset": "ESA WorldCover v100", "Source": "ESA/WorldCover/v100",
     "Spatial Res.": "10 m", "Temporal Res.": "Static (2020)", "Bands/Variables": "Map (Class 10 = Trees)",
     "Derived Products": "Forest Mask", "Period": "2020 baseline"},
])
data_sources.to_csv(os.path.join(TABLE_DIR, "Table1_data_sources.csv"), index=False)
data_sources.to_excel(os.path.join(TABLE_DIR, "Table1_data_sources.xlsx"), index=False)
print("  Done")


# ═══════════════════════════════════════════════════════════════════
# TABLE 2: Study Area Description
# ═══════════════════════════════════════════════════════════════════
print("Table 2: Study area...")
import rasterio
ref = rasterio.open(r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Claude\Sulaiman_NDVI_2019_10m.tif")
bounds = ref.bounds
lat_mid = (bounds.bottom + bounds.top) / 2
km_x = (bounds.right - bounds.left) * 111.32 * np.cos(np.radians(lat_mid))
km_y = (bounds.top - bounds.bottom) * 111.32
data = ref.read(1).astype(float)
valid_pixels = np.sum((~np.isnan(data)) & (data > 0))
total_pixels = data.size
forest_pct = valid_pixels / total_pixels * 100
pixel_area_km2 = (ref.res[0] * 111320 * np.cos(np.radians(lat_mid)) * ref.res[1] * 111320) / 1e6
forest_area_km2 = valid_pixels * pixel_area_km2
total_area_km2 = km_x * km_y
ref.close()

study_area = pd.DataFrame([
    {"Parameter": "Region", "Value": "Sulaiman Range, Balochistan/KPK, Pakistan"},
    {"Parameter": "ROI Coordinates", "Value": f"{bounds.left:.4f}E - {bounds.right:.4f}E, {bounds.bottom:.4f}N - {bounds.top:.4f}N"},
    {"Parameter": "ROI Extent (E-W)", "Value": f"{km_x:.2f} km"},
    {"Parameter": "ROI Extent (N-S)", "Value": f"{km_y:.2f} km"},
    {"Parameter": "Total ROI Area", "Value": f"{total_area_km2:.2f} km2"},
    {"Parameter": "Forest Cover Area", "Value": f"{forest_area_km2:.2f} km2"},
    {"Parameter": "Forest Coverage", "Value": f"{forest_pct:.1f}%"},
    {"Parameter": "Valid Forest Pixels", "Value": f"{valid_pixels:,}"},
    {"Parameter": "Pixel Resolution", "Value": "~10 m (8.52 m E-W x 10.00 m N-S)"},
    {"Parameter": "CRS", "Value": "EPSG:4326 (WGS 84)"},
    {"Parameter": "Forest Mask", "Value": "ESA WorldCover v100 (Class 10 = Tree Cover)"},
    {"Parameter": "Forest Types", "Value": "Subtropical dry, dry temperate coniferous, subtropical pine"},
    {"Parameter": "Temporal Window", "Value": "Post-monsoon (Sep 1 - Nov 30)"},
    {"Parameter": "Study Years", "Value": "2019, 2021, 2023, 2025"},
])
study_area.to_csv(os.path.join(TABLE_DIR, "Table2_study_area.csv"), index=False)
study_area.to_excel(os.path.join(TABLE_DIR, "Table2_study_area.xlsx"), index=False)
print("  Done")


# ═══════════════════════════════════════════════════════════════════
# TABLE 3: Yearly Mean Values (cleaned, thesis-formatted)
# ═══════════════════════════════════════════════════════════════════
print("Table 3: Yearly mean values...")
var_display = {
    "NDVI": "NDVI (Canopy Health)", "NDMI": "NDMI (Canopy Moisture)",
    "RVI": "RVI (Structural Integrity)", "Mean_Temp": "Mean Temperature",
    "Seasonal_Precip": "Seasonal Precipitation",
    "Soil_Moisture": "Soil Moisture", "Total_ET": "Total Evapotranspiration",
}

rows = []
for var in all_vars:
    row = {"Variable": var_display[var]}
    for year in years:
        subset = df_trends[(df_trends["Variable"] == var) & (df_trends["Year"] == year)]
        if len(subset) > 0:
            row[str(year)] = f"{subset.iloc[0]['Mean']:.4f}"
    # Add change
    vals = df_trends[df_trends["Variable"] == var].sort_values("Year")["Mean"].values
    if len(vals) >= 2:
        pct = ((vals[-1] - vals[0]) / abs(vals[0])) * 100
        row["Change (%)"] = f"{pct:+.2f}"
    rows.append(row)

df_yearly = pd.DataFrame(rows)
df_yearly.to_csv(os.path.join(TABLE_DIR, "Table3_yearly_means.csv"), index=False)
df_yearly.to_excel(os.path.join(TABLE_DIR, "Table3_yearly_means.xlsx"), index=False)
print("  Done")


# ═══════════════════════════════════════════════════════════════════
# TABLE 4: Descriptive Statistics (cleaned, with IQR for RVI)
# ═══════════════════════════════════════════════════════════════════
print("Table 4: Descriptive statistics...")
desc_rows = []
for var in all_vars:
    for year in years:
        col = f"{var}_{year}"
        if col not in df_pixels.columns:
            continue
        vals = df_pixels[col].dropna()
        # No RVI clipping needed — dB-to-linear conversion fixed artifacts
        desc_rows.append({
            "Variable": var_display[var],
            "Year": year,
            "N": len(vals),
            "Mean": round(vals.mean(), 4),
            "Median": round(vals.median(), 4),
            "Std Dev": round(vals.std(), 4),
            "Min": round(vals.min(), 4),
            "Max": round(vals.max(), 4),
            "IQR": round(vals.quantile(0.75) - vals.quantile(0.25), 4),
        })

df_desc = pd.DataFrame(desc_rows)
df_desc.to_csv(os.path.join(TABLE_DIR, "Table4_descriptive_statistics.csv"), index=False)
df_desc.to_excel(os.path.join(TABLE_DIR, "Table4_descriptive_statistics.xlsx"), index=False)
print("  Done")


# ═══════════════════════════════════════════════════════════════════
# TABLE 5: Temporal Regression Summary (slope, R2, p-value)
# ═══════════════════════════════════════════════════════════════════
print("Table 5: Regression summary...")
reg_rows = []
for var in all_vars:
    subset = df_trends[df_trends["Variable"] == var].sort_values("Year")
    if len(subset) < 3:
        continue
    slope, intercept, r_val, p_val, std_err = stats.linregress(subset["Year"], subset["Mean"])
    sig = "***" if p_val < 0.001 else "**" if p_val < 0.01 else "*" if p_val < 0.05 else "ns"
    pct = ((subset["Mean"].iloc[-1] - subset["Mean"].iloc[0]) / abs(subset["Mean"].iloc[0])) * 100
    direction = "Increasing" if slope > 0 else "Decreasing"
    reg_rows.append({
        "Variable": var_display[var],
        "Slope (per year)": f"{slope:.6f}",
        "Intercept": f"{intercept:.4f}",
        "R-squared": f"{r_val**2:.4f}",
        "p-value": f"{p_val:.4f}",
        "Significance": sig,
        "Change 2019-2025 (%)": f"{pct:+.2f}",
        "Trend Direction": direction,
    })

df_reg = pd.DataFrame(reg_rows)
df_reg.to_csv(os.path.join(TABLE_DIR, "Table5_regression_summary.csv"), index=False)
df_reg.to_excel(os.path.join(TABLE_DIR, "Table5_regression_summary.xlsx"), index=False)
print("  Done")


# ═══════════════════════════════════════════════════════════════════
# TABLE 6: Correlation Matrix (formatted for thesis)
# ═══════════════════════════════════════════════════════════════════
print("Table 6: Correlation matrix...")
corr_display = df_corr.copy()
corr_display.columns = [var_display.get(c, c).split(" (")[0] for c in corr_display.columns]
corr_display.index = [var_display.get(c, c).split(" (")[0] for c in corr_display.index]
corr_display = corr_display.round(3)
corr_display.to_csv(os.path.join(TABLE_DIR, "Table6_correlation_matrix.csv"))
corr_display.to_excel(os.path.join(TABLE_DIR, "Table6_correlation_matrix.xlsx"))
print("  Done")


# ═══════════════════════════════════════════════════════════════════
# TABLE 7: FSI Classification (from user's Colab output)
# ═══════════════════════════════════════════════════════════════════
print("Table 7: FSI classification...")
fvi_class = pd.DataFrame([
    {"FSI Class": "Good", "NDVI Trend": "+0.011832", "Mean Temp Trend": "+0.037870",
     "Soil Moisture Trend": "-0.005014", "Ecological Profile": "Expanding/Stable Canopy"},
    {"FSI Class": "Moderately Good", "NDVI Trend": "+0.003746", "Mean Temp Trend": "+0.053567",
     "Soil Moisture Trend": "-0.005645", "Ecological Profile": "Slight Growth, Mild Warming"},
    {"FSI Class": "Marginally Good", "NDVI Trend": "-0.001260", "Mean Temp Trend": "+0.066372",
     "Soil Moisture Trend": "-0.006078", "Ecological Profile": "Stagnation, Early Degradation"},
    {"FSI Class": "Moderate", "NDVI Trend": "+0.003869", "Mean Temp Trend": "+0.084643",
     "Soil Moisture Trend": "-0.006657", "Ecological Profile": "High Stress Resistance (Anomaly)"},
    {"FSI Class": "Poor", "NDVI Trend": "-0.002898", "Mean Temp Trend": "+0.110266",
     "Soil Moisture Trend": "-0.007481", "Ecological Profile": "Severe Climate-Driven Dieback"},
])
fvi_class.to_csv(os.path.join(TABLE_DIR, "Table7_fsi_classification.csv"), index=False)
fvi_class.to_excel(os.path.join(TABLE_DIR, "Table7_fsi_classification.xlsx"), index=False)
print("  Done")


# ═══════════════════════════════════════════════════════════════════
# TABLE 8: KMeans Cluster Profiles (from user's Colab output)
# ═══════════════════════════════════════════════════════════════════
print("Table 8: KMeans clusters...")
kmeans_table = pd.DataFrame([
    {"Cluster": "Cluster 1", "NDVI Trend": "+0.019757", "Mean Temp Trend": "+0.044313",
     "Soil Moisture Trend": "-0.005290", "Ecological Label": "Climate Refugia (Safest)"},
    {"Cluster": "Cluster 0", "NDVI Trend": "+0.004642", "Mean Temp Trend": "+0.052669",
     "Soil Moisture Trend": "-0.005616", "Ecological Label": "Low Stress / Stable"},
    {"Cluster": "Cluster 3", "NDVI Trend": "-0.000073", "Mean Temp Trend": "+0.066341",
     "Soil Moisture Trend": "-0.006075", "Ecological Label": "The Stagnation Point"},
    {"Cluster": "Cluster 2", "NDVI Trend": "-0.002520", "Mean Temp Trend": "+0.109451",
     "Soil Moisture Trend": "-0.007451", "Ecological Label": "Extreme Climate Shock"},
    {"Cluster": "Cluster 4", "NDVI Trend": "-0.017504", "Mean Temp Trend": "+0.056976",
     "Soil Moisture Trend": "-0.005743", "Ecological Label": "Biological Tipping Point"},
])
kmeans_table.to_csv(os.path.join(TABLE_DIR, "Table8_kmeans_clusters.csv"), index=False)
kmeans_table.to_excel(os.path.join(TABLE_DIR, "Table8_kmeans_clusters.xlsx"), index=False)
print("  Done")


# ═══════════════════════════════════════════════════════════════════
# TABLE 9: Sensitivity Zone Comparison (from Colab 3-class output)
# ═══════════════════════════════════════════════════════════════════
print("Table 9: Sensitivity zone comparison...")
# Build zone stats from the 3-class Colab output directly
zone_data = [
    {"Zone": "Stable / Low Sensitivity", "Variable": "NDVI", "Mean": 0.4827, "Std": 0.117},
    {"Zone": "Stable / Low Sensitivity", "Variable": "NDMI", "Mean": 0.0848, "Std": 0.106},
    {"Zone": "Stable / Low Sensitivity", "Variable": "RVI", "Mean": 0.8394, "Std": 0.18},
    {"Zone": "Stable / Low Sensitivity", "Variable": "Mean_Temp", "Mean": 20.81, "Std": 0.62},
    {"Zone": "Stable / Low Sensitivity", "Variable": "Seasonal_Precip", "Mean": 27.69, "Std": 3.43},
    {"Zone": "Stable / Low Sensitivity", "Variable": "Soil_Moisture", "Mean": 0.0625, "Std": 0.007},
    {"Zone": "Stable / Low Sensitivity", "Variable": "Total_ET", "Mean": 63.63, "Std": 6.98},
    {"Zone": "High Sensitivity", "Variable": "NDVI", "Mean": 0.4415, "Std": 0.111},
    {"Zone": "High Sensitivity", "Variable": "NDMI", "Mean": 0.0569, "Std": 0.103},
    {"Zone": "High Sensitivity", "Variable": "RVI", "Mean": 0.8296, "Std": 0.17},
    {"Zone": "High Sensitivity", "Variable": "Mean_Temp", "Mean": 21.25, "Std": 0.73},
    {"Zone": "High Sensitivity", "Variable": "Seasonal_Precip", "Mean": 16.81, "Std": 2.14},
    {"Zone": "High Sensitivity", "Variable": "Soil_Moisture", "Mean": 0.0525, "Std": 0.004},
    {"Zone": "High Sensitivity", "Variable": "Total_ET", "Mean": 44.92, "Std": 2.21},
]
df_zones = pd.DataFrame(zone_data)
zone_rows = []
for var in all_vars:
    row = {"Variable": var_display[var]}
    for zone in ["Low Sensitivity", "High Sensitivity"]:
        z = df_zones[(df_zones["Zone"] == zone) & (df_zones["Variable"] == var)]
        if len(z) > 0:
            row[f"{zone} (Mean)"] = round(z.iloc[0]["Mean"], 4)
            row[f"{zone} (Std)"] = round(z.iloc[0]["Std"], 4)
    # Difference
    low = df_zones[(df_zones["Zone"] == "Low Sensitivity") & (df_zones["Variable"] == var)]
    high = df_zones[(df_zones["Zone"] == "High Sensitivity") & (df_zones["Variable"] == var)]
    if len(low) > 0 and len(high) > 0:
        diff_pct = ((high.iloc[0]["Mean"] - low.iloc[0]["Mean"]) / abs(low.iloc[0]["Mean"])) * 100
        row["Difference (%)"] = f"{diff_pct:+.2f}"
    zone_rows.append(row)

df_zone_comp = pd.DataFrame(zone_rows)
df_zone_comp.to_csv(os.path.join(TABLE_DIR, "Table9_sensitivity_comparison.csv"), index=False)
df_zone_comp.to_excel(os.path.join(TABLE_DIR, "Table9_sensitivity_comparison.xlsx"), index=False)
print("  Done")


# ═══════════════════════════════════════════════════════════════════
# TABLE 10: NDVI Change Detection Summary
# ═══════════════════════════════════════════════════════════════════
print("Table 10: NDVI change detection...")
ndvi_19 = df_pixels["NDVI_2019"].dropna()
ndvi_25 = df_pixels["NDVI_2025"].dropna()
n = min(len(ndvi_19), len(ndvi_25))
change = ndvi_25.values[:n] - ndvi_19.values[:n]

change_rows = []
for y1, y2 in [(2019, 2021), (2021, 2023), (2023, 2025), (2019, 2025)]:
    c1 = f"NDVI_{y1}"
    c2 = f"NDVI_{y2}"
    v1 = df_pixels[c1].dropna()
    v2 = df_pixels[c2].dropna()
    nn = min(len(v1), len(v2))
    diff = v2.values[:nn] - v1.values[:nn]
    improved = (diff > 0).sum() / nn * 100
    degraded = (diff < 0).sum() / nn * 100
    t_stat, t_pval = stats.ttest_rel(v1.values[:nn], v2.values[:nn])
    sig = "***" if t_pval < 0.001 else "**" if t_pval < 0.01 else "*" if t_pval < 0.05 else "ns"
    change_rows.append({
        "Period": f"{y1} to {y2}",
        f"Mean NDVI ({y1})": round(v1.mean(), 4),
        f"Mean NDVI ({y2})": round(v2.mean(), 4),
        "Mean Change": f"{diff.mean():+.4f}",
        "Improved (%)": f"{improved:.1f}",
        "Degraded (%)": f"{degraded:.1f}",
        "t-statistic": f"{t_stat:.3f}",
        "p-value": f"{t_pval:.4f}",
        "Significance": sig,
    })

df_change = pd.DataFrame(change_rows)
df_change.to_csv(os.path.join(TABLE_DIR, "Table10_ndvi_change_detection.csv"), index=False)
df_change.to_excel(os.path.join(TABLE_DIR, "Table10_ndvi_change_detection.xlsx"), index=False)
print("  Done")


# ═══════════════════════════════════════════════════════════════════
# TABLE 11: Random Forest Feature Importance
# ═══════════════════════════════════════════════════════════════════
print("Table 11: RF feature importance...")
rf_importance = pd.DataFrame([
    {"Rank": 1, "Driver": "Mean Temperature Trend", "Importance": 0.263958, "Contribution (%)": "26.40"},
    {"Rank": 2, "Driver": "Soil Moisture Trend", "Importance": 0.256020, "Contribution (%)": "25.60"},
    {"Rank": 3, "Driver": "Total Evapotranspiration Trend", "Importance": 0.196053, "Contribution (%)": "19.61"},
    {"Rank": 4, "Driver": "Seasonal Precipitation Trend", "Importance": 0.159081, "Contribution (%)": "15.91"},
    {"Rank": 5, "Driver": "RVI Trend (Structural)", "Importance": 0.124887, "Contribution (%)": "12.49"},
])
rf_importance.to_csv(os.path.join(TABLE_DIR, "Table11_rf_feature_importance.csv"), index=False)
rf_importance.to_excel(os.path.join(TABLE_DIR, "Table11_rf_feature_importance.xlsx"), index=False)
print("  Done")


# ═══════════════════════════════════════════════════════════════════
# TABLE 12: ML Validation Metrics
# ═══════════════════════════════════════════════════════════════════
print("Table 12: Validation metrics...")
validation = pd.DataFrame([
    {"Model": "Random Forest Regressor", "Metric": "R-squared (Goodness of Fit)", "Value": "0.8879"},
    {"Model": "Random Forest Regressor", "Metric": "RMSE (Root Mean Square Error)", "Value": "0.003880"},
    {"Model": "Random Forest Regressor", "Metric": "OOB Score (Out-of-Bag CV)", "Value": "0.1649"},
    {"Model": "K-Means Clustering", "Metric": "Silhouette Score (3 Clusters)", "Value": "0.4333"},
    {"Model": "K-Means Clustering", "Metric": "Silhouette Score (5 Clusters)", "Value": "0.3947"},
])
validation.to_csv(os.path.join(TABLE_DIR, "Table12_validation_metrics.csv"), index=False)
validation.to_excel(os.path.join(TABLE_DIR, "Table12_validation_metrics.xlsx"), index=False)
print("  Done")


# ═══════════════════════════════════════════════════════════════════
# TABLE 13: 3-Class Sensitivity Zone Summary
# ═══════════════════════════════════════════════════════════════════
print("Table 13: 3-class sensitivity zones...")
zones_3class = pd.DataFrame([
    {"Zone": "Stable / Low Sensitivity", "NDVI Trend": "+0.013787",
     "Mean Temp Trend": "+0.048020", "Soil Moisture Trend": "-0.005445",
     "Ecological Profile": "Healthy canopy, minimal climate stress"},
    {"Zone": "High Sensitivity (Severe Degradation)", "NDVI Trend": "-0.003208",
     "Mean Temp Trend": "+0.061545", "Soil Moisture Trend": "-0.005907",
     "Ecological Profile": "Active canopy decline, moderate warming"},
    {"Zone": "Moderate Stress", "NDVI Trend": "-0.002520",
     "Mean Temp Trend": "+0.109451", "Soil Moisture Trend": "-0.007451",
     "Ecological Profile": "Extreme warming, severe moisture loss"},
])
zones_3class.to_csv(os.path.join(TABLE_DIR, "Table13_sensitivity_zones_3class.csv"), index=False)
zones_3class.to_excel(os.path.join(TABLE_DIR, "Table13_sensitivity_zones_3class.xlsx"), index=False)
print("  Done")


# ═══════════════════════════════════════════════════════════════════
# TABLE 14: Full Cluster Trend Profiles (all 7 variables)
# ═══════════════════════════════════════════════════════════════════
print("Table 14: Full cluster trend profiles...")
cluster_full = pd.DataFrame([
    {"Cluster": 0, "NDVI_Trend": 0.002298, "NDMI_Trend": -0.005570, "RVI_Trend": 0.037460,
     "Mean_Temp_Trend": 0.067364, "Precip_Trend": -0.164933, "Soil_Moisture_Trend": -0.006166, "ET_Trend": -6.274343},
    {"Cluster": 1, "NDVI_Trend": -0.003889, "NDMI_Trend": 0.008105, "RVI_Trend": -0.058794,
     "Mean_Temp_Trend": 0.065378, "Precip_Trend": -0.148689, "Soil_Moisture_Trend": -0.006156, "ET_Trend": -6.097793},
    {"Cluster": 2, "NDVI_Trend": -0.006449, "NDMI_Trend": -0.003209, "RVI_Trend": -0.035057,
     "Mean_Temp_Trend": 0.067207, "Precip_Trend": -0.163720, "Soil_Moisture_Trend": -0.006168, "ET_Trend": -6.253371},
    {"Cluster": 3, "NDVI_Trend": -0.012545, "NDMI_Trend": -0.007225, "RVI_Trend": 0.018253,
     "Mean_Temp_Trend": 0.114529, "Precip_Trend": -0.506480, "Soil_Moisture_Trend": -0.007644, "ET_Trend": -7.683736},
    {"Cluster": 4, "NDVI_Trend": 0.006369, "NDMI_Trend": 0.006183, "RVI_Trend": -0.013158,
     "Mean_Temp_Trend": 0.052362, "Precip_Trend": -0.044913, "Soil_Moisture_Trend": -0.005760, "ET_Trend": -5.713154},
])
cluster_full.to_csv(os.path.join(TABLE_DIR, "Table14_cluster_full_profiles.csv"), index=False)
cluster_full.to_excel(os.path.join(TABLE_DIR, "Table14_cluster_full_profiles.xlsx"), index=False)
print("  Done")


print(f"\nAll 14 tables saved to: {TABLE_DIR}")
print("Tables 1-14 ready for thesis")
