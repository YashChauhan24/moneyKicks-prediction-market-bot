from enum import Enum
from typing import Literal
from pydantic import BaseModel, Field


class Competitor(str, Enum):
    A = "A"
    B = "B"


YesNo = Literal["Yes", "No"]


class BetRequest(BaseModel):
    competitor_a: YesNo = Field(..., description="Competitor A: Yes or No")
    competitor_b: YesNo = Field(..., description="Competitor B: Yes or No")
    description: str = Field(
        ...,
        min_length=1,
        description="Context or description of the bet (e.g. scenario, event)",
    )


class BetFavorResponse(BaseModel):
    favored_competitor: Competitor = Field(..., description="Which competitor the bet favors: A or B")
    confidence: str = Field(..., description="e.g. 'high', 'medium', 'low'")
    reasoning: str = Field(..., description="Short explanation from Groq")
