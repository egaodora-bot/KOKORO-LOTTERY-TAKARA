"""
Fetch public JSON feeds from a community-maintained Japan lottery data hub.
This stores raw snapshots only; it does not call them official or merge them
into the verified draw database. Source schema and licensing of the data itself
must be checked before normalized analysis/import.
"""
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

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
HEADERS = {"User-Agent": "KOKORO-LOTTERY-personal-research/1.0", "Accept": "application/json"}

def fetch(name, url):
    result = {"name": name, "url": url, "ok": False, "http_status": None,
              "bytes": 0, "top_level_type": None, "record_count": None, "error": None}
    try:
        req = Request(url, headers=HEADERS)
        with urlopen(req, timeout=30) as response:
            raw = response.read()
            result["http_status"] = response.status
        obj = json.loads(raw.decode("utf-8-sig"))
        result["bytes"] = len(raw)
        result["top_level_type"] = type(obj).__name__
        if isinstance(obj, dict):
            for key in ("data", "draws", "results", "items"):
                if isinstance(obj.get(key), list):
                    result["record_count"] = len(obj[key])
                    break
        elif isinstance(obj, list):
            result["record_count"] = len(obj)
        # Reject empty/non-JSON payloads; preserve valid JSON unchanged.
        if not raw.strip():
            raise ValueError("empty response")
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"{name}.json").write_text(
            json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        result["ok"] = True
    except HTTPError as e:
        result["http_status"] = e.code
        result["error"] = f"HTTP {e.code}: {e.reason}"
    except (URLError, TimeoutError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as e:
        result["error"] = f"{type(e).__name__}: {e}"
    except Exception as e:
        result["error"] = f"{type(e).__name__}: {e}"
    return result

def main():
    reports = []
    for name, url in FEEDS.items():
        reports.append(fetch(name, url))
        time.sleep(1)
    status = {
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": "tk030-lotto/lotto-data-hub (community-maintained; not an official lottery operator)",
        "status": "fetch_complete" if all(x["ok"] for x in reports) else "partial_or_failed",
        "successful_feeds": sum(x["ok"] for x in reports),
        "total_feeds": len(reports),
        "feeds": reports,
        "important": "Raw snapshots only. Not yet normalized, officially verified, or merged into analysis data."
    }
    STATUS.write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(status, ensure_ascii=False, indent=2))
    # Keep workflow green if one provider endpoint is temporarily unavailable;
    # the per-feed status makes failures visible and preserves previous snapshots.

if __name__ == "__main__":
    main()
