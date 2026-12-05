from fastapi import APIRouter,HTTPException
from backend.models.plans import PlanRequest
from backend.llm.planner import make_plan
router=APIRouter()
@router.post('/plan')
def plan(request:PlanRequest):
 try:return make_plan(request.query)
 except Exception as exc:raise HTTPException(503,{'error':'planner_unavailable','detail':str(exc)})
