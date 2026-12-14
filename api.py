

import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = "https://api.pitchapi.dev/v1"
API_KEY = os.getenv("PITCHAPI_API_KEY")


def fetch_data(endpoint, params=None, headers=None):
    """Fetch football data from PitchAPI."""

    if not API_KEY:
        raise ValueError("PitchAPI API key is not configured.")

    url = f"{API_BASE_URL}/{endpoint.lstrip('/')}"

    request_headers = {
        "X-API-KEY": API_KEY
    }

    if headers:
        request_headers.update(headers)

    response = requests.get(
        url,
        params=params,
        headers=request_headers,
        timeout=20
    )

    response.raise_for_status()

    return response.json()


def test_api_connection():
    """Test the PitchAPI connection."""

    try:
        data = fetch_data("leagues")
        return {
            "connected": True,
            "message": "PitchAPI connection successful.",
            "records_found": len(data.get("data", []))
        }

    except Exception as error:
        return {
            "connected": False,
            "message": str(error)
        }
