from pydantic import BaseModel
from typing import List

class Point(BaseModel):
    description: str
    tags: List[str]
    summary: str

class Stop(BaseModel):
    point: Point
    priority: str

class Route(BaseModel):
    route_name: str
    stops: List[Stop]
