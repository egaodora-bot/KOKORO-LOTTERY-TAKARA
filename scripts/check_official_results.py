"""
Conservative official-source checker for KOKORO LOTTERY.

Important:
- This first-stage job records whether official pages are reachable and saves
  a status report. It deliberately does NOT invent or guess draw results.
- Parsing/import is enabled only after the source HTML structure has been
  checked and a parser can validate draw number, date and number count.
- Please review the official site's terms and robots/access rules before
  increasing request frequency or republishing source data.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DRAWS_FILE = DATA / "official_draws.json"
STATUS_FILE = DATA / "official_sync_status.json"

# Official Mizuho Bank result pages. The links are listed from the official
# results navigation. Some page content may be rendered dynamically.
SOURCES = [
    {"kind": "ロト7", "url": "https://www.mizuhobank.co.jp/takarakuji/check/loto/loto7/index.html"},
    {"kind": "ロト6", "url": "https://www.mizuhobank.co.jp/takarakuji/check/loto/loto6/index.html"},
    {"kind": "ミニロト", "url": "https://www.mizuhobank.co.jp/takarakuji/check/loto/miniloto/index.html"},
    {"kind": "ナンバーズ4", "url": "https://www.mizuhobank.co.jp/takarakuji/check/number/number4/index.html"},
    {"kind": "ナンバーズ3", "url": "https://www.mizuhobank.co.jp/takarakuji/check/number/number3/index.html"},
    {"kind": "ビンゴ5", "url": "https://www.mizuhobank.co.jp/takarakuji/check/bingo/bingo5/index.html"},
]

HEADERS = {
    "User-Agent": "KOKORO-LOTTERY-data-check/1.0 (personal research; contact: repository owner)"
}
TIMEOUT = 25


def read_json(path: Path, default: dict) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def inspect_page(source: dict) -> dict:
    result = {
        "kind": source["kind"],
        "url": source["url"],
        "reachable": False,
        "http_status": None,
        "title": None,
        "contains_result_terms": False,
        "parser_state": "not_implemented_pending_structure_validation",
        "records_imported": 0,
        "message": "",
    }
    try:
        response = requests.get(source["url"], headers=HEADERS, timeout=TIMEOUT)
        result["http_status"] = response.status_code
        response.raise_for_status()
        result["reachable"] = True
        soup = BeautifulSoup(response.text, "html.parser")
        result["title"] = soup.title.get_text(" ", strip=True) if soup.title else None
        text = soup.get_text(" ", strip=True)
        result["contains_result_terms"] = bool(
            re.search(r"本数字|当せん番号|抽せん数字一覧表", text)
        )
        if result["contains_result_terms"]:
            result["message"] = (
                "Official page is reachable and result labels were found. "
                "No draw record was imported because the HTML table structure "
                "still requires a verified parser."
            )
        else:
            result["message"] = (
                "Page loaded, but expected result labels were not found in "
                "the returned HTML. It may require browser rendering or the "
                "official page structure may have changed."
            )
    except Exception as exc:  # status report should retain individual failures
        result["message"] = f"Fetch failed: {type(exc).__name__}: {exc}"
    return result


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    old_data = read_json(DRAWS_FILE, {
        "source": "Mizuho Bank official lottery results",
        "updated_at": None,
        "draws": [],
        "note": "Only validated records will be added."
    })

    reports = [inspect_page(source) for source in SOURCES]
    reachable = sum(1 for item in reports if item["reachable"])
    labels_found = sum(1 for item in reports if item["contains_result_terms"])

    status = {
        "checked_at": now,
        "status": "source_check_complete_parser_pending",
        "message": (
            f"Checked {len(reports)} official pages: {reachable} reachable; "
            f"{labels_found} contained result labels. No draw results were "
            "imported in this validation-only stage."
        ),
        "sources": reports,
    }

    STATUS_FILE.write_text(
        json.dumps(status, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )
    # Preserve the existing verified draw dataset; never overwrite it with
    # unvalidated or empty data.
    DRAWS_FILE.write_text(
        json.dumps(old_data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )
    print(status["message"])


if __name__ == "__main__":
    main()
