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
    # Geo / beacon fields (populated from DB when available)
    lat: Optional[float] = None
    lng: Optional[float] = None
    beacon_radius_m: float = 20.0
    beacon_announcement: str = ""


class PointWithId(BaseModel):
    id: int
    site_id: int
    name: str
    description: str
    tags: List[str]
    summary: str
    image_url: str
    lat: Optional[float] = None
    lng: Optional[float] = None
    beacon_radius_m: float = 20.0
    beacon_announcement: str = ""


class FacilityWithId(BaseModel):
    id: int
    site_id: int
    type: str                  # toilet | rest | shop | first-aid
    label: str
    lat: float
    lng: float
    description: str = ""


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


class LocationNotification(BaseModel):
    type: str       # e.g. "beacon_entered"
    zone_id: str
    message: str


class LocationUpdate(BaseModel):
    session_id: str
    site_id: int    # required for backend beacon detection
    lat: float
    lng: float
    timestamp: Optional[str] = None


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


class AskRequest(BaseModel):
    session_id: str
    site_id: int
    message: str
    route_name: Optional[str] = None
    # Current GPS position forwarded from demo → backend → agents
    current_lat: Optional[float] = None
    current_lng: Optional[float] = None


class AskResponse(BaseModel):
    message: str
