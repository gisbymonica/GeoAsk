import json,uuid,geopandas as gpd
from datetime import datetime,timezone
from shapely.geometry import shape
from backend.models.plans import AnalysisPlan
from backend.orchestration.registry import validate_step,dataset_path
from backend.settings import OUTPUTS
from backend.spatial.common import load,geojson
from backend.spatial import population_exposure,critical_facilities,shelter_suitability,hospital_proximity
def _hazard(plan):
 if not plan.hazard_geojson:return load(dataset_path('sample_flood_extent')),'registered sample_flood_extent'
 raw=plan.hazard_geojson;geometry=raw.get('geometry',raw);g=shape(geometry)
 if g.geom_type not in ('Polygon','MultiPolygon') or g.is_empty or not g.is_valid:raise ValueError('Hazard must be a valid GeoJSON Polygon or MultiPolygon')
 return gpd.GeoDataFrame([{'incident_id':'user-supplied-flood','name':'User supplied flood extent'}],geometry=[g],crs='EPSG:4326'),'user supplied GeoJSON flood extent'
def execute(plan):
 run_id=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ-')+uuid.uuid4().hex[:8];folder=OUTPUTS/run_id;folder.mkdir(parents=True);results,artifacts,trace,exposed={}, {}, [],0;hazard,hazard_source=_hazard(plan);(folder/'hazard.geojson').write_text(geojson(hazard));artifacts['hazard']=f'/outputs/{run_id}/hazard.geojson';population_output=None
 for step in plan.steps:
  spec,_=validate_step(step);started=datetime.now(timezone.utc).isoformat();output=None
  if step.tool_id=='population_exposure':output,results['population_exposure']=population_exposure.run(load(dataset_path('population')),hazard);exposed=results['population_exposure']['estimated_exposed_population'];population_output=output
  elif step.tool_id=='critical_facilities':output,results['critical_facilities']=critical_facilities.run(load(dataset_path('critical_facilities')),hazard)
  elif step.tool_id=='shelter_suitability':output,results['shelter_suitability']=shelter_suitability.run(load(dataset_path('shelters')),hazard,exposed)
  elif step.tool_id=='incident_report':continue
  if output is not None:name=step.tool_id+'.geojson';(folder/name).write_text(geojson(output));artifacts[step.tool_id]=f'/outputs/{run_id}/{name}'
  trace.append({'tool_id':step.tool_id,'started_at':started,'finished_at':datetime.now(timezone.utc).isoformat(),'datasets':step.datasets,'parameters':step.parameters,'validation_status':'passed','operations':'GeoPandas validation, shared projected CRS spatial analysis, WGS84 GeoJSON export','output_features':0 if output is None else len(output),'limitations':spec['limitations']})
 hospitals,results['hospital_proximity']=hospital_proximity.run(load(dataset_path('hospitals')),hazard,population_output);(folder/'hospitals.geojson').write_text(geojson(hospitals));artifacts['hospitals']=f'/outputs/{run_id}/hospitals.geojson'
 reliability={'overall':'Low','dimensions':[{'name':'data_completeness','score':100,'rating':'High','reason':'Required illustrative datasets were present.'},{'name':'data_freshness','score':60,'rating':'Moderate','reason':'Sample data timestamps are recorded.'},{'name':'spatial_fitness','score':85,'rating':'High','reason':'Area and distance computed in projected CRS.'},{'name':'workflow_validity','score':100,'rating':'High','reason':'Allowlisted deterministic tools validated before execution.'},{'name':'operational_verification','score':0,'rating':'Low','reason':'No live field verification supplied.'}]};manifest={'run_id':run_id,'created_at':datetime.now(timezone.utc).isoformat(),'query':plan.query,'plan':plan.model_dump(),'hazard_source':hazard_source,'results':results,'evidence_trace':trace,'reliability':reliability,'human_review_status':'Approved structured plan executed.'};(folder/'manifest.json').write_text(json.dumps(manifest,indent=2));artifacts['manifest']=f'/outputs/{run_id}/manifest.json';return run_id,manifest,artifacts
