# PLUSBNB · Rental pricing and revenue analytics

**Miguel Angel Sierra Hayer · Project author**

I built PLUSBNB to help a short-term rental analyst decide when there is enough evidence to recommend a nightly price. The workbench normalizes quotes, records which comparables were used and why, and stores the analyst’s review. This case study follows a fictional two-bedroom apartment in Medellín through two pricing runs and three revenue scenarios.

[Open the interactive case study](https://miguesh.github.io/plusbnb-showcase/)

## My role and approach

I designed the observation and review contracts, implemented the comparable screening and deterministic pricing baseline, and built the scenario calculator and BI exports. I kept the pricing recommendation and the reviewer’s decision as separate records so the decision can be explained from its original evidence.

| Area | Implementation |
| --- | --- |
| Collection and validation | Python and Pydantic validate quote structure. FastAPI exposes the local analyst workflow. |
| Pricing analysis | The baseline compares like-for-like nightly totals, retains outliers in the audit trail, and calculates an empirical percentile band when the evidence qualifies. |
| Workbench infrastructure | PostgreSQL/PostGIS, Alembic, and Next.js support the private application. The showcase replay used the backend’s in-memory store inside Docker. |
| BI and presentation | Separate quote and revenue scenario CSVs can be imported into Power BI. HTML and JavaScript render the published walkthrough from the exported results. |

## Walk through the demo

Open [index.html](index.html) in a browser. To serve the folder locally, run `python -m http.server 8040 --bind 127.0.0.1` from this directory, then open `http://127.0.0.1:8040`.

1. **Full evidence.** Three quotes qualify and one outlier remains visible in the audit trail. The nightly range is **COP 315,000 to 345,000**, with **COP 330,000** as the median. The simulated analyst accepts the baseline.
2. **Sparse evidence.** Two quotes qualify. The baseline abstains under its minimum-three rule and the simulated analyst requests more evidence.
3. **Revenue sensitivity.** At COP 330,000 per night, compare 45%, 60% and 75% assumed occupancy over 30 available nights. Estimated net revenue goes from **COP 2,586,750** to **COP 5,111,250** after a 15% platform commission and COP 1,200,000 in operating costs.

## From quote to decision

1. **Define the comparison.** Keep dates, guest count, currency and price definition consistent. Use the scenario cutoff to exclude observations that were unavailable at decision time.
2. **Normalize and screen.** Divide base price plus mandatory fees and taxes by the number of nights. For Q2, the COP 660,000 stay total gives COP 330,000 per night. Similarity considers property attributes such as distance, capacity and amenities. A high similarity score can still accompany a price outlier, as Q4 illustrates.
3. **Make a reviewable recommendation.** Calculate the 25th, 50th and 75th percentiles of the eligible sample. The baseline requires three eligible comparables and an evidence score of at least 55. With two quotes the sample count fails, even with a score of 82.04. The simulated analyst records a request for more evidence.
4. **Separate recommendation from revenue sensitivity.** Hold the nightly rate at the accepted baseline. Vary occupancy while keeping availability, commission and operating costs fixed. At 60% occupancy, the example assumes 18 occupied nights, COP 5,940,000 gross and COP 3,849,000 net.

## Data and BI

| Artifact | Grain | What to inspect |
| --- | --- | --- |
| [Quote evidence CSV](data/quote-evidence.csv) | One quote per run | Compare base price, fees, taxes, total nightly cost, inclusion, similarity and outlier status. |
| [Revenue scenarios CSV](data/revenue-scenarios.csv) | One occupancy assumption per scenario | Compare gross revenue, estimated net revenue and revenue per available night at a fixed rate. |
| [Results JSON](data/results.json) | One demonstration with two pricing runs | Inspect the recommendation status, evidence score, analyst decision and baseline version. |

In Power BI, import the two CSVs as separate tables. Use `run` and `quote` together to identify evidence rows. Calculate quote coverage as included rows divided by submitted rows within a run. Use a separate visual for estimated net revenue by assumed occupancy.

For a quote coverage measure, name the imported quote table `Quote evidence` and set `included` to True/False. Use `run` on the visual or as a filter.

```dax
Compatible Quote Share =
DIVIDE(
    CALCULATE(COUNTROWS('Quote evidence'), 'Quote evidence'[included] = TRUE()),
    COUNTROWS('Quote evidence')
)
```

## Verify the public results

I exercised the actual FastAPI endpoints twice in a Docker container with networking disabled and in-memory storage. The two replays produced identical exported values. The public script checks the CSVs against the rendered case data and recomputes normalization, the percentile band, the abstention condition and revenue arithmetic.

```bash
python scripts/verify_showcase.py
```

The script uses Python 3.10 or later and its standard library. The exported rows record the screening decisions. Independently recomputing property similarity and validating source eligibility would require the full input records and the private engine.

## Limits of the evidence

The quotes and review are synthetic. The evidence score is a heuristic and the band summarizes the selected sample. Occupancy is supplied by the analyst. Commercial evaluation would require authorized booking data, realized revenue and a documented comparison protocol.
