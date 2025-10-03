"""
Image generation service using Google's Imagen API
Generates forward-looking, text-free images based on prompts
"""
import os
import base64
from typing import Optional, Dict, Any
import logging
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ImageGenerator:
    """Service for generating forward-looking images using Google's Imagen"""
    
    def __init__(self):
        """Initialize the Google Generative AI client"""
        self.api_key = os.getenv("GOOGLE_API_KEY", os.getenv("GEMINI_API_KEY"))
        if not self.api_key:
            raise ValueError("Google API key not found in environment variables")
        
        self.client = genai.Client(api_key=self.api_key)
        logger.info("Image Generator initialized successfully")
    
    def enhance_prompt_for_forward_looking(self, base_prompt: str) -> str:
        """
        Enhance the prompt to generate forward-looking, aspirational images without text
        
        Args:
            base_prompt: The original user prompt
            
        Returns:
            Enhanced prompt for better image generation
        """
        # Add modifiers to ensure the image is forward-looking and text-free
        enhanced = f"""Create a photorealistic, forward-looking visualization of: {base_prompt}
        
        Style requirements:
        - NO text, words, letters, or numbers in the image
        - Futuristic and aspirational perspective
        - Professional, modern aesthetic
        - Clear, high-quality visualization
        - Positive and optimistic tone
        - Focus on visual representation only
        - If depicting a person, show from behind or in silhouette looking forward
        - Use bright, hopeful lighting
        - Include elements that suggest progress, growth, or achievement
        """
        
        return enhanced
    
    async def generate_forward_looking_image(
        self, 
        prompt: str,
        negative_prompt: Optional[str] = None,
        aspect_ratio: str = "1:1",
        num_images: int = 1
    ) -> Dict[str, Any]:
        """
        Generate a forward-looking image based on the prompt
        
        Args:
            prompt: The user's description of what they want to visualize
            negative_prompt: Things to avoid in the image
            aspect_ratio: Aspect ratio for the image (e.g., "1:1", "16:9", "9:16")
            num_images: Number of images to generate (1-4)
            
        Returns:
            Dictionary containing image data and metadata
        """
        try:
            # Enhance the prompt for forward-looking visualization
            enhanced_prompt = self.enhance_prompt_for_forward_looking(prompt)
            
            # Add default negative prompt to avoid text
            default_negative = "text, words, letters, numbers, writing, labels, captions, watermarks, logos"
            if negative_prompt:
                full_negative_prompt = f"{default_negative}, {negative_prompt}"
            else:
                full_negative_prompt = default_negative
            
            logger.info(f"Generating image with prompt: {prompt[:100]}...")
            
            # Use Imagen 3 for image generation
            response = self.client.models.generate_images(
                model="imagen-3.0-generate-001",
                prompt=enhanced_prompt,
                config=types.GenerateImagesConfig(
                    negative_prompt=full_negative_prompt,
                    number_of_images=num_images,
                    aspect_ratio=aspect_ratio,
                    safety_filter_level="block_only_high",
                    person_generation="allow_all"
                )
            )
            
            # Process the response
            images = []
            for image in response.generated_images:
                image_data = {
                    "base64": base64.b64encode(image.image.data).decode('utf-8'),
                    "mime_type": image.image.mime_type
                }
                images.append(image_data)
            
            logger.info(f"Successfully generated {len(images)} image(s)")
            
            return {
                "success": True,
                "images": images,
                "original_prompt": prompt,
                "enhanced_prompt": enhanced_prompt,
                "aspect_ratio": aspect_ratio
            }
            
        except Exception as e:
            logger.error(f"Error generating image: {str(e)}")
            
            # Fallback to Gemini's image generation if Imagen fails
            try:
                logger.info("Falling back to Gemini image generation...")
                return await self._generate_with_gemini_fallback(prompt, aspect_ratio, num_images)
            except Exception as fallback_error:
                logger.error(f"Fallback also failed: {str(fallback_error)}")
                return {
                    "success": False,
                    "error": str(e),
                    "fallback_error": str(fallback_error)
                }
    
    async def _generate_with_gemini_fallback(
        self,
        prompt: str,
        aspect_ratio: str = "1:1",
        num_images: int = 1
    ) -> Dict[str, Any]:
        """
        Fallback method using Gemini's image generation capabilities
        
        Args:
            prompt: The user's description
            aspect_ratio: Aspect ratio for the image
            num_images: Number of images to generate
            
        Returns:
            Dictionary containing image data and metadata
        """
        enhanced_prompt = self.enhance_prompt_for_forward_looking(prompt)
        
        # Note: Gemini's current API might have different image generation capabilities
        # This is a placeholder for when Gemini adds direct image generation
        # For now, we'll return a message indicating the feature is in development
        
        return {
            "success": False,
            "error": "Direct image generation through Gemini is not yet available",
            "message": "Please ensure you have access to Google's Imagen API through Vertex AI",
            "suggestion": "You can use the generated prompt with other image generation services",
            "enhanced_prompt": enhanced_prompt
        }
    
    async def analyze_user_context(self, user_data: Optional[Dict[str, Any]] = None) -> str:
        """
        Analyze user context to personalize image generation
        
        Args:
            user_data: Optional user information (personality, goals, etc.)
            
        Returns:
            Context string to append to prompts
        """
        if not user_data:
            return ""
        
        context_parts = []
        
        # Add personality-based context
        if user_data.get("totem_animal"):
            context_parts.append(f"inspired by the spirit of a {user_data['totem_animal']}")
        
        if user_data.get("personality"):
            personality_styles = {
                "coach": "motivational and achievement-focused",
                "mentor": "wise and thoughtful",
                "friend": "warm and supportive",
                "therapist": "calming and reflective"
            }
            style = personality_styles.get(user_data["personality"], "inspiring")
            context_parts.append(f"with a {style} aesthetic")
        
        # Add goal-based context if available
        if user_data.get("current_goal"):
            context_parts.append(f"representing the journey toward {user_data['current_goal']}")
        
        return ", ".join(context_parts) if context_parts else ""
    
    async def generate_vision_board_image(
        self,
        goals: list[str],
        theme: Optional[str] = None,
        user_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate a vision board style image combining multiple goals
        
        Args:
            goals: List of user goals to visualize
            theme: Optional theme for the vision board
            user_data: Optional user information for personalization
            
        Returns:
            Dictionary containing vision board image data
        """
        # Combine goals into a cohesive prompt
        goals_text = ", ".join(goals[:5])  # Limit to 5 goals for clarity
        
        # Get user context
        user_context = await self.analyze_user_context(user_data)
        
        # Create vision board prompt
        vision_prompt = f"""Create a cohesive vision board visualization showing:
        Goals: {goals_text}
        Theme: {theme or 'personal growth and achievement'}
        {user_context}
        
        Style: Modern collage with seamless blending, no text or words,
        forward-looking perspective, aspirational and motivating,
        unified color scheme, professional quality
        """
        
        return await self.generate_forward_looking_image(
            prompt=vision_prompt,
            aspect_ratio="16:9",  # Wide format for vision boards
            num_images=1
        )


# Singleton instance
_image_generator_instance = None


def get_image_generator() -> ImageGenerator:
    """Get or create the singleton ImageGenerator instance"""
    global _image_generator_instance
    if _image_generator_instance is None:
        _image_generator_instance = ImageGenerator()
    return _image_generator_instance