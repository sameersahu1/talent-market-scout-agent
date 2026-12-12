
from typing import List, Literal
from pydantic import BaseModel, Field


class MarketInsight(BaseModel):
    finding: str
    confidence: Literal["High", "Medium", "Low"]
    postings_count: int = Field(ge=0)
    evidence: str


class Recommendations(BaseModel):
    suggested_job_title: str
    salary_min: float | None = None
    salary_max: float | None = None
    currency: str = "INR"
    top_skills: List[str] = []


class HiringOutlook(BaseModel):
    rating: Literal[
        "Favourable",
        "Competitive",
        "Hard to fill"
    ]
    reason: str


class RunNotes(BaseModel):
    questions_asked: List[str] = []
    answers_received: List[str] = []
    postings_analysed: int = 0
    assumptions: List[str] = []


class MarketBrief(BaseModel):
    role: str
    location: str
    summary: str
    insights: List[MarketInsight]
    recommendations: Recommendations
    hiring_outlook: HiringOutlook
    run_notes: RunNotes
