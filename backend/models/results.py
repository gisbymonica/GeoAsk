from typing import Any
from pydantic import BaseModel
class ExecutionRequest(BaseModel):
    plan: dict[str, Any]
class RunResult(BaseModel):
    run_id: str
    status: str
    summary: dict[str, Any]
    artifacts: dict[str, str]
    reliability: dict[str, Any]
