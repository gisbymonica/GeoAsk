from typing import Any
from pydantic import BaseModel,Field,field_validator
ALLOWED_TOOLS={'population_exposure','critical_facilities','shelter_suitability','incident_report','identify_affected_areas','estimate_population_exposure','identify_affected_facilities','rank_shelter_candidates','generate_flood_summary'}
class PlanStep(BaseModel):
 tool_id:str;datasets:list[str]=Field(default_factory=list);parameters:dict[str,Any]=Field(default_factory=dict)
 @field_validator('tool_id')
 @classmethod
 def known_tool(cls,v):
  if v not in ALLOWED_TOOLS: raise ValueError('Unknown registered tool')
  return v
class AnalysisPlan(BaseModel):
 query:str;incident_type:str='flood';objective:str;steps:list[PlanStep];hazard_geojson:dict|None=None;assumptions:list[str]=Field(default_factory=list);warnings:list[str]=Field(default_factory=list);confirmation_required:bool=True
class PlanRequest(BaseModel):
 query:str=Field(min_length=3,max_length=1000);hazard_geojson:dict|None=None;incident_id:str|None=None
