#!/usr/bin/env python3
"""
Task 1 — ASE assessment

APIs (both required):
  1) REST Countries — https://restcountries.com/v3.1/region/asia
     → Asian countries; filter population > 50M; name, capital, population, currency.
  2) Open Exchange Rates — https://openexchangerates.org/api/latest.json?app_id=...
     → USD-based rates; map each currency code; missing → "Unavailable".

Output: table to terminal + output.csv

Open Exchange Rates App ID (pick one):
  • Environment: set OPENEXCHANGE_APP_ID (or OER_APP_ID) before running, or
  • File: set API_KEY below to your app_id (keep YOUR_API_KEY_HERE for submission).
"""

from __future__ import annotations

import csv
import os
import sys
from typing import Any, Dict, List, Optional

import requests

# --- API endpoints (assignment) ---
REST_COUNTRIES_ASIA_URL = "https://restcountries.com/v3.1/region/asia"
OPEN_EXCHANGE_RATES_URL = "https://openexchangerates.org/api/latest.json"

# Fallback if no env var (use YOUR_API_KEY_HERE when submitting without secrets)
API_KEY = "YOUR_API_KEY_HERE"


def open_exchange_app_id() -> str:
    """App ID from env (preferred) or API_KEY in this file."""
    key = (os.environ.get("OPENEXCHANGE_APP_ID") or os.environ.get("OER_APP_ID") or "").strip()
    if key:
        return key
    if API_KEY and API_KEY != "YOUR_API_KEY_HERE":
        return API_KEY.strip()
    raise ValueError(
        "Open Exchange Rates app_id missing. Set environment variable OPENEXCHANGE_APP_ID "
        "(or OER_APP_ID), or set API_KEY in task1.py to your app_id from openexchangerates.org."
    )

POPULATION_THRESHOLD = 50_000_000
REQUEST_TIMEOUT = 30


# ----- FETCH: REST Countries -----


def fetch_json(url: str, params: Optional[Dict[str, str]] = None) -> Any:
    resp = requests.get(url, params=params or {}, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    try:
        return resp.json()
    except ValueError as e:
        raise ValueError(f"Response was not valid JSON: {e}") from e


def fetch_asian_countries_rest_countries() -> List[Dict[str, Any]]:
    """
    Call REST Countries for all countries in Asia (region/asia).
    Returns the raw list of country objects.
    """
    data = fetch_json(REST_COUNTRIES_ASIA_URL)
    if not isinstance(data, list):
        raise ValueError("REST Countries: expected a JSON array of countries")
    return data


# ----- FETCH: Open Exchange Rates -----


def fetch_usd_exchange_rates_open_exchange() -> Dict[str, float]:
    """
    Call Open Exchange Rates latest.json with app_id.
    Returns currency code (uppercase) -> rate (foreign units per 1 USD).
    """
    app_id = open_exchange_app_id()
    payload = fetch_json(OPEN_EXCHANGE_RATES_URL, params={"app_id": app_id})
    rates = payload.get("rates")
    if not isinstance(rates, dict):
        raise ValueError("Open Exchange Rates: missing or invalid 'rates' object")
    out: Dict[str, float] = {}
    for code, val in rates.items():
        if isinstance(code, str) and isinstance(val, (int, float)):
            out[code.upper()] = float(val)
    return out


# ----- PROCESS: parse + filter + enrich -----


def country_name(country: Dict[str, Any]) -> str:
    name = country.get("name")
    if isinstance(name, dict):
        common = name.get("common")
        if isinstance(common, str) and common.strip():
            return common
    return "—"


def capital_name(country: Dict[str, Any]) -> str:
    cap = country.get("capital")
    if isinstance(cap, list) and cap:
        first = cap[0]
        return str(first) if first is not None else "—"
    return "—"


def population_int(country: Dict[str, Any]) -> Optional[int]:
    pop = country.get("population")
    if pop is None or isinstance(pop, bool):
        return None
    try:
        return int(pop)
    except (TypeError, ValueError):
        return None


def primary_currency_code(country: Dict[str, Any]) -> Optional[str]:
    cur = country.get("currencies")
    if not isinstance(cur, dict) or not cur:
        return None
    for code in cur.keys():
        if isinstance(code, str) and code.strip():
            return code.upper()
    return None


def filter_population_over_50m(
    countries: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for c in countries:
        p = population_int(c)
        if p is not None and p > POPULATION_THRESHOLD:
            out.append(c)
    out.sort(key=lambda x: country_name(x).lower())
    return out


def usd_rate_for_currency(rates: Dict[str, float], code: Optional[str]) -> str:
    if not code:
        return "Unavailable"
    c = code.upper()
    if c == "USD":
        return "1.0"
    if c not in rates:
        return "Unavailable"
    return f"{rates[c]:.6g}"


def build_rows_from_apis(
    rest_countries: List[Dict[str, Any]], exchange_rates: Dict[str, float]
) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    for c in rest_countries:
        pop = population_int(c)
        pop_str = f"{pop:,}" if pop is not None else "—"
        cc = primary_currency_code(c)
        rows.append(
            {
                "country_name": country_name(c),
                "capital": capital_name(c),
                "population": pop_str,
                "currency_code": cc if cc else "—",
                "usd_exchange_rate": usd_rate_for_currency(exchange_rates, cc),
            }
        )
    return rows


# ----- OUTPUT: terminal table + CSV -----


def print_results_table(rows: List[Dict[str, str]]) -> None:
    headers = [
        "Country",
        "Capital",
        "Population",
        "Currency Code",
        "USD Exchange Rate",
    ]
    keys = [
        "country_name",
        "capital",
        "population",
        "currency_code",
        "usd_exchange_rate",
    ]
    widths = [len(h) for h in headers]
    for row in rows:
        for i, k in enumerate(keys):
            widths[i] = max(widths[i], len(row.get(k, "")))
    sep = " | "

    def fmt(cells: List[str]) -> str:
        return sep.join(c.ljust(widths[i]) for i, c in enumerate(cells))

    print(fmt(headers))
    print("-+-".join("-" * w for w in widths))
    for row in rows:
        print(fmt([row[k] for k in keys]))


def save_output_csv(path: str, rows: List[Dict[str, str]]) -> None:
    fieldnames = [
        "country_name",
        "capital",
        "population",
        "currency_code",
        "usd_exchange_rate",
    ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    # 1) REST Countries — Asian countries (raw)
    try:
        asia_raw = fetch_asian_countries_rest_countries()
    except requests.RequestException as e:
        print("REST Countries API request failed.", file=sys.stderr)
        print(f"Reason: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print("REST Countries API response could not be used.", file=sys.stderr)
        print(f"Reason: {e}", file=sys.stderr)
        sys.exit(1)

    # 2) Open Exchange Rates — USD-based rates
    try:
        rates = fetch_usd_exchange_rates_open_exchange()
    except requests.RequestException as e:
        print("Open Exchange Rates API request failed.", file=sys.stderr)
        print(f"Reason: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print("Open Exchange Rates request or response error.", file=sys.stderr)
        print(f"Reason: {e}", file=sys.stderr)
        sys.exit(1)

    # 3) Process: filter population > 50M, merge with rates
    filtered = filter_population_over_50m(asia_raw)
    rows = build_rows_from_apis(filtered, rates)

    # 4) Output
    print_results_table(rows)
    save_output_csv("output.csv", rows)
    print(f"\nSaved {len(rows)} row(s) to output.csv")


if __name__ == "__main__":
    main()
