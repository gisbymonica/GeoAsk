# GeoAsk MVP Limitations and Future Work

## Current limitations

- All datasets are fixed, local, synthetic illustrative GeoJSON files.
- Population exposure is area-weighted and is not a live count of affected or stranded people.
- Facility intersection does not establish damage, closure, availability, or functioning status.
- Shelter ranking does not establish safety, availability, occupancy, or evacuation suitability.
- Hospital and shelter operational verification defaults to Low unless explicitly supplied.
- Distances are deterministic spatial measurements, not travel times.
- Gemini planning may fall back when the provider is unreachable; the UI/API metadata states the actual mode.

## Future work - not implemented

- Dynamic open-data acquisition from a drawn flood extent.
- Copernicus or Bhuvan flood ingestion.
- WorldPop raster population support.
- OSM feature acquisition.
- Network routing, travel-time service areas, and live road closures.
- Live hospital operational status and shelter occupancy.
- ArcPy implementation, ArcGIS Enterprise geoprocessing services, and an ArcGIS Pro add-in.
- Multilingual interaction.
