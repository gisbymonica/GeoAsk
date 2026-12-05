# GeoAsk Copilot - Five-minute demo

## Before presenting

Start the app with `uvicorn backend.main:app --reload` and open `http://127.0.0.1:8000`. Use `LLM_PROVIDER=fallback` for a fully offline, reliable presentation.

## Demonstration sequence

1. Introduce GeoAsk as **Responsible AI spatial decision support**. Point out the Prototype badge and explain that source data is synthetic and illustrative.
2. Show the ArcGIS map, already zoomed to the registered flood extent. Describe the cyan flood footprint and map controls.
3. Use **Full assessment**. Optionally paste a GeoJSON flood polygon into **Flood extent (optional)** to demonstrate user-supplied incident geometry; leave it blank to use the registered flood extent.
4. Select **Plan Analysis**. Review the plain-language objective, numbered allowlisted tool sequence, assumptions, and warnings. Emphasize: planning has not executed spatial analysis.
5. Select **Confirm and Execute**. Explain the human review gate and the deterministic GeoPandas/Shapely workflow.
6. Show the output layers and symbols: amber population polygons, red facility dots, green shelter home icons, and blue hospital H icons.
7. Review KPI cards: estimated exposed population, affected facilities, hospitals near the flood zone, and rule-based reliability category.
8. Open **HTML situation report**. Highlight hospital impact/proximity, reliability evidence, evidence trace, assumptions, and the decision-support disclaimer.
9. Close with limitations: no live traffic, no operational verification, no evacuation order, and no claim that any shelter or route is safe.

## Gemini option

For a live planning demo set `LLM_PROVIDER=gemini`, `GEMINI_API_KEY`, and `LLM_MODEL=gemini-2.5-flash`. Gemini is restricted to planning JSON; it cannot execute code or perform the analysis.

## Future migration

The deterministic tool boundary can later be implemented by ArcPy or ArcGIS Enterprise geoprocessing adapters without changing the user-facing workflow. The current prototype deliberately uses open-source local processing.

## Conference fallback note

If a live Gemini call is unavailable, the UI identifies the actual planner as deterministic fallback. Continue the demo with the same allowlisted workflow or use **Load validated demo result**; do not present cached outputs as live execution.
