#!/usr/bin/env python3
"""KOKORO LOTTERY provider feed diagnostic and snapshot collector.

The configured feeds are community-maintained public JSON, not an official
lottery-operator API. This script stores raw snapshots and a status report.
It does NOT merge unverified data into official_draws.json.
"""
import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "provider_raw"
STATUS_FILE = DATA_DIR / "provider_sync_status.json"

BASE_URL = "https://tk030-lotto.github.io/lotto-data-hub/data/"
FEEDS = {
    "loto6": BASE_URL + "loto6.json",
    "loto7": BASE_URL + "loto7.json",
    "miniloto": BASE_URL + "miniloto.json",
    "numbers3": BASE_URL + "numbers3.json",
    "numbers4": BASE_URL + "numbers4.json",
    "bingo5": BASE_URL + "bingo5.json",
}

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger("kokoro-provider-sync")


def count_records(payload):
    if isinstance(payload, list):
        return len(payload)
    if isinstance(payload, dict):
        for key in ("draws", "data", "results", "items", "history"):
