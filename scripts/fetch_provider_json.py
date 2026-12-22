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
            value = payload.get(key)
            if isinstance(value, list):
                return len(value)
    return None


def fetch_one(kind, url):
    item = {
        "kind": kind,
        "url": url,
        "ok": False,
        "http_status": None,
        "bytes": 0,
        "record_count": None,
        "saved_file": None,
        "error": None,
    }
    request = Request(
        url,
        headers={
            "User-Agent": "KOKORO-LOTTERY/1.0 (public data diagnostics)",
            "Accept": "application/json",
        },
    )

    for attempt in range(1, 4):
        try:
            log.info("[%s] Fetch attempt %s/3: %s", kind, attempt, url)
            with urlopen(request, timeout=30) as response:
                raw = response.read()
                item["http_status"] = response.status

            if not raw.strip():
                raise ValueError("response body is empty")

            payload = json.loads(raw.decode("utf-8-sig"))
            item["bytes"] = len(raw)
            item["record_count"] = count_records(payload)

            RAW_DIR.mkdir(parents=True, exist_ok=True)
            target = RAW_DIR / f"{kind}.json"
            target.write_text(
                json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            item["saved_file"] = str(target.relative_to(ROOT)).replace("\\", "/")
            item["ok"] = True
            log.info(
                "[%s] SUCCESS http=%s bytes=%s records=%s saved=%s",
                kind, item["http_status"], item["bytes"],
                item["record_count"], item["saved_file"],
            )
            return item

        except HTTPError as exc:
            item["http_status"] = exc.code
            item["error"] = f"HTTP {exc.code}: {exc.reason}"
        except (URLError, TimeoutError) as exc:
            item["error"] = f"Network error: {exc}"
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
            item["error"] = f"Invalid response: {type(exc).__name__}: {exc}"
        except Exception as exc:
            item["error"] = f"Unexpected error: {type(exc).__name__}: {exc}"

        log.warning("[%s] FAILED: %s", kind, item["error"])
        if attempt < 3:
            time.sleep(attempt * 2)

    return item


def main():
    log.info("=== KOKORO LOTTERY provider sync: START ===")
    log.info("Feeds configured: %s", len(FEEDS))
    results = []

    for index, (kind, url) in enumerate(FEEDS.items()):
        results.append(fetch_one(kind, url))
        if index < len(FEEDS) - 1:
            time.sleep(1)

    successes = sum(1 for result in results if result["ok"])
    failures = len(results) - successes
    report = {
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "complete" if failures == 0 else ("partial" if successes else "failed"),
        "source_type": "community-maintained public JSON; not an official operator source",
        "successful_feeds": successes,
        "failed_feeds": failures,
        "total_feeds": len(results),
        "feeds": results,
        "note": (
            "Snapshots are unverified third-party source data. They are not "
            "officially certified and are not merged into official_draws.json."
        ),
    }

    # Always write a status file, including when every feed fails.
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    STATUS_FILE.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    log.info("=== PROVIDER SYNC SUMMARY ===")
    log.info("Successful feeds: %s/%s", successes, len(FEEDS))
    log.info("Failed feeds: %s/%s", failures, len(FEEDS))
    for result in results:
        log.info(
            "%s: %s | HTTP=%s | records=%s | error=%s",
            result["kind"],
            "OK" if result["ok"] else "FAILED",
            result["http_status"],
            result["record_count"],
            result["error"] or "-",
        )
    log.info("Status report saved: %s", STATUS_FILE.relative_to(ROOT))
    log.info("=== KOKORO LOTTERY provider sync: END ===")

    # A partial fetch is recorded as data, not treated as a workflow crash.
    # This lets GitHub Actions commit the diagnostic report for inspection.


if __name__ == "__main__":
    main()
