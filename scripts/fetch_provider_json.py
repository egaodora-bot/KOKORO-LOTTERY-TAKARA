"""KOKORO LOTTERY public JSON feed checker.
Stores third-party raw snapshots only; never labels them official.
"""
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "provider_raw"
STATUS = ROOT / "data" / "provider_sync_status.json"
BASE = "https://tk030-lotto.github.io/lotto-data-hub/data/"
FEEDS = {
    "loto6": BASE + "loto6.json",
    "loto7": BASE + "loto7.json",
    "miniloto": BASE + "miniloto.json",
    "numbers3": BASE + "numbers3.json",
    "numbers4": BASE + "numbers4.json",
    "bingo5": BASE + "bingo5.json",
}

def fetch_one(name, url):
    result = {"name": name, "url": url, "ok": False, "http_status": None,
              "bytes": 0, "record_count": None, "error": None}
    req = Request(url, headers={"User-Agent": "KOKORO-LOTTERY-data-check/1.0",
                                "Accept": "application/json"})
    try:
        with urlopen(req, timeout=25) as response:
            raw = response.read()
            result["http_status"] = response.status
        if not raw.strip():
            raise ValueError("empty response")
        data = json.loads(raw.decode("utf-8-sig"))
        result["bytes"] = len(raw)
        if isinstance(data, list):
            result["record_count"] = len(data)
        elif isinstance(data, dict):
