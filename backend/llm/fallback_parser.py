"""Exact, deterministic query-to-workflow mapping for supported MVP flood intents."""
from backend.models.planner import PlannerPlan,PlannedTool
ALL=['identify_affected_areas','estimate_population_exposure','identify_affected_facilities','rank_shelter_candidates','generate_flood_summary']
UNSUPPORTED={'route':'routing','travel':'travel-time analysis','traffic':'routing/live traffic','bed':'live hospital bed availability','capacity':'live hospital or shelter capacity','functioning':'live facility status','occupancy':'live shelter occupancy','safe':'safety or evacuation assurance'}
def parse(query:str)->PlannerPlan:
 q=query.lower();unsupported=[label for term,label in UNSUPPORTED.items() if term in q];tools=[]
 briefing=any(x in q for x in ('summarize','summary','briefing','situation report'))
 if briefing:tools=ALL.copy()
 else:
  if any(x in q for x in ('ward','wards','areas affected','show areas')):tools.append('identify_affected_areas')
  if any(x in q for x in ('people','population','exposed population','how many')):tools.append('estimate_population_exposure')
  if any(x in q for x in ('hospital','facility','facilities','critical','substation')):tools.append('identify_affected_facilities')
  if any(x in q for x in ('shelter','shelters','rank')):tools.append('rank_shelter_candidates')
 if unsupported:tools=[]
 warnings=[]
 if unsupported:warnings.append('Requested routing, live operational status, capacity, occupancy, or safety information is outside the current MVP.')
 if not tools and not unsupported:warnings.append('The query does not match a supported flood-analysis capability.')
 objective='Plan deterministic flood-impact analysis using registered local datasets.'
 return PlannerPlan(objective=objective,tools=[PlannedTool(tool_id=t) for t in tools],assumptions=['Analysis uses the supplied flood extent or registered local flood extent.'],unsupported_requests=unsupported,warnings=warnings)
