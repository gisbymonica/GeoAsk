"""Run all deterministic GeoAsk MVP flood capabilities locally."""
import json,uuid
from datetime import datetime,timezone
from backend.settings import OUTPUTS,DATASETS
from backend.orchestration.registry import config
from backend.spatial.mvp_tools import identify_affected_areas,estimate_population_exposure,identify_affected_facilities,rank_shelter_candidates,generate_flood_summary
from backend.spatial.common import load_registered,metric
def main():
 start=datetime.now(timezone.utc);run_id=start.strftime('%Y%m%dT%H%M%SZ-')+uuid.uuid4().hex[:8];folder=OUTPUTS/run_id;folder.mkdir(parents=True)
 areas=identify_affected_areas(folder);population=estimate_population_exposure(folder);facilities=identify_affected_facilities(folder)
 # Recreate projected exposed polygons only for optional shelter proximity; source tool output stays WGS84.
 import geopandas as gpd
 exposed=gpd.read_file(folder/'exposed_population.geojson');shelters=rank_shelter_candidates(folder,exposed);results=[areas,population,facilities,shelters];summary=generate_flood_summary(folder,results)
 specs=config(DATASETS);manifest={'run_id':run_id,'query':'Deterministic local MVP pipeline','requested_tools':[r.tool_id for r in results]+['generate_flood_summary'],'dataset_ids':['flood_extent','wards','population','hospitals','facilities','shelters'],'source_paths':{k:specs[k]['path'] for k in specs if k in ['flood_extent','wards','population','hospitals','facilities','shelters']},'source_timestamps':{k:specs[k].get('data_timestamp') for k in specs if k in ['flood_extent','wards','population','hospitals','facilities','shelters']},'input_feature_counts':{k:len(load_registered(k)) for k in ['flood_extent','wards','population','hospitals','facilities','shelters']},'output_feature_counts':{r.tool_id:r.evidence.get('output_features',0) for r in results},'crs_transformations':'EPSG:4326 to locally estimated UTM for calculations; outputs exported as EPSG:4326','spatial_operations':['polygon intersection','area weighting','point-in-polygon','distance scoring'],'parameters':{'shelter_weights':{'distance_from_flood':0.5,'capacity':0.3,'affected_population_proximity':0.2}},'assumptions':summary.summary['key_assumptions'],'warnings':[w for r in results for w in r.warnings],'generated_output_files':[x for r in results for x in r.output_layers]+['summary.json','manifest.json'],'reliability_dimensions':summary.evidence['reliability']['dimensions'],'started_at':start.isoformat(),'finished_at':datetime.now(timezone.utc).isoformat()};(folder/'manifest.json').write_text(json.dumps(manifest,indent=2));print(json.dumps({'run_id':run_id,**summary.summary},indent=2))
if __name__=='__main__':main()
