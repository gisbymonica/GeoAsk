"""Provider selector. Fallback remains the resilient default for local demos."""
from backend.llm.fallback_parser import parse
from backend.settings import LLM_PROVIDER
def make_plan(query):
 if LLM_PROVIDER.lower()=='fallback':return parse(query)
 if LLM_PROVIDER.lower()=='gemini':
  from backend.llm.gemini_provider import make_plan as gemini_plan
  return gemini_plan(query)
 raise ValueError(f'Unsupported LLM_PROVIDER: {LLM_PROVIDER}. Use fallback or gemini.')
