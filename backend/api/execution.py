import json,uuid,shutil
from datetime import datetime,timezone
from fastapi import APIRouter,HTTPException
from backend.models.results import ExecutionRequest
from backend.models.planner import PlannerResponse
from backend.settings import OUTPUTS,ROOT,DATASETS
from backend.orchestration.registry import config
from backend.spatial.mvp_tools import identify_affected_areas,estimate_population_exposure,identify_affected_facilities,rank_shelter_candidates,generate_flood_summary
from backend.reporting.report_builder import build
router=APIRouter()
def execute_mvp(response:PlannerResponse,run_id:str):
 folder=OUTPUTS/run_id;folder.mkdir(parents=True);selected=[x.tool_id for x in response.plan.tools];results=[]
 if 'identify_affected_areas' in selected:results.append(identify_affected_areas(folder))
 if 'estimate_population_exposure' in selected:results.append(estimate_population_exposure(folder))
 if 'identify_affected_facilities' in selected:results.append(identify_affected_facilities(folder))
 if 'rank_shelter_candidates' in selected:results.append(rank_shelter_candidates(folder))
 if 'generate_flood_summary' in selected:
  required={'identify_affected_areas','estimate_population_exposure','identify_affected_facilities','rank_shelter_candidates'}
  if not required.issubset({r.tool_id for r in results}):raise ValueError('Flood summary requires all four deterministic analysis tools')
  results.append(generate_flood_summary(folder,results,response.plan.objective))
 layers={name:f'/outputs/{run_id}/{name}' for r in results for name in r.output_layers if name.endswith('.geojson')};summary=next((r.summary for r in results if r.tool_id=='generate_flood_summary'),{});reliability=next((r.evidence.get('reliability') for r in results if r.tool_id=='generate_flood_summary'),{'overall':'Insufficient evidence','dimensions':[]});specs=config(DATASETS);manifest={'run_id':run_id,'created_at':datetime.now(timezone.utc).isoformat(),'query':response.plan.objective,'plan':response.plan.model_dump(),'planner_metadata':response.metadata.model_dump(),'results':{r.tool_id:r.summary for r in results},'evidence_trace':[r.evidence|{'tool_id':r.tool_id,'method':r.method} for r in results],'reliability':reliability,'data_sources':{k:specs[k] for k in specs if k in ['flood_extent','wards','population','hospitals','facilities','shelters']},'assumptions':[a for r in results for a in r.assumptions],'limitations':[a for r in results for a in r.limitations],'warnings':[a for r in results for a in r.warnings],'human_review_status':'User-confirmed plan executed.'};(folder/'manifest.json').write_text(json.dumps(manifest,indent=2));build(folder,manifest);return {'run_id':run_id,'status':'completed','summary':summary,'artifacts':layers|{'report':f'/api/runs/{run_id}/report','manifest':f'/outputs/{run_id}/manifest.json'},'reliability':reliability,'evidence_trace':manifest['evidence_trace']}
@router.post('/execute')
def run(request:ExecutionRequest):
 try:return execute_mvp(PlannerResponse.model_validate(request.plan),datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ-')+uuid.uuid4().hex[:8])
 except Exception as exc:raise HTTPException(422,{'error':'execution_failed','detail':str(exc)})
@router.get('/demo')
def demo():
 try:
  manifest=json.loads((ROOT/'data'/'demo_run'/'manifest.json').read_text());return {'cached':True,'run_id':'validated-demo','summary':json.loads((ROOT/'data'/'demo_run'/'summary.json').read_text()),'artifacts':{n:f'/demo-run/{n}' for n in ['affected_wards.geojson','exposed_population.geojson','affected_facilities.geojson','shelter_candidates.geojson']}|{'manifest':'/demo-run/manifest.json','report':'/demo-run/report.html'},'reliability':{'overall':'Low','dimensions':manifest.get('reliability_dimensions',[])},'evidence_trace':[]}
 except Exception as exc:raise HTTPException(404,{'error':'demo_unavailable','detail':str(exc)})

