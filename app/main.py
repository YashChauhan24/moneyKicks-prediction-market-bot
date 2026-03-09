"""
FastAPI application: two competitors A and B, bet submission and Groq-based favor check.
"""
from fastapi import FastAPI, HTTPException

from app.models import BetRequest, BetFavorResponse, Competitor
from app.groq_service import evaluate_bet_favor
from app.config import settings

app = FastAPI(
    title="Prediction Bot API",
    description="Bet on competitors A or B; Groq (via LangChain) evaluates which competitor the bet favors.",
    version="1.0.0",
)


@app.get("/")
def root():
    return {
        "message": "Prediction Bot API",
        "docs": "/docs",
        "competitors": ["A", "B"],
        "evaluate": "POST /evaluate - submit a bet and get which competitor it favors (Groq)",
    }


@app.get("/health")
def health():
    return {"status": "ok", "groq_configured": bool(settings.groq_api_key)}


@app.post("/evaluate", response_model=BetFavorResponse)
def evaluate_bet(bet: BetRequest):
    """
    Submit a bet: competitor A (Yes/No), competitor B (Yes/No), description.
    Uses LangChain + Groq to determine which competitor the bet favors.
    """
    if not settings.groq_api_key:
        raise HTTPException(
            status_code=503,
            detail="GROQ_API_KEY is not set. Add it to .env and restart.",
        )
    try:
        return evaluate_bet_favor(
            competitor_a=bet.competitor_a,
            competitor_b=bet.competitor_b,
            description=bet.description,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/competitors")
def list_competitors():
    return {"competitors": [{"id": c.value, "name": f"Competitor {c.value}"} for c in Competitor]}
