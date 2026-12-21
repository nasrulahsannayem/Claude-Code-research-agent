import json
from typing import Dict, List
from ..config import Config


def read_interest(config: Config) -> Dict:
    """Read user interest profile from JSON file.

    Returns a dict with keywords and weights. Returns default empty profile
    if file doesn't exist or is malformed.
    """
    try:
        with open(config.interest_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Validate schema
        if not isinstance(data, dict):
            return _default_profile()

        keywords = data.get("keywords", [])
        weights = data.get("weights", {})

        if not isinstance(keywords, list):
            keywords = []

        if not isinstance(weights, dict):
            weights = {}

        return {
            "keywords": keywords,
            "weights": weights
        }

    except (FileNotFoundError, json.JSONDecodeError, PermissionError):
        # Return default profile on any error
        return _default_profile()


def _default_profile() -> Dict:
    """Return default empty interest profile."""
    return {
        "keywords": [],
        "weights": {}
    }