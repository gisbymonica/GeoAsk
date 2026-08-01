"""Constrained offline planner for the documented demonstration intents."""
from backend.models.plans import AnalysisPlan, PlanStep
def parse(query: str) -> AnalysisPlan:
    q=query.lower(); steps=[PlanStep(tool_id='population_exposure',datasets=['population','sample_flood_extent'])]
    if any(x in q for x in ('facility','facilities','hospital','critical','school','utility')): steps.append(PlanStep(tool_id='critical_facilities',datasets=['critical_facilities','sample_flood_extent']))
    if any(x in q for x in ('shelter','evacuat','suitability','rank')): steps.append(PlanStep(tool_id='shelter_suitability',datasets=['shelters','sample_flood_extent']))
    steps.append(PlanStep(tool_id='incident_report'))
    return AnalysisPlan(query=query,objective='Assess illustrative flood impacts and candidate response locations.',steps=steps,assumptions=['Predefined demonstration flood footprint is used unless a valid hazard polygon is supplied.','Analysis is decision support and requires human review.'],warnings=['Sample data is illustrative and not operationally verified.'])
