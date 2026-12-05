import importlib.util
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from backend.settings import ROOT,OUTPUTS,LLM_PROVIDER,DATASETS,TOOLS
from backend.orchestration.registry import config
from backend.api import planning,execution,runs,reports
app=FastAPI(title='GeoAsk Copilot')
for router in (planning.router,execution.router,runs.router,reports.router):app.include_router(router,prefix='/api')
app.mount('/outputs',StaticFiles(directory=OUTPUTS),name='outputs');app.mount('/sample-data',StaticFiles(directory=ROOT/'data'/'input'),name='sample-data');app.mount('/demo-run',StaticFiles(directory=ROOT/'data'/'demo_run',check_dir=False),name='demo-run')
@app.get('/api/health')
def health():return {'status':'ok','spatial_engine':'ready','provider':LLM_PROVIDER}
@app.get('/api/capabilities')
def capabilities():return {'llm_provider':LLM_PROVIDER,'available_tools':list(config(TOOLS)),'registered_datasets':list(config(DATASETS)),'routing_available':False,'cached_demo_available':(ROOT/'data'/'demo_run'/'manifest.json').exists(),'geospatial_libraries':{'geopandas':importlib.util.find_spec('geopandas') is not None,'shapely':importlib.util.find_spec('shapely') is not None,'rasterio':importlib.util.find_spec('rasterio') is not None}}
@app.get('/')
def index():return FileResponse(ROOT/'frontend'/'index.html')
app.mount('/frontend',StaticFiles(directory=ROOT/'frontend'),name='frontend')
