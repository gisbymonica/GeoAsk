import geopandas as gpd
from backend.spatial.common import metric
def run(shelters:gpd.GeoDataFrame,hazard:gpd.GeoDataFrame,exposed_population:int,buffer_m:int=250):
    if (shelters.capacity.astype(float)<0).any(): raise ValueError('Shelter capacity cannot be negative')
    h=metric(hazard); s=metric(shelters,h.crs); flood=h.union_all(); candidates=s[~s.intersects(flood.buffer(buffer_m))].copy(); centroid=flood.centroid
    candidates['distance_km']=candidates.geometry.distance(centroid)/1000; candidates['safety_score']=100
    candidates['capacity_score']=(candidates.capacity.astype(float).clip(upper=max(exposed_population,1))/max(exposed_population,1)*100).round(1); candidates['proximity_score']=(100-candidates.distance_km.clip(upper=20)*5).round(1)
    candidates['total_score']=(.4*candidates.safety_score+.35*candidates.capacity_score+.25*candidates.proximity_score).round(1); candidates['verification_status']=candidates.verified.map({True:'Field verification recorded',False:'Not field verified'}); candidates['recommendation_note']='Higher-ranked candidate based on currently available spatial data.'
    return candidates.sort_values('total_score',ascending=False),{'excluded_within_hazard_or_buffer':len(s)-len(candidates),'safety_buffer_m':buffer_m}
