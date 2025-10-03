# ≡ƒÄ¿ Omeyo Image Generation Integration

## Overview

The Omeyo platform now includes powerful image generation capabilities using Google's Imagen API. This feature creates forward-looking, text-free visualizations that help users envision their goals and aspirations.

## Key Features

### 1. **Forward-Looking Image Generation**
- Creates aspirational, future-oriented visualizations
- Automatically removes all text, numbers, and letters from images
- Optimized for motivational and goal-oriented content
- Supports multiple aspect ratios (1:1, 16:9, 9:16, 4:3)

### 2. **Vision Board Generation**
- Combines multiple goals into a cohesive vision board
- Creates unified visualizations of user aspirations
- Personalized based on user profile and personality type

### 3. **Personalization**
- Integrates with user profiles (totem animals, personality types)
- Adapts image style based on user preferences
- Context-aware generation based on user goals

## API Endpoints

### 1. Generate Single Image
**POST** `/generate-image`

```json
{
  "prompt": "A successful entrepreneur in a modern office",
  "negative_prompt": "dark, gloomy",  // optional
  "aspect_ratio": "16:9",  // optional, default: "1:1"
  "num_images": 2,  // optional, 1-4, default: 1
  "user_context": {  // optional
    "totem_animal": "eagle",
    "personality": "coach"
  }
}
```

**Response:**
```json
{
  "success": true,
  "images": [
    {
      "base64": "...",
      "mime_type": "image/png"
    }
  ],
  "original_prompt": "...",
  "enhanced_prompt": "..."
}
```

### 2. Generate Vision Board
**POST** `/generate-vision-board`

```json
{
  "goals": [
    "Run a marathon",
    "Start a business",
    "Learn a new language"
  ],
  "theme": "Personal Growth",  // optional
  "user_context": {...}  // optional
}
```

### 3. Test Endpoint
**GET** `/image-generation/test`

Verifies that the image generation service is configured correctly.

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

The following packages are required:
- `google-generativeai` - For Gemini API integration
- `google-cloud-aiplatform` - For Vertex AI/Imagen support
- `Pillow` - For image processing

### 2. Configure API Credentials

#### Option A: Using Google AI Studio (Simpler - Gemini only)
1. Get an API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Add to your `.env` file:
   ```
   GOOGLE_API_KEY=your_api_key_here
   GEMINI_API_KEY=your_api_key_here
   ```

#### Option B: Using Google Cloud (Full Imagen support)
1. Create a Google Cloud project
2. Enable the Vertex AI API
3. Create a service account with Vertex AI permissions
4. Download the service account key JSON file
5. Set up authentication:
   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account-key.json"
   ```
   Or add to `.env`:
   ```
   GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account-key.json
   GOOGLE_CLOUD_PROJECT=your-project-id
   GOOGLE_CLOUD_LOCATION=us-central1
   ```

### 3. Run the Application

```bash
cd /workspace
python -m uvicorn app.api:app --reload --host 0.0.0.0 --port 8000
```

## Frontend Integration

### Basic HTML/JavaScript Example

```javascript
// Generate a forward-looking image
async function generateImage(prompt) {
    const response = await fetch('http://localhost:8000/generate-image', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': 'Bearer YOUR_AUTH_TOKEN'  // if authenticated
        },
        body: JSON.stringify({
            prompt: prompt,
            aspect_ratio: '16:9',
            num_images: 1
        })
    });

    const data = await response.json();
    
    if (data.success && data.images.length > 0) {
        // Display the image
        const img = document.createElement('img');
        img.src = `data:${data.images[0].mime_type};base64,${data.images[0].base64}`;
        document.body.appendChild(img);
    }
}
```

### React Example

```jsx
import { useState } from 'react';

function ImageGenerator() {
    const [prompt, setPrompt] = useState('');
    const [images, setImages] = useState([]);
    const [loading, setLoading] = useState(false);

    const generateImage = async () => {
        setLoading(true);
        try {
            const response = await fetch('/api/generate-image', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ prompt })
            });
            const data = await response.json();
            if (data.success) {
                setImages(data.images);
            }
        } finally {
            setLoading(false);
        }
    };

    return (
        <div>
            <input 
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                placeholder="Describe your vision..."
            />
            <button onClick={generateImage} disabled={loading}>
                {loading ? 'Generating...' : 'Generate Vision'}
            </button>
            
            {images.map((img, idx) => (
                <img 
                    key={idx}
                    src={`data:${img.mime_type};base64,${img.base64}`}
                    alt="Generated vision"
                />
            ))}
        </div>
    );
}
```

## Image Generation Best Practices

### Prompt Guidelines

1. **Be Specific**: Provide detailed descriptions for better results
   - Γ¥î "Success"
   - Γ£à "A professional standing confidently in a modern office with city skyline view"

2. **Focus on Visuals**: Describe scenes, not concepts
   - Γ¥î "Happiness and achievement"
   - Γ£à "A person celebrating at a mountain summit with arms raised"

3. **Avoid Text References**: The system automatically removes text
   - Γ¥î "A motivational poster with the quote 'Dream Big'"
   - Γ£à "An inspiring sunrise over mountains with a winding path"

### Use Cases

1. **Goal Visualization**: Help users see their future achievements
2. **Daily Motivation**: Generate inspiring images for daily reflection
3. **Progress Milestones**: Create visual representations of progress
4. **Vision Boards**: Combine multiple goals into unified visualizations
5. **Personalized Coaching**: Generate images that match user personality

## Troubleshooting

### Common Issues

1. **"API key not found" Error**
   - Ensure `GOOGLE_API_KEY` or `GEMINI_API_KEY` is set in your `.env` file
   - Restart the application after adding the key

2. **"Imagen not available" Error**
   - Imagen requires Google Cloud setup with Vertex AI
   - The system will fall back to alternative methods

3. **Images Contain Text**
   - The system automatically adds negative prompts to avoid text
   - If text still appears, add explicit negative prompts

4. **Rate Limiting**
   - Google APIs have rate limits
   - Implement caching for frequently requested images
   - Consider queuing for bulk requests

### Performance Optimization

1. **Caching**: Store generated images to avoid redundant API calls
2. **Compression**: Compress base64 images before sending to frontend
3. **Lazy Loading**: Load images progressively in the UI
4. **Batch Processing**: Combine multiple requests when possible

## Security Considerations

1. **API Key Protection**: Never expose API keys in frontend code
2. **Rate Limiting**: Implement per-user rate limits
3. **Content Filtering**: Google's safety filters are enabled by default
4. **Input Validation**: Sanitize and validate all user inputs
5. **Authentication**: Require authentication for image generation

## Cost Considerations

- Google's Gemini API has free tiers with generous limits
- Imagen (via Vertex AI) has pay-per-use pricing
- Monitor usage to avoid unexpected charges
- Implement user quotas if necessary

## Testing

Test the integration using the provided frontend example:

1. Open `frontend_example.html` in a browser
2. Update the `API_BASE_URL` to match your backend URL
3. Try generating single images and vision boards
4. Test with different aspect ratios and prompts

## Future Enhancements

- [ ] Image editing capabilities
- [ ] Style transfer options
- [ ] Image-to-image generation
- [ ] Batch processing for multiple users
- [ ] Integration with user journey tracking
- [ ] Automated daily inspiration images
- [ ] Social sharing features
- [ ] Image history and favorites

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review Google's API documentation
3. Check API status at [Google Cloud Status](https://status.cloud.google.com/)
4. File an issue in the repository

## License

This integration follows the licensing terms of:
- Your application's license
- Google's API Terms of Service
- Generated images may be subject to usage restrictions

---

*Last updated: 2025*