from pathlib import Path
import os
from dotenv import load_dotenv
ROOT=Path(__file__).resolve().parent.parent
load_dotenv(ROOT/'.env')
DATASETS=ROOT/'config'/'datasets.yaml'
TOOLS=ROOT/'config'/'tool_registry.yaml'
OUTPUTS=ROOT/'outputs'/'runs'
LLM_PROVIDER=os.getenv('LLM_PROVIDER','fallback')
