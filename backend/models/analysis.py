from typing import Any
from pydantic import BaseModel,Field
class AnalysisResult(BaseModel):
 tool_id:str
 status:str='completed'
 summary:dict[str,Any]=Field(default_factory=dict)
 output_layers:list[str]=Field(default_factory=list)
 data_sources:list[str]=Field(default_factory=list)
 method:dict[str,Any]=Field(default_factory=dict)
 assumptions:list[str]=Field(default_factory=list)
 limitations:list[str]=Field(default_factory=list)
 warnings:list[str]=Field(default_factory=list)
 evidence:dict[str,Any]=Field(default_factory=dict)
