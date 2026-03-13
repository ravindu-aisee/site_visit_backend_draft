from pydantic import BaseModel
from typing import List, Optional


class Site(BaseModel):
    name: str
    description: str = ""
    location: str = ""


class SiteWithId(BaseModel):
    id: int
    name: str
    description: str = ""
    location: str = ""


class Point(BaseModel):
    site_id: int
    name: str
    description: str
    tags: List[str]
    summary: str
    image_url: str


class PointWithId(BaseModel):
    id: int
    site_id: int
    name: str
    description: str
    tags: List[str]
    summary: str
    image_url: str


class Stop(BaseModel):
    point: Point
    priority: str


class Route(BaseModel):
    site_id: int
    route_name: str
    stops: List[Stop]
    description: str = ""


class RouteWithId(BaseModel):
    id: int
    site_id: int
    route_name: str
    stops: List[Stop]
    description: str = ""


class Question(BaseModel):
    question: str
    site_id: int


class QuestionWithId(BaseModel):
    id: int
    question: str
    site_id: int


class Answer(BaseModel):
    question: str
    answer: str


class TourContext(BaseModel):
    selected_route_id: Optional[int] = None
    selected_route_name: Optional[str] = None
    answers: Optional[List[Answer]] = None
    phase: Optional[str] = None  # "guided_tour" | None


class TourRequest(BaseModel):
    site_id: int
    session_id: str
    message: Optional[str] = None
    context: Optional[TourContext] = None


class TourResponse(BaseModel):
    phase: str
    message: str
    # Phase 1 – onboarding
    questions: Optional[List[str]] = None
    # Phase 2 – route_selection
    recommended_route_id: Optional[int] = None
    recommended_route_name: Optional[str] = None
    # Any extra fields the agent may return
    extra: Optional[dict] = None


class QuestionUpdate(BaseModel):
    question: str
