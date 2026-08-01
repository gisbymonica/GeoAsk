"""Deterministic hospital flood-impact and nearest-hospital analysis."""
import geopandas as gpd
from backend.spatial.common import metric
def run(hospitals:gpd.GeoDataFrame,hazard:gpd.GeoDataFrame,affected:gpd.GeoDataFrame,near_buffer_m:int=2000):
    h=metric(hazard); hospitals=metric(hospitals,h.crs).copy(); flood=h.union_all(); affected_hospitals=hospitals[hospitals.intersects(flood)].copy(); nearby=hospitals[~hospitals.intersects(flood) & hospitals.intersects(flood.buffer(near_buffer_m))].copy()
    reference=metric(affected,h.crs).union_all() if affected is not None and not affected.empty else flood.centroid
    hospitals['distance_to_affected_region_km']=(hospitals.geometry.distance(reference)/1000).round(2); hospitals['flood_zone_status']='outside flood zone'; hospitals.loc[hospitals.intersects(flood),'flood_zone_status']='within flood zone'; hospitals.loc[hospitals.index.isin(nearby.index),'flood_zone_status']='near flood zone'
    nearest=hospitals[hospitals.flood_zone_status!='within flood zone'].nsmallest(3,'distance_to_affected_region_km').copy()
    return hospitals,{'within_flood_zone':len(affected_hospitals),'near_flood_zone':len(nearby),'nearest_hospitals':nearest[['name','distance_to_affected_region_km','beds','flood_zone_status']].to_dict('records'),'near_buffer_m':near_buffer_m,'limitation':'Distances are straight-line spatial estimates; availability, access and capacity are not verified.'}
