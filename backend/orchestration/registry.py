from pathlib import Path
import yaml
from backend.settings import TOOLS, DATASETS, ROOT
def config(path: Path):
    return yaml.safe_load(path.read_text())
def validate_step(step):
    tools, datasets = config(TOOLS), config(DATASETS)
    if step.tool_id not in tools: raise ValueError('Unknown tool')
    spec = tools[step.tool_id]
    if not set(step.datasets).issubset(datasets): raise ValueError('Unknown dataset')
    if not set(step.parameters).issubset(spec.get('allowed_parameters', [])): raise ValueError('Unrecognised parameter')
    if not set(spec['required_datasets']).issubset(step.datasets): raise ValueError('Missing required dataset')
    return spec, datasets
def dataset_path(ds): return ROOT / config(DATASETS)[ds]['path']
