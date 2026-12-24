from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator, model_validator

from assessment import FIELDS, MAX_VALUES, QUIZ, STREAMS, STRENGTHS, VALUES

Rating = Literal[1, 2, 3, 4, 5]


class Profile(BaseModel):
    """A student's answers."""
    name: str = Field(min_length=1, max_length=100)
    stage: Literal["school", "senior", "passed12", "college"]
    stream: Optional[str] = None  # Class 11-12 subjects
    field: Optional[str] = None   # what they study or studied in college
    marks: Optional[float] = Field(default=None, ge=0, le=100)
    quiz: Dict[str, Rating]
    strengths: Dict[str, Rating]
    values: List[str] = Field(default=[], max_length=MAX_VALUES)
    study: Literal["3", "5", "10"] = "10"
    budget: Literal["low", "medium", "high", "unsure"] = "unsure"
    likes: str = Field(default="", max_length=500)
    exclude: List[str] = Field(default=[], max_length=200)  # careers marked "not for me"

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, value):
        if not value.strip():
            raise ValueError("Please enter your name")
        return value.strip()

    @model_validator(mode="after")
    def complete(self):
        if set(self.quiz) != {q[0] for q in QUIZ}:
            raise ValueError("Please answer every activity question")
        if set(self.strengths) != set(STRENGTHS):
            raise ValueError("Please rate every strength")
        if not set(self.values) <= set(VALUES):
            raise ValueError("Unknown goal")
        if self.stage in ("senior", "passed12") and self.stream not in STREAMS:
            raise ValueError("Please choose your Class 11-12 subjects")
        if self.stage == "college" and self.field not in FIELDS:
            raise ValueError("Please choose what you study or studied")
        return self


class Step(BaseModel):
    when: str
    what: str
    links: Dict[str, str] = {}


class Fit(BaseModel):
    """Each part from 0 to 100. None means the student gave no usable answer for it."""
    interests: Optional[int]
    strengths: Optional[int]
    goals: Optional[int]


class CareerMatch(BaseModel):
    title: str
    group: str
    about: str
    level: str      # "Strong", "Good" or "Possible"
    score: float    # used for ordering only
    fit: Fit
    why: List[str]
    watch: List[str]
    route_status: str  # "open", "maybe" or "closed"
    route: str
    study_time: str
    cost: str
    pay: str
    exams: Dict[str, Optional[str]]
    skills: List[str]
    try_now: str
    backup: str
    plan: List[Step] = []


class InterestType(BaseModel):
    letter: str
    name: str
    about: str
    score: int  # 0 to 100


class Guidance(BaseModel):
    version: int = 2
    id: Optional[int] = None
    is_valid: bool = True
    message: str = ""
    summary: str = ""
    stream_advice: str = ""
    interests: List[InterestType] = []
    matches: List[CareerMatch] = []
    blocked: List[CareerMatch] = []  # would suit the student, but the route is closed from here


class ChatMessage(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    session_id: str = Field(max_length=100)
    context: Optional[Profile] = None


class ChatResponse(BaseModel):
    response: str
    intent: str
    suggestions: List[str] = []
