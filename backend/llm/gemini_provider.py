"""Gemini adapter for constrained GeoAsk planning; it cannot execute analysis."""
import json,os,re
import httpx
from backend.models.plans import AnalysisPlan
from backend.orchestration.registry import config
from backend.settings import DATASETS,TOOLS
SYSTEM_INSTRUCTION='''You are a disaster-analysis workflow planner. Select only approved tools. Do not execute analysis. Never generate code, paths, SQL, shell commands, datasets, spatial results, or confidence scores. Return only valid JSON matching the supplied schema. Do not call any shelter or route safe.'''
class GeminiProviderError(RuntimeError): pass
def _public_context():
 tools=config(TOOLS);datasets=config(DATASETS)
 return {'tools':{k:{'description':v.get('description'),'required_datasets':v.get('required_datasets'),'allowed_parameters':v.get('allowed_parameters',[]),'incident_types':v.get('incident_types')} for k,v in tools.items()},'dataset_ids':list(datasets)}
def _extract_json(text):
 match=re.search(r'\{.*\}',text.strip(),re.S)
 if not match:raise GeminiProviderError('Gemini did not return a JSON plan')
 try:return json.loads(match.group(0))
 except json.JSONDecodeError as exc:raise GeminiProviderError('Gemini returned malformed JSON') from exc
def make_plan(query):
 key=os.getenv('GEMINI_API_KEY')
 if not key:raise GeminiProviderError('GEMINI_API_KEY is required when LLM_PROVIDER=gemini')
 model=os.getenv('LLM_MODEL','gemini-2.5-flash');prompt={'instruction':SYSTEM_INSTRUCTION,'query':query,'approved_context':_public_context(),'required_schema':AnalysisPlan.model_json_schema()}
 body={'systemInstruction':{'parts':[{'text':SYSTEM_INSTRUCTION}]},'contents':[{'role':'user','parts':[{'text':json.dumps(prompt)}]}],'generationConfig':{'responseMimeType':'application/json','temperature':0}}
 try:
  r=httpx.post(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',headers={'x-goog-api-key':key,'Content-Type':'application/json'},json=body,timeout=30);r.raise_for_status();text=r.json()['candidates'][0]['content']['parts'][0]['text']
 except httpx.TimeoutException as exc:raise GeminiProviderError('Gemini request timed out') from exc
 except (httpx.HTTPError,KeyError,IndexError,TypeError) as exc:raise GeminiProviderError('Gemini provider request failed') from exc
 return AnalysisPlan.model_validate(_extract_json(text))

MVP_SYSTEM_PROMPT = '''You are a workflow planner for a flood-response GIS application.
You do not perform geospatial analysis.
You may select tools only from the supplied allowlist.
The application supports only identifying affected areas, estimating population exposure, identifying affected facilities, ranking shelter candidates, and generating a flood-impact summary.
You must not generate Python, SQL, shell commands, file paths, output paths or arbitrary GIS operations.
You must not invent datasets, fields, analysis results, confidence scores, hospital capacity, road status or shelter occupancy.
When a request requires unsupported information, add it to unsupported_requests.
Do not describe any facility, shelter, route or area as safe, functioning, damaged or unavailable unless operational information is supplied.
Return only JSON matching the supplied schema.'''
def make_mvp_plan(query):
 from backend.models.planner import PlannerPlan,TOOL_IDS
 key=os.getenv('GEMINI_API_KEY')
 if not key:raise GeminiProviderError('GEMINI_API_KEY is required when LLM_PROVIDER=gemini')
 model=os.getenv('LLM_MODEL','gemini-2.5-flash')
 prompt={'query':query,'allowlisted_tools':TOOL_IDS,'required_schema':PlannerPlan.model_json_schema()}
 body={'systemInstruction':{'parts':[{'text':MVP_SYSTEM_PROMPT}]},'contents':[{'role':'user','parts':[{'text':json.dumps(prompt)}]}],'generationConfig':{'responseMimeType':'application/json','temperature':0}}
 try:
  r=httpx.post(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',headers={'x-goog-api-key':key,'Content-Type':'application/json'},json=body,timeout=30);r.raise_for_status();text=r.json()['candidates'][0]['content']['parts'][0]['text']
 except httpx.TimeoutException as exc:raise GeminiProviderError('Gemini request timed out') from exc
 except (httpx.HTTPError,KeyError,IndexError,TypeError) as exc:raise GeminiProviderError('Gemini provider request failed') from exc
 return PlannerPlan.model_validate(_extract_json(text))
