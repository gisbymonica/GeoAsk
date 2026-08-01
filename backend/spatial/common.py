"""Registered, CRS-safe utilities for deterministic spatial analysis."""
from pathlib import Path
import geopandas as gpd
from pyproj import CRS
from backend.orchestration.registry import dataset_path

def load(path: Path) -> gpd.GeoDataFrame:
    gdf = gpd.read_file(path)
    if gdf.crs is None: raise ValueError(f'Missing CRS: {path.name}')
    gdf = gdf.copy(); gdf['geometry'] = gdf.geometry.make_valid(); gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty]
    if gdf.empty or not gdf.is_valid.all(): raise ValueError(f'Unrecoverable geometry: {path.name}')
    return gdf

def load_registered(dataset_id: str, required_fields=(), geometry_types=()) -> gpd.GeoDataFrame:
    gdf = load(dataset_path(dataset_id)); missing=set(required_fields)-set(gdf.columns)
    if missing: raise ValueError(f'Missing required fields: {sorted(missing)}')
    if geometry_types and not set(gdf.geom_type).issubset(set(geometry_types)): raise ValueError(f'Unexpected geometry types: {sorted(gdf.geom_type.unique())}')
    return gdf

def metric(gdf: gpd.GeoDataFrame, crs: CRS | None = None) -> gpd.GeoDataFrame:
    if gdf.crs is None: raise ValueError('Cannot use metre-based operations without CRS')
    return gdf.to_crs(crs or gdf.estimate_utm_crs() or CRS.from_epsg(3857))

def geojson(gdf: gpd.GeoDataFrame) -> str: return gdf.to_crs(4326).to_json(drop_id=True)
def export_geojson(gdf: gpd.GeoDataFrame, path: Path) -> int: path.write_text(geojson(gdf),encoding='utf8'); return len(gdf)
