from fastapi import APIRouter, HTTPException
from .models import Route
from .database import InMemoryDatabase
from typing import List

router = APIRouter()
db = InMemoryDatabase()

@router.get("/routes", response_model=List[Route])
def get_routes():
    return db.get_routes()

@router.post("/routes", response_model=Route)
def add_route(route: Route):
    db.add_route(route.dict())
    return route

@router.put("/routes/{idx}", response_model=Route)
def update_route(idx: int, route: Route):
    routes = db.get_routes()
    if idx < 0 or idx >= len(routes):
        raise HTTPException(status_code=404, detail="Route not found")
    db.update_route(idx, route.dict())
    return route

@router.delete("/routes/{idx}")
def delete_route(idx: int):
    routes = db.get_routes()
    if idx < 0 or idx >= len(routes):
        raise HTTPException(status_code=404, detail="Route not found")
    db.delete_route(idx)
    return {"message": "Route deleted"}
