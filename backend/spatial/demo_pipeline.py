"""Offline deterministic GeoAsk demonstration pipeline."""
import argparse, json, uuid
from datetime import datetime, timezone
from backend.settings import OUTPUTS, DATASETS
from backend.orchestration.registry import config
from backend.spatial.common import load_registered, export_geojson
from backend.spatial.population_exposure import run as population_run
from backend.spatial.critical_facilities import run as facilities_run
from backend.spatial.shelter_suitability import run as shelter_run
from backend.spatial.reliability import calculate

def main():
    p=argparse.ArgumentParser(); p.add_argument('--incident',default='sample_flood_extent'); a=p.parse_args()
    start=datetime.now(timezone.utc); run_id=start.strftime('%Y%m%dT%H%M%SZ-')+uuid.uuid4().hex[:8]; folder=OUTPUTS/run_id; folder.mkdir(parents=True)
    hazard=load_registered(a.incident,geometry_types=('Polygon','MultiPolygon')); pop=load_registered('population',('id','ward','population'),('Polygon','MultiPolygon')); facilities=load_registered('critical_facilities',('facility_id','name','type'),('Point','MultiPoint')); shelters=load_registered('shelters',('shelter_id','name','capacity','verified'),('Point','MultiPoint'))
    exposed,pop_summary=population_run(pop,hazard); affected,facility_summary=facilities_run(facilities,hazard); candidates,shelter_summary=shelter_run(shelters,hazard,pop_summary['estimated_exposed_population'])
    counts={'exposed_population_features':export_geojson(exposed,folder/'population_exposure.geojson'),'affected_facilities':export_geojson(affected,folder/'affected_facilities.geojson'),'candidate_shelters':export_geojson(candidates,folder/'candidate_shelters.geojson')}
    specs=config(DATASETS); used={k:specs[k] for k in ('population','critical_facilities','shelters',a.incident)}; reliability=calculate(used,counts)
    summary={'run_id':run_id,'population_exposure':pop_summary,'critical_facilities':facility_summary,'shelter_suitability':shelter_summary,'reliability':reliability}; (folder/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    manifest={'run_id':run_id,'incident_type':'flood','started_at':start.isoformat(),'finished_at':datetime.now(timezone.utc).isoformat(),'registered_source_datasets':used,'selected_tools':['population_exposure','critical_facilities','shelter_suitability'],'parameters':{'safety_buffer_m':250},'libraries':['GeoPandas','Shapely','PyProj','Pandas','NumPy','PyYAML','Pydantic'],'spatial_operations':['validation','UTM projection','intersection','area weighting','point-in-polygon','buffer','distance scoring','WGS84 export'],'crs_transformations':'EPSG:4326 → locally estimated UTM → EPSG:4326','input_counts':{'hazard':len(hazard),'population':len(pop),'facilities':len(facilities),'shelters':len(shelters)},'output_counts':counts,'assumptions':[pop_summary['assumption']],'warnings':['Synthetic illustrative demonstration data.'],'errors':[],'reliability':reliability,'generated_artifacts':['population_exposure.geojson','affected_facilities.geojson','candidate_shelters.geojson','summary.json','manifest.json'],'human_review_status':'Human review required before operational use.'}; (folder/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    print(f'Run {run_id}: exposed population {pop_summary["estimated_exposed_population"]}; affected facilities {len(affected)}; candidates {len(candidates)}')
if __name__ == '__main__': main()
