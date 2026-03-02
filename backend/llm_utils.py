import os
from dotenv import load_dotenv
from openai import OpenAI
from google import genai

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
