from fastapi import APIRouter, HTTPException, BackgroundTasks, Query
from models import Route, RouteWithId, QuestionUpdate
from database_manager import DatabaseManager
from llm_utils import get_route_description, generate_route_questions
from typing import List, Optional
import threading
import httpx
import base64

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
def get_routes(site_id: Optional[int] = Query(None, description="Filter routes by site ID")):
    db = DatabaseManager()
    return db.get_routes(site_id)

@router.post("/routes", response_model=RouteWithId)
def add_route(route: Route, background_tasks: BackgroundTasks):
    db = DatabaseManager()
    route_dict = route.model_dump()
    
    # Add the route first
    result = db.add_route(route_dict)
    if result is None:
        raise HTTPException(status_code=500, detail="Failed to create route")
    
    # Get the index of the newly added route for background task
    routes = db.get_routes()
    route_index = len(routes) - 1
    
    # Add background task to generate description
    background_tasks.add_task(
        generate_and_update_description,
        route_dict,
        db,
        route_index
    )
    
    return result

@router.put("/routes/{idx}", response_model=RouteWithId)
def update_route(idx: int, route: Route, background_tasks: BackgroundTasks):
    db = DatabaseManager()
    routes = db.get_routes()
    if idx < 0 or idx >= len(routes):
        raise HTTPException(status_code=404, detail="Route not found")
    
    route_dict = route.model_dump()
    result = db.update_route(idx, route_dict)
    if result is None:
        raise HTTPException(status_code=500, detail="Failed to update route")
    
    # Add background task to regenerate description if stops changed
    background_tasks.add_task(
        generate_and_update_description,
        route_dict,
        db,
        idx
    )
    
    return result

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


@router.get("/sites/{site_id}/questions")
def get_questions_for_site(site_id: int):
    """Get saved route questions for a specific site"""
    db = DatabaseManager()
    questions = db.get_questions(site_id=site_id)

    return {
        "site_id": site_id,
        "questions": [
            {
                "id": q.get("id"),
                "site_id": q.get("site_id"),
                "question": q.get("question", "")
            }
            for q in questions
            if q.get("id") is not None and q.get("question")
        ]
    }


@router.put("/questions/{question_id}")
def update_question(question_id: int, question_update: QuestionUpdate):
    """Update an existing question"""
    db = DatabaseManager()
    existing = db.get_question_by_id(question_id)

    if existing is None:
        raise HTTPException(status_code=404, detail="Question not found")

    updated = db.update_question(question_id, {"question": question_update.question})
    if updated is None:
        raise HTTPException(status_code=500, detail="Failed to update question")

    return {
        "id": updated.get("id"),
        "site_id": updated.get("site_id"),
        "question": updated.get("question", "")
    }


@router.get("/sites/{site_id}/route-questions")
def generate_questions_for_site(site_id: int):
    """Generate 5 short questions based on all route descriptions for a site to help determine the best route"""
    db = DatabaseManager()
    
    # Get all routes for the specified site
    routes = db.get_routes(site_id=site_id)
    
    if not routes:
        raise HTTPException(status_code=404, detail="No routes found for this site")
    
    # Extract descriptions from all routes
    route_descriptions = []
    for route in routes:
        description = route.get('description', '')
        if description:
            route_descriptions.append(description)
    
    if not route_descriptions:
        raise HTTPException(status_code=404, detail="No route descriptions found for this site")
    
    try:
        # Generate questions using LLM
        questions = generate_route_questions(route_descriptions)
        
        # Delete existing questions for this site
        db.delete_questions_by_site(site_id)
        
        # Insert new questions (limit to 5)
        saved_questions = []
        for question_text in questions[:5]:  # Ensure only 5 questions
            question_data = {
                "site_id": site_id,
                "question": question_text
            }
            result = db.add_question(question_data)
            if result:
                saved_questions.append(result)
        
        return {
            "site_id": site_id,
            "questions": [q["question"] for q in saved_questions],
            "total_routes": len(routes),
            "routes_with_descriptions": len(route_descriptions),
            "questions_saved": len(saved_questions)
        }
        
    except Exception as e:
        print(f"Error generating route questions: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate route questions")


@router.get("/sites/{site_id}/route-questions-audio")
async def get_audio_questions_for_site(site_id: int):
    """Generate 5 audio files of questions for each route in the site"""
    db = DatabaseManager()
    
    # Get existing questions for the site
    questions = db.get_questions(site_id=site_id)
    
    if not questions:
        raise HTTPException(status_code=404, detail="No questions found for this site. Please generate questions first using /sites/{site_id}/route-questions")
    
    # Limit to 5 questions
    questions_to_convert = questions[:5]
    audio_files = []
    
    try:
        async with httpx.AsyncClient() as client:
            for i, question in enumerate(questions_to_convert, 1):
                question_text = question.get("question", "")
                if not question_text:
                    continue
                
                # Call the TTS API
                tts_payload = {
                    "text": question_text,
                    "speaking_rate": 1.0
                }
                
                response = await client.post(
                    "http://dev-api.aisee.ai/text-to-speech",
                    json=tts_payload,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    audio_data = response.json()
                    audio_files.append({
                        "question_id": question.get("id"),
                        "question_text": question_text,
                        "audio_file": f"question_{i}_audio",
                        "audio_data": audio_data
                    })
                else:
                    print(f"TTS API error for question {i}: {response.status_code}")
    
        return {
            "site_id": site_id,
            "total_questions": len(questions_to_convert),
            "audio_files": audio_files
        }
        
    except Exception as e:
        print(f"Error generating audio for questions: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate audio for questions")
