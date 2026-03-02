from fastapi import APIRouter, HTTPException, BackgroundTasks
from models import Route, RouteWithId, RouteDescriptionUpdate
from database_manager import DatabaseManager
from llm_utils import get_route_description
from typing import List
import threading

router = APIRouter()

def generate_and_update_description(route_data: dict, db: DatabaseManager, route_index: int):
    """Background task to generate and update route description"""
    try:
        # Extract point data for description generation
        points_data = []
        for stop in route_data.get('stops', []):
            if 'point' in stop:
                point = stop['point']
                points_data.append({
                    'name': point.get('name', ''),
                    'description': point.get('description', ''),
                    'summary': point.get('summary', '')
                })
        
        # Generate description
        description = get_route_description(points_data)
        
        # Update the route with the generated description
        route_data['description'] = description
        db.update_route(route_index, route_data)
        
        print(f"Generated description for route '{route_data.get('route_name', 'Unknown')}': {description}")
        
    except Exception as e:
        print(f"Error generating route description: {e}")

@router.get("/routes", response_model=List[RouteWithId])
def get_routes():
    db = DatabaseManager()
    return db.get_routes()

@router.post("/routes", response_model=Route)
def add_route(route: Route, background_tasks: BackgroundTasks):
    db = DatabaseManager()
    # Use model_dump() if available (Pydantic v2), otherwise fall back to dict() (Pydantic v1)
    try:
        route_dict = route.model_dump()
    except AttributeError:
        route_dict = route.dict()
    
    # Add the route first with empty description
    db.add_route(route_dict)
    
    # Get the index of the newly added route
    routes = db.get_routes()
    route_index = len(routes) - 1
    
    # Add background task to generate description
    background_tasks.add_task(
        generate_and_update_description,
        route_dict,
        db,
        route_index
    )
    
    return route

@router.put("/routes/{idx}", response_model=Route)
def update_route(idx: int, route: Route, background_tasks: BackgroundTasks):
    db = DatabaseManager()
    routes = db.get_routes()
    if idx < 0 or idx >= len(routes):
        raise HTTPException(status_code=404, detail="Route not found")
    
    # Use model_dump() if available (Pydantic v2), otherwise fall back to dict() (Pydantic v1)
    try:
        route_dict = route.model_dump()
    except AttributeError:
        route_dict = route.dict()
    
    db.update_route(idx, route_dict)
    
    # Add background task to regenerate description if stops changed
    background_tasks.add_task(
        generate_and_update_description,
        route_dict,
        db,
        idx
    )
    
    return route

@router.delete("/routes/{idx}")
def delete_route(idx: int):
    db = DatabaseManager()
    routes = db.get_routes()
    if idx < 0 or idx >= len(routes):
        raise HTTPException(status_code=404, detail="Route not found")
    db.delete_route(idx)
    return {"message": "Route deleted"}

@router.post("/routes/{route_id}/regenerate-description")
def regenerate_route_description(route_id: int):
    """Regenerate the description of a specific route by its ID using LLM"""
    db = DatabaseManager()
    
    # Get the route by ID to extract POI data
    route = db.get_route_by_id(route_id)
    
    if route is None:
        raise HTTPException(status_code=404, detail="Route not found")
    
    # Extract point data for description generation
    points_data = []
    for stop in route.get('stops', []):
        if 'point' in stop:
            point = stop['point']
            points_data.append({
                'name': point.get('name', ''),
                'description': point.get('description', ''),
                'summary': point.get('summary', '')
            })
    
    # Generate new description using LLM
    try:
        new_description = get_route_description(points_data)
        
        # Update the route description
        updated_route = db.update_route_description_by_id(route_id, new_description)
        
        if updated_route is None:
            raise HTTPException(status_code=500, detail="Failed to update route description")
        
        return {
            "message": "Route description regenerated successfully", 
            "route_id": route_id, 
            "description": new_description
        }
        
    except Exception as e:
        print(f"Error regenerating route description: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate route description")
