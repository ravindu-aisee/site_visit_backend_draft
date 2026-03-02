from fastapi import APIRouter, HTTPException
from models import Route
from database_manager import DatabaseManager
from typing import List

router = APIRouter()

@router.get("/routes", response_model=List[Route])
def get_routes():
    db = DatabaseManager()
    return db.get_routes()

@router.post("/routes", response_model=Route)
def add_route(route: Route):
    db = DatabaseManager()
    db.add_route(route.dict())
    return route

@router.put("/routes/{idx}", response_model=Route)
def update_route(idx: int, route: Route):
    db = DatabaseManager()
    routes = db.get_routes()
    if idx < 0 or idx >= len(routes):
        raise HTTPException(status_code=404, detail="Route not found")
    db.update_route(idx, route.dict())
    return route

@router.delete("/routes/{idx}")
def delete_route(idx: int):
    db = DatabaseManager()
    routes = db.get_routes()
    if idx < 0 or idx >= len(routes):
        raise HTTPException(status_code=404, detail="Route not found")
    db.delete_route(idx)
    return {"message": "Route deleted"}
