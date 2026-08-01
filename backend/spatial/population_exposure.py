"""Area-weighted polygon population exposure using a shared projected CRS."""
import geopandas as gpd
from backend.spatial.common import metric

def run(population: gpd.GeoDataFrame, hazard: gpd.GeoDataFrame):
    required={'id','ward','population'}
    if not required.issubset(population.columns): raise ValueError(f'Missing population fields: {required-set(population.columns)}')
    if (population['population'].astype(float)<0).any(): raise ValueError('Population cannot be negative')
    # Derive the analysis CRS once from the hazard, then reproject every input to it.
    h=metric(hazard); p=metric(population,h.crs).copy()
    p['_source_id']=p['id'].astype(str); p['original_area_m2']=p.geometry.area
    if (p.original_area_m2<=0).any(): raise ValueError('Population source polygon has zero area')
    clipped=gpd.overlay(p,h[['geometry']],how='intersection')
    if clipped.empty:
        return clipped,{'estimated_exposed_population':0,'raw_estimated_exposed_population':0.0,'administrative_summary':{},'assumption':'Uniform population distribution within each source polygon.','source_features':len(p),'output_features':0}
    clipped['intersected_area_m2']=clipped.geometry.area
    clipped['estimated_exposed_population']=clipped.population.astype(float)*clipped.intersected_area_m2/clipped.original_area_m2
    raw=float(clipped.estimated_exposed_population.sum())
    return clipped,{'estimated_exposed_population':round(raw),'raw_estimated_exposed_population':raw,'administrative_summary':clipped.groupby('ward').estimated_exposed_population.sum().round().astype(int).to_dict(),'assumption':'Uniform population distribution within each source polygon.','source_features':len(p),'output_features':len(clipped)}
