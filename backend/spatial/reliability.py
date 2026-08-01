"""Deterministic reliability scoring for GeoAsk analysis runs."""
from __future__ import annotations
from datetime import date
from typing import Any
import yaml
from backend.settings import ROOT

def _rating(score: int) -> str:
    return 'High' if score >= 85 else 'Moderate' if score >= 60 else 'Low'

def calculate(dataset_specs: dict[str, dict[str, Any]], outputs: dict[str, int], validation_ok: bool = True) -> dict[str, Any]:
    """Score independent evidence dimensions; never infer field verification."""
    all_timestamps = [x.get('data_timestamp') for x in dataset_specs.values()]
    complete = 100 if all(all_timestamps) else 50
    days = [(date.today()-date.fromisoformat(str(x))).days for x in all_timestamps if x]
    fresh = 100 if days and max(days) <= 365 else 40
    spatial = 85 if validation_ok else 0
    workflow = 100 if validation_ok and all(v >= 0 for v in outputs.values()) else 0
    dimensions = [
      {'dimension':'data_completeness','score':complete,'rating':_rating(complete),'reason':'Required dataset metadata was present.','evidence':list(dataset_specs),'limitations':['Illustrative data only.']},
      {'dimension':'data_freshness','score':fresh,'rating':_rating(fresh),'reason':'Registry timestamps evaluated against 365-day threshold.','evidence':all_timestamps,'limitations':['Freshness does not establish operational currency.']},
      {'dimension':'spatial_fitness','score':spatial,'rating':_rating(spatial),'reason':'CRS and geometry validation completed before projection.','evidence':['Projected CRS analysis'],'limitations':['Coverage is limited to the demo district.']},
      {'dimension':'workflow_validity','score':workflow,'rating':_rating(workflow),'reason':'Allowlisted tools completed with output artifacts.','evidence':outputs,'limitations':[]},
      {'dimension':'operational_verification','score':0,'rating':'Low','reason':'No incident-wide field verification provided.','evidence':[],'limitations':['Do not treat results as verified operational conditions.']},
    ]
    mean = sum(x['score'] for x in dimensions)/len(dimensions)
    overall = 'High' if mean >= 85 and dimensions[-1]['score'] >= 60 else ('Moderate' if mean >= 60 and dimensions[-1]['score'] >= 40 else 'Low')
    return {'overall':overall,'dimensions':dimensions}
