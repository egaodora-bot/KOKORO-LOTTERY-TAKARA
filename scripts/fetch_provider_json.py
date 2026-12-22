"""KOKORO LOTTERY public JSON feed checker.

Fetches community-maintained public JSON snapshots.
These are not official lottery-operator data and are not automatically
merged into the application's verified draw history.
"""
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "data" / "provider_raw"
STATUS_FILE = ROOT / "data" / "provider_sync_status.json"

BASE_URL = "https://tk030-lotto.github.io/lotto-data-hub/data/"
FEEDS = {
    "loto6": BASE_URL + "loto6.json",
    "loto7": BASE_URL + "loto7.json",
    "miniloto": BASE_URL + "miniloto.json",
    "numbers3": BASE_URL + "numbers3.json",
    "numbers4": BASE_URL + "numbers4.json",
    "bingo5": BASE_URL + "bingo5.json",
}


def count_records(data):
    """Return a record count when the JSON has a recognizable structure."""
    if isinstance(data, list):
        return len(data)
    if isinstance(data, dict):
        for key in ("draws", "data", "results", "items"):
            value = data.get(key)
            if isinstance(value, list):
                return len(value)
    return None
