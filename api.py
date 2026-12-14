
import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = os.getenv("FOOTBALL_API_BASE_URL")
API_KEY = os.getenv("FOOTBALL_API_KEY")


def fetch_data(endpoint, params=None, headers=None):
    """
    Fetch football data from the configured API provider.
    """

    if not API_BASE_URL:
        raise ValueError("Football API base URL is not configured.")

    if not API_KEY:
        raise ValueError("Football API key is not configured.")

    url = f"{API_BASE_URL.rstrip('/')}/{endpoint.lstrip('/')}"

    request_headers = headers or {}

    response = requests.get(
        url,
        params=params,
        headers=request_headers,
        timeout=20
    )

    response.raise_for_status()

    return response.json()


def test_api_connection():
    """
    Check whether API configuration is available.
    """

    return bool(API_BASE_URL and API_KEY)
