
"""
MOPF 4.0
The PROfitable Edge
Football data connection layer

Supports:
- Streamlit Secrets
- Local .env configuration
- Competition discovery
- Upcoming fixture discovery
- Historical match retrieval
- Match detail retrieval
- Structured API error handling
- Data source and retrieval metadata
"""

import os
import re
from datetime import date, datetime, timezone
from urllib.parse import quote

import requests
import streamlit as st
from dotenv import load_dotenv


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()

API_BASE_URL = "https://api.pitchapi.dev/v1"
REQUEST_TIMEOUT = 20
API_SOURCE = "PitchAPI"


# --------------------------------------------------
# CUSTOM API ERROR
# --------------------------------------------------

class PitchAPIError(Exception):
    def __init__(
        self,
        message,
        status_code=None,
        error_code=None,
        request_id=None
    ):
        super().__init__(message)
        self.status_code = status_code
        self.error_code = error_code
        self.request_id = request_id


# --------------------------------------------------
# SECURE API KEY MANAGEMENT
# --------------------------------------------------

def get_api_key():

    key = None

    # Streamlit Cloud Secrets
    try:
        key = st.secrets.get("PITCHAPI_API_KEY")
    except Exception:
        key = None

    # Local environment fallback
    if not key:
        key = os.getenv("PITCHAPI_API_KEY")

    if not key:
        raise PitchAPIError(
            "PitchAPI key is not configured. "
            "Check Streamlit Secrets or local .env."
        )

    return str(key).strip()


# --------------------------------------------------
# API REQUEST FUNCTION
# --------------------------------------------------

def fetch_data(endpoint, params=None):

    if not isinstance(endpoint, str) or not endpoint.strip():
        raise ValueError("A valid API endpoint is required.")

    endpoint = endpoint.strip().lstrip("/")

    if endpoint.startswith("http") or ".." in endpoint:
        raise ValueError("Invalid API endpoint.")

    api_key = get_api_key()

    url = f"{API_BASE_URL}/{endpoint}"

    headers = {
        "X-API-KEY": api_key,
        "Accept": "application/json"
    }

    try:
        response = requests.get(
            url,
            params=params,
            headers=headers,
            timeout=REQUEST_TIMEOUT
        )

    except requests.exceptions.Timeout:
        raise PitchAPIError(
            "PitchAPI request timed out."
        )

    except requests.exceptions.ConnectionError:
        raise PitchAPIError(
            "Could not connect to PitchAPI. "
            "Check the internet connection."
        )

    except requests.exceptions.RequestException:
        raise PitchAPIError(
            "An unexpected network error occurred."
        )

    try:
        payload = response.json()
    except ValueError:
        raise PitchAPIError(
            "PitchAPI returned an invalid JSON response.",
            status_code=response.status_code
        )

    if not response.ok or "error" in payload:

        error = payload.get("error", {})

        if not isinstance(error, dict):
            error = {}

        raise PitchAPIError(
            error.get(
                "message",
                f"PitchAPI request failed ({response.status_code})."
            ),
            status_code=response.status_code,
            error_code=error.get("code"),
            request_id=error.get("request_id")
        )

    if "data" not in payload:
        raise PitchAPIError(
            "PitchAPI response did not contain a data field.",
            status_code=response.status_code
        )

    return {
        "data": payload["data"],
        "source": API_SOURCE,
        "retrieved_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "status_code": response.status_code,
        "quota_remaining": response.headers.get(
            "X-Quota-Remaining"
        )
    }


# --------------------------------------------------
# COMPETITION DISCOVERY
# --------------------------------------------------

def get_leagues():

    return fetch_data("leagues")


def get_league(league_id):

    if not re.fullmatch(r"l_[A-Za-z0-9]{6}", str(league_id)):
        raise ValueError("Invalid PitchAPI league ID.")

    return fetch_data(
        f"leagues/{quote(league_id, safe='_')}"
    )


# --------------------------------------------------
# UPCOMING FIXTURE DISCOVERY
# --------------------------------------------------

def get_league_fixtures(
    league_id,
    season=None,
    status="upcoming"
):

    if not re.fullmatch(r"l_[A-Za-z0-9]{6}", str(league_id)):
        raise ValueError("Invalid PitchAPI league ID.")

    if status not in ("played", "upcoming", "all"):
        raise ValueError("Invalid fixture status.")

    params = {"status": status}

    if season:
        params["season"] = str(season)

    return fetch_data(
        f"leagues/{quote(league_id, safe='_')}/matches",
        params=params
    )


def get_fixtures_by_date(
    match_date,
    status="upcoming"
):

    if isinstance(match_date, date):
        match_date = match_date.isoformat()

    try:
        date.fromisoformat(str(match_date))
    except ValueError:
        raise ValueError(
            "Date must use YYYY-MM-DD format."
        )

    if status not in ("played", "upcoming", "all"):
        raise ValueError("Invalid fixture status.")

    return fetch_data(
        f"date/{match_date}",
        params={"status": status}
    )


# --------------------------------------------------
# MATCH INFORMATION
# --------------------------------------------------

def get_match(match_id):

    if not re.fullmatch(r"m_[A-Za-z0-9]{6}", str(match_id)):
        raise ValueError("Invalid PitchAPI match ID.")

    return fetch_data(
        f"matches/{quote(match_id, safe='_')}"
    )


def get_match_data(match_id, resource):

    allowed_resources = {
        "shots",
        "events",
        "lineups",
        "momentum",
        "stats",
        "players",
        "h2h",
        "advanced",
        "advanced_network",
        "advanced_players",
        "heatmaps"
    }

    if not re.fullmatch(r"m_[A-Za-z0-9]{6}", str(match_id)):
        raise ValueError("Invalid PitchAPI match ID.")

    if resource not in allowed_resources:
        raise ValueError("Unsupported match data resource.")

    return fetch_data(
        f"matches/{quote(match_id, safe='_')}/{resource}"
    )


# --------------------------------------------------
# CONNECTION TEST
# --------------------------------------------------

def test_api_connection():

    try:
        result = get_leagues()
        data = result["data"]

        if isinstance(data, list):
            records = len(data)

        elif isinstance(data, dict):
            records = len(
                data.get("leagues", [])
            ) if isinstance(data.get("leagues"), list) else 0

        else:
            records = 0

        return {
            "connected": True,
            "message": "PitchAPI connection successful.",
            "records_found": records,
            "source": result["source"],
            "retrieved_at": result["retrieved_at"],
            "quota_remaining": result["quota_remaining"]
        }

    except PitchAPIError as error:

        return {
            "connected": False,
            "message": str(error),
            "status_code": error.status_code,
            "error_code": error.error_code,
            "request_id": error.request_id
        }

    except Exception:
        return {
            "connected": False,
            "message": "Unexpected connection test failure."
        }
