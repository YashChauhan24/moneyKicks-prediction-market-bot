"""
LangChain + Groq service to evaluate whether a bet favors competitor A or B.
"""
import json
import re
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.config import settings
from app.models import Competitor, BetFavorResponse


def get_groq_chain():
    """Build LangChain chain with ChatGroq."""
    if not settings.groq_api_key:
        raise ValueError("GROQ_API_KEY is not set in environment or .env")

    llm = ChatGroq(
        model=settings.groq_model,
        temperature=settings.groq_temperature,
        max_tokens=settings.groq_max_tokens,
        api_key=settings.groq_api_key,
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a neutral bet analyst using REAL-WORLD knowledge. You are given: Competitor A (Yes or No), Competitor B (Yes or No), and a description of a scenario or event. "
                "Your job: decide which competitor the bet FAVORS based on REALITY—i.e. which outcome is more likely to actually happen given geopolitics, alliances, history, and current facts. "
                "Do NOT simply favor the competitor marked Yes. Consider whether the scenario in the description is likely true or false in the real world; then favor the competitor (A or B) whose position (Yes or No) aligns with the more likely real-world outcome. "
                "Reply ONLY with valid JSON in this exact format (no markdown, no extra text): "
                '{{"favored": "A" or "B", "confidence": "high" or "medium" or "low", "reasoning": "brief explanation using real-world context"}}',
            ),
            (
                "human",
                "Competitor A: {competitor_a}. Competitor B: {competitor_b}. Description: {description}. "
                "Using real-world knowledge, which competitor (A or B) does the bet favor—i.e. whose position is more likely to be correct in reality? Give confidence and reasoning.",
            ),
        ]
    )

    chain = prompt | llm | StrOutputParser()
    return chain


def parse_favor_response(text: str) -> BetFavorResponse:
    """Parse LLM text into BetFavorResponse. Fallback to neutral if parse fails."""
    text = text.strip()
    # Remove markdown code blocks if present
    if "```" in text:
        text = re.sub(r"```(?:json)?\s*", "", text).replace("```", "").strip()
    try:
        data = json.loads(text)
        favored = data.get("favored", "A").upper()
        if favored not in ("A", "B"):
            favored = "A"
        return BetFavorResponse(
            favored_competitor=Competitor(favored),
            confidence=data.get("confidence", "medium").lower(),
            reasoning=data.get("reasoning", "Unable to determine."),
        )
    except (json.JSONDecodeError, ValueError):
        return BetFavorResponse(
            favored_competitor=Competitor.A,
            confidence="low",
            reasoning=f"Could not parse model response: {text[:200]}",
        )


def evaluate_bet_favor(
    competitor_a: str, competitor_b: str, description: str
) -> BetFavorResponse:
    """
    Use Groq via LangChain to determine whether the bet favors competitor A or B.
    """
    chain = get_groq_chain()
    result_text = chain.invoke(
        {
            "competitor_a": competitor_a,
            "competitor_b": competitor_b,
            "description": description,
        }
    )
    return parse_favor_response(result_text)
