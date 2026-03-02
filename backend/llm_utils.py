import os
from dotenv import load_dotenv
from openai import OpenAI
from google import genai
from typing import List, Dict, Any

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


def call_openai(prompt: str, model: str = "gpt-3.5-turbo") -> str:
    """
    Call OpenAI Chat API with the given prompt.
    Returns the response as a string.
    """
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY not set in environment.")
    
    client = OpenAI(api_key=OPENAI_API_KEY)
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content.strip()


def call_gemini(prompt: str, model_name: str = "gemini-3-flash-preview") -> str:
    """
    Call Google Gemini API with the given prompt using the new API format.
    Returns the response as a string.
    """
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY not set in environment.")
    
    # The client gets the API key from the environment variable `GEMINI_API_KEY`
    client = genai.Client()
    response = client.models.generate_content(
        model=model_name,
        contents=prompt
    )
    return response.text.strip()


def get_route_description(points_data: List[Dict[str, Any]]) -> str:
    """
    Generate a route description based on POI names, descriptions, and summaries.
    
    Args:
        points_data: List of dictionaries containing 'name', 'description', and 'summary' for each POI
    
    Returns:
        A generated description for the route
    """
    if not points_data:
        return "A custom route with no stops."
    
    # Format the POI data for the prompt
    poi_info = []
    for poi in points_data:
        name = poi.get('name', 'Unknown')
        description = poi.get('description', '')
        summary = poi.get('summary', '')
        poi_info.append(f"- {name}: {description} ({summary})")
    
    poi_text = "\n".join(poi_info)
    
    prompt = f"""Generate a compelling and informative route description based on the following points of interest:

{poi_text}

Create a 2-3 sentence description that:
1. Captures the theme or purpose of this route
2. Highlights key attractions or experiences
3. Appeals to potential visitors
4. Is engaging and descriptive

The description should flow naturally and not just list the locations."""
    
    try:
        # Try OpenAI first, fallback to Gemini if needed
        if OPENAI_API_KEY:
            return call_openai(prompt)
        elif GEMINI_API_KEY:
            return call_gemini(prompt)
        else:
            # Fallback description if no API keys are available
            poi_names = [poi.get('name', 'Unknown') for poi in points_data]
            return f"A curated route featuring {', '.join(poi_names[:-1])} and {poi_names[-1]}." if len(poi_names) > 1 else f"A visit to {poi_names[0]}."
    except Exception as e:
        print(f"Error generating route description: {e}")
        # Fallback description
        poi_names = [poi.get('name', 'Unknown') for poi in points_data]
        return f"A curated route featuring {', '.join(poi_names[:-1])} and {poi_names[-1]}." if len(poi_names) > 1 else f"A visit to {poi_names[0]}."


def generate_route_questions(route_descriptions: List[str]) -> List[str]:
    """
    Generate 5 short questions based on multiple route descriptions to help determine the best route.
    
    Args:
        route_descriptions: List of route descriptions
    
    Returns:
        A list of 5 short questions
    """
    if not route_descriptions:
        return [
            "What type of experience are you looking for?",
            "How much time do you have available?",
            "What are your main interests?",
            "Are you traveling alone or in a group?",
            "Do you prefer indoor or outdoor activities?"
        ]
    
    routes_text = "\n\n".join([f"Route {i+1}: {desc}" for i, desc in enumerate(route_descriptions)])
    
    prompt = f"""Based on these route descriptions, generate exactly 5 short questions (each question should be 5-15 words) that would help someone choose the best route for their needs:

{routes_text}

The questions should:
1. Be specific enough to distinguish between the available routes
2. Help identify personal preferences, interests, or constraints
3. Be easy to answer quickly
4. Cover different aspects like time, interests, group size, difficulty, etc.
5. Be phrased as questions, not statements

Format your response as a simple list of 5 questions, one per line, without numbering or bullet points."""
    
    try:
        # Try OpenAI first, fallback to Gemini if needed
        if OPENAI_API_KEY:
            response = call_openai(prompt)
        elif GEMINI_API_KEY:
            response = call_gemini(prompt)
        else:
            # Fallback questions if no API keys are available
            return [
                "What type of experience are you looking for?",
                "How much time do you have available?",
                "What are your main interests?",
                "Are you traveling alone or in a group?",
                "Do you prefer indoor or outdoor activities?"
            ]
        
        # Parse the response into individual questions
        questions = [q.strip() for q in response.split('\n') if q.strip()]
        
        # Ensure we have exactly 5 questions
        if len(questions) >= 5:
            return questions[:5]
        else:
            # Pad with generic questions if needed
            generic_questions = [
                "What type of experience are you looking for?",
                "How much time do you have available?",
                "What are your main interests?",
                "Are you traveling alone or in a group?",
                "Do you prefer indoor or outdoor activities?"
            ]
            return (questions + generic_questions)[:5]
            
    except Exception as e:
        print(f"Error generating route questions: {e}")
        # Fallback questions
        return [
            "What type of experience are you looking for?",
            "How much time do you have available?",
            "What are your main interests?",
            "Are you traveling alone or in a group?",
            "Do you prefer indoor or outdoor activities?"
        ]
