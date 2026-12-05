from typing import Literal
from pydantic import BaseModel,Field,field_validator
TOOL_IDS=('identify_affected_areas','estimate_population_exposure','identify_affected_facilities','rank_shelter_candidates','generate_flood_summary')
class PlannedTool(BaseModel):
 tool_id:Literal['identify_affected_areas','estimate_population_exposure','identify_affected_facilities','rank_shelter_candidates','generate_flood_summary']
 parameters:dict=Field(default_factory=dict)
 @field_validator('parameters')
 @classmethod
 def no_command_content(cls,v):
  if any(any(x in str(value).lower() for x in ('python','sql','shell','/','\\')) for value in v.values()):raise ValueError('Tool parameters cannot contain commands or paths')
  return v
class PlannerPlan(BaseModel):
 incident_type:Literal['flood']='flood'
 objective:str
 tools:list[PlannedTool]
 assumptions:list[str]=Field(default_factory=list)
 missing_information:list[str]=Field(default_factory=list)
 unsupported_requests:list[str]=Field(default_factory=list)
 warnings:list[str]=Field(default_factory=list)
 requires_confirmation:bool=True
class PlannerMetadata(BaseModel):
 requested_provider:str
 actual_provider:str
 model:str|None=None
 mode:Literal['live','fallback']
 fallback_used:bool
class PlannerResponse(BaseModel):
 metadata:PlannerMetadata
 plan:PlannerPlan
