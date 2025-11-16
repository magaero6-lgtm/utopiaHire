from typing import List

from pydantic import BaseModel


class InsightMetric(BaseModel):
    label: str
    value: float
    description: str


class InsightRecommendation(BaseModel):
    title: str
    detail: str


class CareerInsightsResponse(BaseModel):
    summary: str
    metrics: List[InsightMetric]
    recommendations: List[InsightRecommendation]
    skill_gaps: List[str]
    weekly_plan: List[str]
    recent_activity: List[str]
