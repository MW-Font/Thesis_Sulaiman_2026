# Sulaiman Range Forest Sensitivity Index — Code Repository

Code for the paper:

> Hanif MW, Ehsan A, Mahmood K. *Multi-sensor assessment of climate sensitivity in the chilgoza
> pine forest of the Sulaiman Range, Pakistan, using Sentinel-1 SAR and Sentinel-2 optical time
> series (2019–2025).* Manuscript under review.

The same analysis forms the authors' BSc (Hons) Space Science thesis, *Spatio-Temporal Assessment
of Climate-Driven Forest Biodiversity Sensitivity in Pakistan Using Sentinel-1 SAR and Sentinel-2
NDVI Time Series* (Institute of Space Sciences, University of the Punjab, Lahore, April 2026;
supervisor Dr Khalid Mahmood).

---

## Study overview

The study area is a 0.4° × 0.4° window of the Sulaiman Range, Pakistan (69.700–70.100°E,
31.400–31.800°N; 1,690.06 km²). The forest mask is ESA WorldCover v100 class 10 inside this window:
751,166 pixels of 84.91 m² (EPSG:4326 at 31.6°N), or 63.78 km².

Pipeline:

1. Post-monsoon composites (1 September – 30 November) for 2019, 2021, 2023 and 2025.
2. Sentinel-2 NDVI and NDMI at 10 m.
3. Sentinel-1 backscatter converted from dB to linear power **before** the Radar Vegetation Index
   (RVI) is computed. Without this step the RVI is physically meaningless.
4. ERA5-Land mean temperature, soil moisture and total evapotranspiration; CHIRPS seasonal
   precipitation.
5. Per-pixel trends, and a leakage-free Random Forest attribution of the NDVI trend to the climate
   drivers only (no optical cross-inputs). The in-sample R² is reported together with the
   out-of-bag score.
6. A weighted Forest Sensitivity Index (FSI) whose weights are the Random Forest importances.
   **In `Thesis.ipynb` this index is named FVI (Forest Vulnerability Index, "Option B"); in the
   paper it is the FSI.**
7. A separate K-Means five-class classification (k = 5) of the standardised trend surfaces, and a
   binary high/low sensitivity map.

---

## Key results (as reported in the paper)

| Metric | Value |
|---|---|
| Forest mask | 63.78 km² (751,166 pixels at 10 m) |
| NDVI change, 2019–2025 | +2.88% |
| NDMI change | +6.87% |
| RVI change | +4.78% |
| Soil moisture change | −39.98% |
| Total evapotranspiration change | −41.32% |
| Random Forest importance | mean temperature 26.40%, soil moisture 25.60%, evapotranspiration 19.61%, precipitation 15.91% |
| Random Forest fit | in-sample R² 0.8879; out-of-bag 0.1649 (a within-region attribution tool, not a transferable predictor) |
| FSI vs elevation | r = +0.497 (sensitivity rises with elevation) |
| FSI vs canopy greenness | r = −0.305 |
| High-sensitivity class | 7.71% of the forest, 4.92 km² |

---

## Data sources

All inputs are public and were accessed through Google Earth Engine.

| Dataset | Earth Engine ID | Provider |
|---|---|---|
| Sentinel-1 GRD | [`COPERNICUS/S1_GRD`](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S1_GRD) | ESA Copernicus |
| Sentinel-2 surface reflectance | [`COPERNICUS/S2_SR_HARMONIZED`](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED) | ESA Copernicus |
| ERA5-Land monthly | [`ECMWF/ERA5_LAND/MONTHLY_AGGR`](https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_MONTHLY_AGGR) | ECMWF |
| CHIRPS v2.0 daily | [`UCSB-CHG/CHIRPS/DAILY`](https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHG_CHIRPS_DAILY) | Climate Hazards Center |
| ESA WorldCover v100 | [`ESA/WorldCover/v100`](https://developers.google.com/earth-engine/datasets/catalog/ESA_WorldCover_v100) | ESA ([doi:10.5281/zenodo.5571936](https://doi.org/10.5281/zenodo.5571936)) |

The derived rasters are available from the corresponding author on reasonable request.

---

## Repository structure

```
Thesis.ipynb                — analysis notebook: Earth Engine compositing and exports (Python API),
                              trends, Random Forest, K-Means and the weighted index (FVI = FSI)
scripts/
  extract_stats.py          — per-pixel statistics from the exported GeoTIFFs
  generate_tables.py        — summary statistics tables
  generate_graphs.py        — trend plots, bar charts and correlation figures
  generate_map.py           — map generation (v1)
  generate_map_v2.py        — map generation (v2, final)
  generate_composite_map.py — four-panel yearly composite maps
  generate_ndvi_map.py      — NDVI maps
  generate_dem_fig.py       — DEM figure
  generate_thesis_figures.py— full figure set
  generate_workflow_icons.py— workflow diagram
  fix_figures.py            — figure layout corrections
  build_thesis_docx.py      — thesis document builder (thesis only)
  build_summary_docx.py     — project summary document builder (thesis only)
  build_pilot_docx.py       — pilot report builder (thesis only)
```

---

## Requirements

```
Python >= 3.10
earthengine-api
rasterio
numpy
pandas
matplotlib
geopandas
scipy
scikit-learn
python-docx
```

```bash
pip install earthengine-api rasterio numpy pandas matplotlib geopandas scipy scikit-learn python-docx
```

---

## License

MIT License — see [LICENSE](LICENSE).
