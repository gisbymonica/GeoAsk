from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse
from backend.settings import OUTPUTS
router=APIRouter()
@router.get('/runs/{run_id}/report')
def report(run_id:str):
    path=OUTPUTS/run_id/'report.html'
    if not path.exists(): raise HTTPException(404,'Report not found')
    return HTMLResponse(path.read_text())
