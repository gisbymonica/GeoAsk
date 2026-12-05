# Current State Audit - GeoAsk Copilot

## Completed capabilities

- FastAPI application: health, capabilities, planning, execution, runs, and report endpoints.
- Static output and normalized sample-data serving.
- Deterministic GeoPandas/Shapely population exposure, facility impact, shelter ranking, and hospital proximity analyses.
- WGS84 GeoJSON artifacts, manifests, Jinja2 dashboard report, ArcGIS Maps SDK frontend, and human confirmation gate.
- Fallback planner plus Gemini JSON-planning adapter; Gemini does not execute spatial operations.

## Partially implemented or fragile capabilities

- User-supplied flood GeoJSON is accepted and executed, but map drawing is not implemented.
- Gemini was structurally implemented but has not been live-verified in this network-restricted environment.
- The tool registry uses legacy IDs `sample_flood_extent` and `critical_facilities`; compatibility aliases are retained in the dataset registry.

## Missing capabilities

- Separate ward-boundary dataset, raster population workflow, routing, cached-demo selector, and provider-neutral tool classes.
- Focused baseline tests for unknown IDs, missing CRS/fields, invalid geometry, GeoJSON CRS, and health endpoint.

## Runtime observations and duplication

- Active backend imports are healthy. Earlier `.legacy.py` files and old sample variants remain from prototype iterations and are not imported by the application.
- `.env` can select Gemini. A refused proxy connection is returned as a controlled provider error; no secret is emitted.
- Existing source paths have been normalized to `data/input/`. The original `data/sample/` holds only historical variants.

## Recommended implementation order

1. Replace compatibility aliases and hardcoded legacy tool IDs with the normalized registry IDs.
2. Add the focused loader and API health tests listed above.
3. Consolidate or archive legacy source files outside the runtime tree.
4. Add frontend flood drawing and test Gemini against an allowed network.

## Conference-readiness validation (2026-08-02)

Fallback API planning/execution passed for all five supported query intents. All generated GeoJSON artifact URLs and reports returned HTTP 200. Cached demo returned HTTP 200 without provider access. Unsupported routing, live hospital beds/status, occupancy, and road-safety requests return no tools and explicit unsupported-request labels. Live Gemini remains environment-network dependent and was previously observed to fall back accurately.
