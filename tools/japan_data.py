#!/usr/bin/env python3
"""Japan market data helpers for EDINET API v2 and J-Quants API v2.

Official sources:
- EDINET API v2: https://api.edinet-fsa.go.jp/api/v2
- J-Quants official client: https://github.com/J-Quants/jquants-api-client-python

Credentials are read from EDINET_API_KEY and JQUANTS_API_KEY. A project-local
.env.local file is loaded automatically when present and is gitignored.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any


EDINET_BASE = "https://api.edinet-fsa.go.jp/api/v2"
EDINET_FORMATS = {"xbrl": 1, "pdf": 2, "csv": 5}
PROJECT_ENV_FILE = Path(__file__).resolve().parents[1] / ".env.local"


def load_project_env() -> None:
    """Load simple KEY=VALUE lines from the gitignored project-local env file."""
    if not PROJECT_ENV_FILE.exists():
        return

    for raw_line in PROJECT_ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise SystemExit(
            f"Missing {name}. Set it in .env.local or the environment; never commit API keys."
        )
    return value


def request_bytes(url: str, params: dict[str, Any]) -> bytes:
    query = urllib.parse.urlencode(params)
    request = urllib.request.Request(
        f"{url}?{query}",
        headers={"User-Agent": "ai-berkshire-japan-data/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise SystemExit(f"Network error: {exc.reason}") from exc


def edinet_list(args: argparse.Namespace) -> None:
    datetime.strptime(args.date, "%Y-%m-%d")
    payload = request_bytes(
        f"{EDINET_BASE}/documents.json",
        {"date": args.date, "type": 2, "Subscription-Key": require_env("EDINET_API_KEY")},
    )
    data = json.loads(payload)
    results = data.get("results", [])
    if args.sec_code:
        code = args.sec_code.rstrip("0") if len(args.sec_code) == 5 else args.sec_code
        results = [row for row in results if str(row.get("secCode") or "").startswith(code)]
    if args.doc_type:
        results = [row for row in results if str(row.get("docTypeCode")) == args.doc_type]
    json.dump(results, sys.stdout, ensure_ascii=False, indent=2)
    print()


def edinet_download(args: argparse.Namespace) -> None:
    payload = request_bytes(
        f"{EDINET_BASE}/documents/{args.doc_id}",
        {"type": EDINET_FORMATS[args.format], "Subscription-Key": require_env("EDINET_API_KEY")},
    )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(payload)
    print(f"Saved {len(payload)} bytes to {output}")


def jquants_client():
    require_env("JQUANTS_API_KEY")
    try:
        import jquantsapi  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "Install the official client first: pip install jquants-api-client"
        ) from exc
    return jquantsapi.ClientV2()


def dataframe_to_json(frame: Any) -> None:
    print(frame.to_json(orient="records", force_ascii=False, date_format="iso", indent=2))


def jquants_master(args: argparse.Namespace) -> None:
    frame = jquants_client().get_eq_master(code=args.code)
    dataframe_to_json(frame)


def jquants_prices(args: argparse.Namespace) -> None:
    frame = jquants_client().get_eq_bars_daily(
        code=args.code,
        from_yyyymmdd=args.from_date.replace("-", ""),
        to_yyyymmdd=args.to_date.replace("-", ""),
    )
    dataframe_to_json(frame)


def jquants_financials(args: argparse.Namespace) -> None:
    frame = jquants_client().get_fin_summary(code=args.code)
    dataframe_to_json(frame)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Official Japan market data helpers")
    sub = parser.add_subparsers(dest="command", required=True)

    listing = sub.add_parser("edinet-list", help="List EDINET filings for a submission date")
    listing.add_argument("--date", required=True, help="Submission date in YYYY-MM-DD")
    listing.add_argument("--sec-code", help="Four- or five-character security code")
    listing.add_argument("--doc-type", help="EDINET docTypeCode, for example 120")
    listing.set_defaults(func=edinet_list)

    download = sub.add_parser("edinet-download", help="Download an EDINET filing")
    download.add_argument("--doc-id", required=True)
    download.add_argument("--format", choices=sorted(EDINET_FORMATS), required=True)
    download.add_argument("--output", required=True)
    download.set_defaults(func=edinet_download)

    master = sub.add_parser("jquants-master", help="Get the J-Quants listed issue master")
    master.add_argument("--code", help="J-Quants five-character code, e.g. 72030")
    master.set_defaults(func=jquants_master)

    prices = sub.add_parser("jquants-prices", help="Get adjusted daily prices from J-Quants")
    prices.add_argument("--code", required=True)
    prices.add_argument("--from-date", required=True, help="YYYY-MM-DD")
    prices.add_argument("--to-date", required=True, help="YYYY-MM-DD")
    prices.set_defaults(func=jquants_prices)

    financials = sub.add_parser("jquants-financials", help="Get J-Quants financial summaries")
    financials.add_argument("--code", required=True)
    financials.set_defaults(func=jquants_financials)

    return parser


def main() -> None:
    load_project_env()
    args = build_parser().parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
