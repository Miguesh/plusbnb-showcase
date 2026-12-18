"""Recompute the published case results without the private application."""

import csv
import json
import re
from decimal import Decimal
from pathlib import Path
from statistics import quantiles


ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_csv(filename, expected):
    with (ROOT / "data" / filename).open(encoding="utf-8", newline="") as file:
        actual = list(csv.DictReader(file))
    require(actual == [{key: str(value) for key, value in row.items()} for row in expected],
            f"{filename} differs from the exported results")


def main():
    data = json.loads((ROOT / "data/results.json").read_text(encoding="utf-8"))
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    embedded = re.search(r'<script type="application/json" id="results">(.*?)</script>', html, re.S)
    require(embedded is not None and json.loads(embedded[1]) == data,
            "Browser data differs from the exported JSON")

    full, sparse = data["runs"]
    require([full["key"], sparse["key"]] == ["full", "sparse"], "Unexpected pricing cases")
    quotes = full["quotes"] + sparse["quotes"]
    check_csv("quote-evidence.csv", quotes)
    check_csv("revenue-scenarios.csv", data["revenue_scenarios"])

    for quote in quotes:
        total = sum(Decimal(quote[field]) for field in ("base_price", "mandatory_fees", "taxes"))
        require(total == Decimal(quote["total_stay_price"]), f"Incorrect stay total for {quote}")
        require(total / data["stay_nights"] == Decimal(quote["effective_total_nightly_rate"]),
                f"Incorrect nightly amount for {quote}")
        require(not (quote["included"] and quote["outlier"]), f"Outlier was included for {quote}")

    for run in (full, sparse):
        rates = [Decimal(row["effective_total_nightly_rate"])
                 for row in run["quotes"] if row["included"]]
        require(len(rates) == run["compatible_count"], f"Incorrect count for {run['key']}")
        passes_gate = len(rates) >= 3 and Decimal(run["evidence_score"]) >= 55
        if passes_gate:
            require(run["status"] == "completed" and run["review"] == "accept_baseline",
                    "Expected an accepted price band")
            band = [Decimal(run["band"][field]) for field in ("low", "balanced", "premium")]
            require(band == quantiles(rates, n=4, method="inclusive"), "Wrong price band")
        else:
            require(run["status"] == "abstained" and run["band"] is None
                    and run["review"] == "request_more_evidence",
                    "Expected an abstention and a request for more evidence")

    for scenario in data["revenue_scenarios"]:
        available = scenario["available_nights"]
        occupied = available * Decimal(scenario["assumed_occupancy"])
        rate = Decimal(full["band"]["balanced"])
        gross = occupied * rate
        commission = gross * Decimal(scenario["platform_commission_rate"])
        net = gross - commission - Decimal(scenario["operating_costs"])
        require(rate == Decimal(scenario["nightly_rate"]), "Scenario changed the nightly rate")
        require(occupied == Decimal(scenario["assumed_occupied_nights"]), "Wrong occupied nights")
        require(gross == Decimal(scenario["gross_revenue"]), "Wrong gross revenue")
        require(net == Decimal(scenario["estimated_net_revenue"]), "Wrong net revenue")
        require(gross / available == Decimal(scenario["scenario_revpar"]), "Wrong RevPAR")

    print("Verified 2 pricing runs, 6 quote rows and 3 revenue scenarios.")


if __name__ == "__main__":
    main()
