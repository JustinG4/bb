"""Endpoints for sports betting analysis."""

from typing import Any, Dict, List, Optional

from fastapi import APIRouter
from pydantic import BaseModel

from langchain_agent import analyze_sports_betting, SportsBettingResponse

router = APIRouter(prefix="/sports-betting", tags=["sports-betting"])

# In-memory store for analysis history
_analysis_history: List[Dict[str, Any]] = []


class AnalysisRequest(BaseModel):
    """Request model for sports betting analysis."""
    query: str
    session_id: Optional[str] = None


@router.post("/analyze/", response_model=Dict[str, Any])
async def analyze(request: AnalysisRequest) -> Dict[str, Any]:
    """Analyze a sports betting query using the LangChain agent."""
    result: SportsBettingResponse = await analyze_sports_betting(
        request.query, request.session_id
    )
    response = result.dict()
    response["session_id"] = request.session_id

    # Store minimal info in history
    _analysis_history.append(
        {
            "query": result.query,
            "session_id": request.session_id,
            "total_matches": len(result.matches),
            "confidence_level": result.confidence_level,
        }
    )
    return response


@router.get("/history/", response_model=List[Dict[str, Any]])
async def history() -> List[Dict[str, Any]]:
    """Return history of recent analyses."""
    return _analysis_history
