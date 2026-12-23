#!/usr/bin/env python3
"""Crypto Fear & Greed Index monitor (read-only, no API key).

Fetches the public Alternative.me Fear & Greed index, prints the latest
value, a short history, simple averages, and flags extreme readings.
It never places orders and needs no account, API key, or wallet.

Usage:
    python3 fear_greed_monitor.py            # latest + 30-day summary
    python3 fear_greed_monitor.py --days 7   # last 7 days
    python3 fear_greed_monitor.py --sample   # offline demo data
    python3 fear_greed_monitor.py --json     # machine-readable output
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from dataclasses import dataclass

API_URL = "https://api.alternative.me/fng/?limit={days}&format=json"

SAMPLE = {
    "data": [
        {"value": "18", "value_classification": "Extreme Fear", "timestamp": "1735689600"},
        {"value": "24", "value_classification": "Extreme Fear", "timestamp": "1735603200"},
        {"value": "41", "value_classification": "Fear", "timestamp": "1735516800"},
        {"value": "55", "value_classification": "Greed", "timestamp": "1735430400"},
        {"value": "72", "value_classification": "Greed", "timestamp": "1735344000"},
    ]
}


@dataclass
class Reading:
    value: int
    classification: str
    timestamp: int


def parse(payload: dict) -> list[Reading]:
    """Parse an Alternative.me payload into readings, newest first."""
    readings = []
    for row in payload.get("data", []):
        try:
            value = int(row["value"])
        except (KeyError, TypeError, ValueError):
            continue
        if not 0 <= value <= 100:
            continue
        readings.append(
            Reading(
                value=value,
                classification=str(row.get("value_classification", classify(value))),
                timestamp=int(row.get("timestamp", 0) or 0),
            )
        )
    return readings


def classify(value: int) -> str:
    if value <= 24:
        return "Extreme Fear"
    if value <= 44:
        return "Fear"
    if value <= 55:
        return "Neutral"
    if value <= 74:
        return "Greed"
    return "Extreme Greed"


def fetch(days: int, timeout: float = 15.0) -> list[Reading]:
    request = urllib.request.Request(
        API_URL.format(days=days),
        headers={"User-Agent": "fear-greed-monitor/1.0 (read-only)"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return parse(payload)


def summarize(readings: list[Reading]) -> dict:
    if not readings:
        return {"count": 0}
    values = [r.value for r in readings]
    latest = readings[0]
    return {
        "count": len(values),
        "latest": latest.value,
        "classification": latest.classification or classify(latest.value),
        "average": round(sum(values) / len(values), 1),
        "min": min(values),
        "max": max(values),
        "change_vs_oldest": latest.value - readings[-1].value,
        "extreme": latest.value <= 24 or latest.value >= 75,
        "alert": (
            "Extreme Fear zone" if latest.value <= 24
            else "Extreme Greed zone" if latest.value >= 75
            else None
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--days", type=int, default=30, help="days of history (1-365)")
    parser.add_argument("--sample", action="store_true", help="use offline sample data")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = parser.parse_args(argv)
    days = max(1, min(args.days, 365))

    try:
        readings = parse(SAMPLE)[:days] if args.sample else fetch(days)
    except Exception as exc:  # network / API errors: report, don't crash with a trace
        print(f"error: could not fetch index ({exc})", file=sys.stderr)
        print("tip: try --sample to see the output format offline", file=sys.stderr)
        return 1

    if not readings:
        print("error: no readings returned", file=sys.stderr)
        return 1

    summary = summarize(readings)
    if args.json:
        print(json.dumps({"summary": summary,
                          "readings": [vars(r) for r in readings]},
                         ensure_ascii=False, indent=2))
        return 0

    print(f"Fear & Greed Index: {summary['latest']} ({summary['classification']})")
    print(f"  period : last {summary['count']} reading(s)")
    print(f"  average: {summary['average']}   min: {summary['min']}   max: {summary['max']}")
    print(f"  change vs oldest in period: {summary['change_vs_oldest']:+d}")
    if summary["alert"]:
        print(f"  ALERT  : {summary['alert']} (informational only, not advice)")
    print("  recent : " + ", ".join(str(r.value) for r in readings[:10]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
