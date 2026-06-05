# Sulaiman Range Forest Sensitivity Index — Code Repository

**Thesis:** Spatio-Temporal Assessment of Climate-Driven Forest Biodiversity Sensitivity in Pakistan Using Sentinel-1 SAR and Sentinel-2 NDVI Time Series

**Authors:** Muhammad Waseem Hanif, Adeel Ehsan
**Supervisor:** Dr. Khalid Mahmood, Associate Professor
**Institute:** Institute of Space Science, University of the Punjab, Lahore, Pakistan (April 2026)

---

## Study Overview

This repository contains all Python analysis and cartographic scripts used to produce the Forest Sensitivity Index (FSI) and associated figures for the Sulaiman Range study area (69.7–70.1°E, 31.4–31.8°N), Pakistan.

Key pipeline steps:
1. Sentinel-1 SAR dB-to-linear radiometric correction before RVI calculation
2. Sentinel-2 NDVI, NDMI extraction (post-monsoon composites: Sep–Nov 2019/2021/2023/2025)
3. ERA5-Land climate variable extraction (Mean Temp, Soil Moisture, Total ET)
4. CHIRPS seasonal precipitation aggregation
5. Leakage-free Random Forest regression (climate drivers only, no optical cross-inputs)
6. K-Means clustering (k=5, silhouette-validated) to produce 5-tier FSI
7. Weighted FSI overlay and binary sensitivity map for policy use

---

## Data Sources

All input data are open-access:

| Dataset | Source | Access |
|---|---|---|
| Sentinel-2 SR | ESA Copernicus | https://scihub.copernicus.eu |
| Sentinel-1 GRD | ESA Copernicus | https://scihub.copernicus.eu |
| ERA5-Land | ECMWF | https://cds.climate.copernicus.eu |
| CHIRPS | UCSB CHG | https://www.chc.ucsb.edu/data/chirps |
| ESA WorldCover v100 | ESA | https://doi.org/10.5281/zenodo.5571936 |
| GBIF Pinus gerardiana | GBIF | https://www.gbif.org |

All satellite data acquisition and compositing was performed in **Google Earth Engine (GEE)**.
The GEE pipeline (ImageCollection filtering, cloud masking, median compositing, dB-to-linear
correction, and raster export) was executed interactively in the GEE Code Editor. The exported
10 m GeoTIFFs were then processed using the Python scripts in this repository.

---

## Repository Structure

```
scripts/
  extract_stats.py          — extract per-pixel statistics from GeoTIFFs
  generate_map.py           — cartographic map generation (v1)
  generate_map_v2.py        — cartographic map generation (v2, final)
  generate_composite_map.py — 4-panel year composite maps
  generate_ndvi_map.py      — NDVI-specific map output
  generate_dem_fig.py       — DEM hillshade figure
  generate_graphs.py        — bar charts, trend plots, correlation matrices
  generate_tables.py        — summary statistics tables
  generate_thesis_figures.py— full figure set for thesis
  generate_workflow_icons.py— methodological workflow diagram
  fix_figures.py            — figure caption and layout corrections
  gbif_validation.py        — FSI tier topographic + spectral validation figure
  build_thesis_docx.py      — compile thesis DOCX from markdown chapters
  build_summary_docx.py     — project summary document builder
Thesis.ipynb                — full analysis notebook (GEE exports + Python pipeline)
```

---

## Requirements

```
Python >= 3.10
rasterio
numpy
pandas
matplotlib
geopandas
scipy
scikit-learn
python-docx
```

Install with:
```bash
pip install rasterio numpy pandas matplotlib geopandas scipy scikit-learn python-docx
```

---

## Key Results

| Metric | Value |
|---|---|
| Study area | 1,700 km2, Sulaiman Range, Pakistan |
| Temporal coverage | 2019, 2021, 2023, 2025 (post-monsoon) |
| Spatial resolution | 10 m |
| NDVI change (2019-2025) | +2.9% |
| Soil moisture change | -40% |
| Total ET change | -41% |
| RF model R2 | 0.8879 |
| Top climate driver | Mean Temperature Trend (26.4%) |
| High Sensitivity area | 7.7% of forest (ca. 5.8 km2) |

---

## Citation

If you use this code, please cite:

> Hanif, M.W.; Ehsan, A.; Mahmood, K. Spatio-temporal assessment of climate-driven forest
> biodiversity sensitivity in Pakistan using Sentinel-1 SAR and Sentinel-2 NDVI time series.
> *Remote Sens.* **2026** (submitted).

---

## License

MIT License — see LICENSE file.
