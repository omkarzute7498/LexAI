import sys
from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

sys.path.append(str(Path(__file__).resolve().parent.parent))
from services.crime_service import analyze_incident

router = APIRouter(prefix="/api/crime", tags=["crime-analyzer"])


class CrimeAnalysisRequest(BaseModel):
    incident_description: str


@router.post("/analyze")
def analyze(request: CrimeAnalysisRequest):
    return analyze_incident(request.incident_description)
