import geopandas as gpd
from backend.spatial.common import metric
PRIORITY={'hospital':'critical','ambulance':'critical','fire':'critical','police':'critical','electrical':'high','water':'high','communications':'high','school':'high','childcare':'high','eldercare':'high','shelter':'high','fuel':'high','substation':'high','telecom':'high'}
def run(facilities:gpd.GeoDataFrame,hazard:gpd.GeoDataFrame):
    if not {'facility_id','name','type'}.issubset(facilities.columns): raise ValueError('Missing facility fields')
    h=metric(hazard); f=metric(facilities,h.crs); affected=f[f.intersects(h.union_all())].copy(); affected['priority']=affected.type.str.lower().map(PRIORITY).fillna('medium')
    return affected,{'count_by_type':affected.type.value_counts().to_dict(),'count_by_priority':affected.priority.value_counts().to_dict()}
