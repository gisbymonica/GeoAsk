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

Open `http://127.0.0.1:8000`.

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

Paste a valid GeoJSON `Polygon`, `MultiPolygon`, or GeoJSON Feature into **Flood extent (optional)**. If blank, GeoAsk uses `data/sample/flood_extent.geojson`.

## Test and CLI pipeline

```powershell
python -m pytest -q tests -p no:cacheprovider
python -m backend.spatial.demo_pipeline --incident sample_flood_extent
```

Generated results are written to `outputs/runs/<run_id>/` as WGS84 GeoJSON, `manifest.json`, `summary.json` where applicable, and `report.html`.

All bundled data is synthetic and illustrative. See [DEMO_SCRIPT.md](DEMO_SCRIPT.md).
