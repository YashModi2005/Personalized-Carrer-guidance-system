from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class UserAssessment(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    academic_percentage: float = Field(ge=0, le=100)
    interests: str = Field(max_length=1000)
    tech_skills: List[str] = Field(max_length=50)
    soft_skills: List[str] = Field(max_length=50)
    extracurriculars: str = Field(default="", max_length=1000)

    @field_validator("tech_skills", "soft_skills", mode="before")
    @classmethod
    def parse_skills(cls, value):
        if isinstance(value, str):
            value = value[:2000].split(",")
        return [s.strip() for s in value if s.strip()] if isinstance(value, list) else value


class MatchReason(BaseModel):
    source: str   # which answer it came from, e.g. "Interest"
    answer: str   # what the student typed
    matches: str  # the career keyword it matched


class CareerRecommendation(BaseModel):
    career_title: str
    match_level: str    # "Strong", "Good" or "Possible"
    match_score: float  # text similarity used for ordering; not a probability
    description: str
    why_it_matches: str
    reasons: List[MatchReason] = []
    recommended_skills: List[str]
    potential_jobs: List[str]
    salary_range: str
    growth_outlook: str
    learning_roadmap: List[str]
    core_challenges: str
    tech_stack: List[str]
    work_life_balance: str
    entry_difficulty: str
    top_employers: List[str]


class GuidanceResponse(BaseModel):
    is_valid: bool = True
    validation_message: str = ""
    career_details: List[CareerRecommendation] = []
    skill_gap: List[str] = []


class ChatMessage(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    session_id: str = Field(max_length=100)
    context: Optional[UserAssessment] = None


class ChatResponse(BaseModel):
    response: str
    intent: str
    suggestions: List[str] = []
