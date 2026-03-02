import os
from dotenv import load_dotenv
import openai
import google.generativeai as genai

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
    openai.api_key = OPENAI_API_KEY
    response = openai.ChatCompletion.create(
        model=model,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message["content"].strip()


def call_gemini(prompt: str, model: str = "gemini-pro") -> str:
    """
    Call Google Gemini API with the given prompt.
    Returns the response as a string.
    """
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY not set in environment.")
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(model)
    response = model.generate_content(prompt)
    return response.text.strip()
