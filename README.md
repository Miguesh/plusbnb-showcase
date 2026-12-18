# PLUSBNB · Rental pricing and revenue analytics

**Miguel Angel Sierra Hayer**

What evidence should a short-term rental analyst have before recommending a nightly price? PLUSBNB turns comparable quotes into a reviewable price band and abstains when too few quotes qualify. This case study uses a fictional two-bedroom apartment in Medellín and an offline run of the PLUSBNB Analyst Workbench.

## Walk through the demo

Open [index.html](index.html) in a browser. To serve the folder locally, run `python -m http.server 8040 --bind 127.0.0.1` from this directory, then open `http://127.0.0.1:8040`.

1. **Full evidence.** Three quotes qualify and one outlier remains visible in the audit trail. The nightly range is **COP 315,000 to 345,000**, with **COP 330,000** as the median. The simulated analyst accepts the baseline.
2. **Sparse evidence.** Two quotes qualify. The baseline abstains under its minimum-three rule and the simulated analyst requests more evidence.
3. **Revenue sensitivity.** At COP 330,000 per night, compare 45%, 60% and 75% assumed occupancy over 30 available nights. Estimated net revenue goes from **COP 2,586,750** to **COP 5,111,250** after a 15% platform commission and COP 1,200,000 in operating costs.

## Data and BI

| Artifact | Grain | What to inspect |
| --- | --- | --- |
| [Quote evidence CSV](data/quote-evidence.csv) | One quote per run | Compare base price, fees, taxes, total nightly cost, inclusion, similarity and outlier status. |
| [Revenue scenarios CSV](data/revenue-scenarios.csv) | One occupancy assumption per scenario | Compare gross revenue, estimated net revenue and revenue per available night at a fixed rate. |
| [Results JSON](data/results.json) | One demonstration with two pricing runs | Inspect the recommendation status, evidence score, analyst decision and baseline version. |

In Power BI, import the two CSVs as separate tables. Use `run` and `quote` together to identify evidence rows. Calculate quote coverage as included rows divided by submitted rows within a run. Use a separate visual for estimated net revenue by assumed occupancy.

## Modeling and engineering

Each quote keeps the base amount, mandatory fees and taxes and normalizes their sum to a nightly total. The baseline takes the 25th, 50th and 75th percentiles of compatible non-outlier quotes and requires both at least three comparables and a minimum evidence score of 55. The score represents rule-based evidence quality. The price band summarizes the comparable sample.

The walkthrough uses real local FastAPI endpoints for normalization, pricing, review and scenario calculations. The runtime was exercised twice with an in-memory store and no network access. Both runs produced identical exported values. The demo package contains a static walkthrough and synthetic result files. Occupancy is an input and the examples provide no commercial pricing validation.
