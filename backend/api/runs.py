import json
from fastapi import APIRouter, HTTPException
from backend.settings import OUTPUTS
router=APIRouter()
@router.get('/runs/{run_id}')
def get_run(run_id:str):
    path=OUTPUTS/run_id/'manifest.json'
    if not path.exists(): raise HTTPException(404,'Run not found')
    return json.loads(path.read_text())
