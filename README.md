# GeoAsk Copilot

GeoAsk is a local flood-response decision-support prototype. It converts a disaster question into a constrained, human-approved plan, then runs deterministic GeoPandas/Shapely analysis. It is not an evacuation system or operational command tool.

## Features

- Optional user-supplied GeoJSON flood Polygon or fallback registered flood extent.
- Population exposure, critical-facility impact, shelter ranking, and hospital flood/proximity analysis.
- ArcGIS Maps SDK map with flood, population, facility, shelter, and hospital layers.
- Evidence manifest, rule-based reliability indicators, and dashboard-style HTML situation report.
- Offline fallback planner and optional Gemini JSON-planning adapter.

## Setup and run

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn backend.main:app --reload
```

Open `http://127.0.0.1:8000`. Choose **Plan analysis**, review the proposed tools, then choose **Confirm and execute**. Open the report from the results panel. Set `$env:LLM_PROVIDER = "fallback"` before starting the server to use the key-free planner even if a different provider is configured in `.env`.

The ArcGIS map needs network access and WebGL2. If its SDK cannot load or WebGL2 is unavailable, the bundled Leaflet map displays local evidence without a basemap. Confirmation is a local UI action, not an authenticated approval system.

### Planner configuration

Offline resilient demo mode:

```env
LLM_PROVIDER=fallback
```

Gemini planning mode:

```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_key_here
LLM_MODEL=gemini-2.5-flash
```

Gemini creates only a validated analysis plan. Registered Python tools perform all geospatial calculations.

## Flood extent input

The current demo uses the registered local flood extent at `data/input/flood_extent.geojson`.

## Test and CLI pipeline

```powershell
python -m pytest -q tests -p no:cacheprovider
python -m backend.spatial.demo_pipeline --incident sample_flood_extent
```

Generated results are written to `outputs/runs/<run_id>/` as WGS84 GeoJSON, `manifest.json`, `summary.json` where applicable, and `report.html`.

All bundled data is synthetic and illustrative. See [DEMO_SCRIPT.md](DEMO_SCRIPT.md).

## MVP query support

Supported: affected wards, estimated population exposure, affected hospitals/facilities, shelter candidates, and a combined district briefing. Unsupported requests for routing, travel time, road safety, live hospital beds/status, and live shelter occupancy are explicitly refused rather than inferred.

## Data and provenance

Inputs are fixed local GeoJSON in `data/input/`: `flood_extent`, `population`, `facilities`, `hospitals`, and `shelters`; population polygons provide the current illustrative `ward` grouping. Field mappings, CRS, timestamps, and source classification are in `config/datasets.yaml`. Outputs are WGS84 GeoJSON and each run writes a manifest with sources, operations, assumptions, warnings, counts, and rule-based reliability.

## Demo mode

Use **Load validated demo result** when a local `data/demo_run/` cache is present. Generated cache files are not included in the repository; without them, use the key-free plan and execution workflow instead.

## Limitations and future work

See [LIMITATIONS.md](LIMITATIONS.md). No dynamic downloads, routing, live operational data, or ArcPy/Enterprise services are part of this MVP.
