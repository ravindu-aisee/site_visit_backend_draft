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

class QuestionUpdate(BaseModel):
    question: str
