from fastapi import APIRouter, HTTPException
from backend.models.results import ExecutionRequest
from backend.models.plans import AnalysisPlan
from backend.orchestration.executor import execute
from backend.reporting.report_builder import build
from backend.settings import OUTPUTS
router=APIRouter()
@router.post('/execute')
def run(request: ExecutionRequest):
    try:
        plan=AnalysisPlan.model_validate(request.plan); run_id, manifest, artifacts=execute(plan); build(OUTPUTS/run_id,manifest); artifacts['report']=f'/api/runs/{run_id}/report'; return {'run_id':run_id,'status':'completed','summary':manifest['results'],'artifacts':artifacts,'reliability':manifest['reliability'],'evidence_trace':manifest['evidence_trace']}
    except Exception as exc: raise HTTPException(422, str(exc))
