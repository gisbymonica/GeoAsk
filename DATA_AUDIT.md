# Data Audit - GeoAsk Copilot

All active local inputs are valid GeoJSON in EPSG:4326, have no invalid geometries, and have no nulls in the listed important attributes. Area, buffer, and distance work must be projected before calculation.

| File | Geometry / count | Important fields | Bounds | Suitability |
|---|---:|---|---|---|
| `flood_extent.geojson` | Polygon / 2 | `incident_id`, `name` | -95.430, 29.694 to -95.350, 29.729 | Valid illustrative multi-feature flood hazard. |
| `population.geojson` | Polygon / 4 | `id`, `ward`, `population` | -95.426, 29.697 to -95.390, 29.705 | Suitable for area-weighted exposure; ward is the current grouping field. |
| `facilities.geojson` | Point / 10 | `facility_id`, `name`, `type` | -95.435, 29.698 to -95.345, 29.724 | Suitable for flood intersection and priority grouping. |
| `hospitals.geojson` | Point / 5 | `hospital_id`, `name`, `beds`, `status` | -95.438, 29.680 to -95.356, 29.740 | Suitable for flood-zone and straight-line proximity analysis. |
| `shelters.geojson` | Point / 20 | `shelter_id`, `name`, `capacity`, `verified` | -95.450, 29.685 to -95.335, 29.738 | Suitable for deterministic ranking; verification does not establish safety. |

There is no independent ward or river dataset. Population polygons currently serve as the illustrative ward grouping; see `data/README.md`.

Canonical files now live in `data/input/`; fields are mapped in `config/datasets.yaml`.

## Conference validation

Active inputs remain valid EPSG:4326 GeoJSON. The 2026-08-02 briefing run produced WGS84 `affected_wards`, `exposed_population`, `affected_facilities`, and `shelter_candidates` layers. Source datasets are loaded read-only; output runs are written separately under `outputs/runs/`.
