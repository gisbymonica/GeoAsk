"""Provider-neutral constrained planner with explicit fallback metadata."""
import os
from backend.llm.fallback_parser import parse
from backend.models.planner import PlannerResponse,PlannerMetadata,PlannerPlan
from backend.settings import LLM_PROVIDER
def make_plan(query:str,allow_fallback:bool=True)->PlannerResponse:
 requested=LLM_PROVIDER.lower();model=os.getenv('LLM_MODEL') or None
 if requested=='fallback':return PlannerResponse(metadata=PlannerMetadata(requested_provider='fallback',actual_provider='fallback',model=None,mode='fallback',fallback_used=True),plan=parse(query))
 if requested=='gemini':
  try:
   from backend.llm.gemini_provider import make_mvp_plan
   plan=make_mvp_plan(query);return PlannerResponse(metadata=PlannerMetadata(requested_provider='gemini',actual_provider='gemini',model=model,mode='live',fallback_used=False),plan=plan)
  except Exception:
   if not allow_fallback:raise
   return PlannerResponse(metadata=PlannerMetadata(requested_provider='gemini',actual_provider='fallback',model=model,mode='fallback',fallback_used=True),plan=parse(query))
 raise ValueError(f'Unsupported LLM_PROVIDER: {requested}')
