from fastapi import APIRouter,HTTPException
from shapely.geometry import shape
from backend.models.plans import PlanRequest
from backend.llm.planner import make_plan
router=APIRouter()
@router.post('/plan')
def plan(request:PlanRequest):
 try:
  p=make_plan(request.query)
  if request.hazard_geojson:
   geometry=request.hazard_geojson.get('geometry',request.hazard_geojson);g=shape(geometry)
   if g.geom_type not in ('Polygon','MultiPolygon') or g.is_empty or not g.is_valid: raise ValueError('Hazard must be a valid GeoJSON Polygon or MultiPolygon')
   p.hazard_geojson=request.hazard_geojson;p.assumptions.append('User-supplied flood extent is used for this run.')
  else:p.assumptions.append('Registered sample_flood_extent is used because no flood extent was supplied.')
  return p
 except Exception as exc: raise HTTPException(422,str(exc))
