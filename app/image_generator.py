import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
import asyncio

# Load environment variables
load_dotenv()

try:
    if not os.getenv("GOOGLE_API_KEY"):
        raise ValueError("GOOGLE_API_KEY not found in environment variables.")
    
    # Configure using the new SDK's approach
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
    client = genai.Client()
except Exception as e:
    print(f"Error configuring Google AI Client for image generation: {e}")
    client = None

async def generate_image_async(prompt: str):
    """
    Generates an image using Imagen based on a user prompt.
    Returns the image bytes or an error dictionary.
    """
    if not client:
        return {"error": "Image generation service is not configured."}

    # Prompt engineering based on user requirements
    engineered_prompt = (
        f"A photorealistic, cinematic image of: {prompt}. "
        "The image should have a forward-looking, optimistic, and inspiring mood. "
        "High detail, 4K resolution. "
        "Crucially, there must be absolutely no text, words, letters, or numbers in the image."
    )

    try:
        # The SDK call is synchronous, so we run it in a thread pool
        # to avoid blocking the FastAPI event loop.
        response = await asyncio.to_thread(
            client.models.generate_images,
            model='imagen-4.0-generate-001',
            prompt=engineered_prompt,
            config=types.GenerateImagesConfig(
                number_of_images=1,
                aspect_ratio="16:9",
                person_generation="dont_allow"
            )
        )

        if response.generated_images:
            image_bytes = response.generated_images[0].image.imageBytes
            return image_bytes
        else:
            print("Image generation returned no images. Response:", response)
            return {"error": "Image generation failed. The prompt might have been rejected by the safety filter."}

    except Exception as e:
        print(f"Error generating image with Imagen: {e}")
        return {"error": f"An error occurred during image generation: {str(e)}"}