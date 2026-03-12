from fastapi import APIRouter, HTTPException, Query
from models import Route, RouteWithId, QuestionUpdate
from database_manager import DatabaseManager
from typing import List, Optional
from logger import get_logger
import httpx

logger = get_logger(__name__)

router = APIRouter()


@router.get("/routes", response_model=List[RouteWithId])
def get_routes(
    site_id: Optional[int] = Query(None, description="Filter routes by site ID"),
):
    logger.info(f"[GET /routes] site_id={site_id}")
    db = DatabaseManager()
    routes = db.get_routes(site_id)
    logger.info(f"[GET /routes] Returning {len(routes)} route(s)")
    return routes


@router.post("/routes", response_model=RouteWithId)
def add_route(route: Route):
    logger.info(f"[POST /routes] Input: {route.model_dump()}")
    db = DatabaseManager()
    route_dict = route.model_dump()
    result = db.add_route(route_dict)
    if result is None:
        logger.error("[POST /routes] DB returned None — failed to create route")
        raise HTTPException(status_code=500, detail="Failed to create route")
    logger.info(f"[POST /routes] Created route id={result.get('id')}")
    return result


@router.put("/routes/{idx}", response_model=RouteWithId)
def update_route(idx: int, route: Route):
    logger.info(f"[PUT /routes/{idx}] Input: {route.model_dump()}")
    db = DatabaseManager()
    routes = db.get_routes()
    if idx < 0 or idx >= len(routes):
        logger.warning(f"[PUT /routes/{idx}] Not found (total={len(routes)})")
        raise HTTPException(status_code=404, detail="Route not found")
    route_dict = route.model_dump()
    result = db.update_route(idx, route_dict)
    if result is None:
        logger.error(f"[PUT /routes/{idx}] DB returned None — failed to update")
        raise HTTPException(status_code=500, detail="Failed to update route")
    logger.info(f"[PUT /routes/{idx}] Updated successfully")
    return result


@router.delete("/routes/{idx}")
def delete_route(idx: int):
    logger.info(f"[DELETE /routes/{idx}]")
    db = DatabaseManager()
    routes = db.get_routes()
    if idx < 0 or idx >= len(routes):
        logger.warning(f"[DELETE /routes/{idx}] Not found (total={len(routes)})")
        raise HTTPException(status_code=404, detail="Route not found")
    db.delete_route(idx)
    logger.info(f"[DELETE /routes/{idx}] Deleted successfully")
    return {"message": "Route deleted"}


@router.get("/sites/{site_id}/questions")
def get_questions_for_site(site_id: int):
    """Get saved route questions for a specific site"""
    logger.info(f"[GET /sites/{site_id}/questions]")
    db = DatabaseManager()
    questions = db.get_questions(site_id=site_id)
    filtered = [
        {
            "id": q.get("id"),
            "site_id": q.get("site_id"),
            "question": q.get("question", ""),
        }
        for q in questions
        if q.get("id") is not None and q.get("question")
    ]
    logger.info(
        f"[GET /sites/{site_id}/questions] Returning {len(filtered)} question(s)"
    )
    return {"site_id": site_id, "questions": filtered}


@router.put("/questions/{question_id}")
def update_question(question_id: int, question_update: QuestionUpdate):
    """Update an existing question"""
    logger.info(f"[PUT /questions/{question_id}] new_text={question_update.question!r}")
    db = DatabaseManager()
    existing = db.get_question_by_id(question_id)

    if existing is None:
        logger.warning(f"[PUT /questions/{question_id}] Not found")
        raise HTTPException(status_code=404, detail="Question not found")

    updated = db.update_question(question_id, {"question": question_update.question})
    if updated is None:
        logger.error(f"[PUT /questions/{question_id}] DB returned None")
        raise HTTPException(status_code=500, detail="Failed to update question")

    logger.info(f"[PUT /questions/{question_id}] Updated successfully")
    return {
        "id": updated.get("id"),
        "site_id": updated.get("site_id"),
        "question": updated.get("question", ""),
    }


@router.post("/sites/{site_id}/questions/bulk")
def save_questions_for_site(site_id: int, questions: List[str]):
    """Save questions for a site."""
    logger.info(
        f"[POST /sites/{site_id}/questions/bulk] Saving {len(questions)} question(s): {questions}"
    )
    db = DatabaseManager()
    db.delete_questions_by_site(site_id)
    saved = []
    for q_text in questions[:5]:
        result = db.add_question({"site_id": site_id, "question": q_text})
        if result:
            saved.append(result)
    logger.info(
        f"[POST /sites/{site_id}/questions/bulk] Saved {len(saved)} question(s)"
    )
    return {
        "site_id": site_id,
        "questions_saved": len(saved),
        "questions": [q.get("question") for q in saved],
    }


@router.get("/sites/{site_id}/route-questions-audio")
async def get_audio_questions_for_site(site_id: int):
    """Generate 5 audio files of questions for each route in the site"""
    db = DatabaseManager()

    # Get existing questions for the site
    questions = db.get_questions(site_id=site_id)

    if not questions:
        raise HTTPException(
            status_code=404,
            detail="No questions found for this site. Please generate questions first using /sites/{site_id}/route-questions",
        )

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
                tts_payload = {"text": question_text, "speaking_rate": 1.0}

                response = await client.post(
                    "http://dev-api.aisee.ai/text-to-speech",
                    json=tts_payload,
                    headers={"Content-Type": "application/json"},
                )

                if response.status_code == 200:
                    audio_data = response.json()
                    audio_files.append(
                        {
                            "question_id": question.get("id"),
                            "question_text": question_text,
                            "audio_file": f"question_{i}_audio",
                            "audio_data": audio_data,
                        }
                    )
                else:
                    print(f"TTS API error for question {i}: {response.status_code}")

        return {
            "site_id": site_id,
            "total_questions": len(questions_to_convert),
            "audio_files": audio_files,
        }

    except Exception as e:
        print(f"Error generating audio for questions: {e}")
        raise HTTPException(
            status_code=500, detail="Failed to generate audio for questions"
        )
