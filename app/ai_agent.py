import os
from google import genai
from dotenv import load_dotenv
import asyncio

load_dotenv()

# Configure the new SDK
try:
    if not os.getenv("GOOGLE_API_KEY"):
        raise ValueError("GOOGLE_API_KEY not found in environment variables.")
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
except Exception as e:
    print(f"Error configuring Google AI Client for text generation: {e}")

# Initialize the generative model globally.
try:
    model = genai.GenerativeModel("gemini-1.5-flash-latest")
except Exception as e:
    print(f"Error initializing GenerativeModel for text: {e}")
    model = None

async def call_gemini_api(full_prompt: str) -> str:
    """
    Calls the Gemini API with the given prompt and returns the response text.
    This is an asynchronous function using the new google-genai SDK.
    """
    if model is None:
        print("Error: GenerativeModel is not initialized.")
        return "Error: AI service is not configured."

    try:
        # Use the asynchronous method from the new SDK
        response = await model.generate_content_async(full_prompt)

        if response and response.text:
            return response.text
        elif response and not response.text and response.candidates:
            print(f"Warning: Gemini response text is empty. Candidates: {response.candidates}")
            return "AI model returned an empty response."
        else:
            print("Warning: Gemini response or response.text is empty.")
            return "AI model returned an empty or unexpected response."
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        return f"Error communicating with AI service: {str(e)}"