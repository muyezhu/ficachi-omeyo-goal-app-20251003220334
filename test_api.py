import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from app.api import app

client = TestClient(app)

@patch('app.api.generate_image_async')
def test_generate_image_success(mock_generate_image):
    """
    Test the /generate-image endpoint for a successful response.
    """
    # Configure the mock to return dummy image bytes
    dummy_image_bytes = b"fake-image-data"
    mock_generate_image.return_value = dummy_image_bytes

    # Make the request to the endpoint
    response = client.post("/generate-image", json={"prompt": "a beautiful landscape"})

    # Assert the response
    assert response.status_code == 200
    assert response.content == dummy_image_bytes
    assert response.headers['content-type'] == 'image/png'
    mock_generate_image.assert_called_once_with("a beautiful landscape")

@patch('app.api.generate_image_async')
def test_generate_image_api_error(mock_generate_image):
    """
    Test the /generate-image endpoint for a failure case from the image generation service.
    """
    # Configure the mock to simulate an error from the API
    mock_generate_image.return_value = {"error": "Internal service error"}

    # Make the request to the endpoint
    response = client.post("/generate-image", json={"prompt": "a prompt that causes an error"})

    # Assert the response
    assert response.status_code == 500
    assert response.json() == {"detail": "Internal service error"}
    mock_generate_image.assert_called_once_with("a prompt that causes an error")

if __name__ == "__main__":
    pytest.main()