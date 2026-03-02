from pydantic import BaseModel
from typing import List

class Point(BaseModel):
    name: str
    description: str
    tags: List[str]
    summary: str
    image_url: str

class Stop(BaseModel):
    point: Point
    priority: str

class Route(BaseModel):
    route_name: str
    stops: List[Stop]
    description: str = ""
