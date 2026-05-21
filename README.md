# World Bank API — Socioeconomic Data Pipeline

> A full data workflow built on the public World Bank v2 API: paginated API consumption, pandas transformation, Seaborn visualization, and SQLite persistence — no authentication required.

---

## Problem

Public datasets like the World Bank's offer a wealth of historical economic and social indicators, but accessing them programmatically requires understanding REST pagination, handling unreliable network connections, and transforming nested JSON into analysis-ready DataFrames. This project builds a complete pipeline from raw API call to SQL database, covering each step explicitly.

## Dataset

- **Source:** [World Bank v2 REST API](https://datahelpdesk.worldbank.org/knowledgebase/articles/898581)
- **Countries:** Argentina, Brazil, Chile, Colombia, Mexico (ISO3: ARG, BRA, CHL, COL, MEX)
- **Time range:** 2010–2024
- **Indicators:**

| Indicator ID | Description |
|---|---|
| `NY.GDP.PCAP.CD` | GDP per capita (current USD) |
| `SP.DYN.LE00.IN` | Life expectancy at birth (years) |
| `EN.ATM.CO2E.PC` | CO2 emissions per capita (metric tons) |

## Approach

1. **API exploration:** Queried the `/country` endpoint to inspect pagination metadata (`payload[0]`) and data structure (`payload[1]`). Planned a while-loop to handle multi-page responses.
2. **Resilient HTTP session:** Configured a `requests.Session` with `urllib3.Retry` (5 retries, exponential backoff, retry on 429/5xx) to reduce timeout failures against the public API.
3. **Paginated download:** `fetch_indicator_data()` loops over pages until `page >= total_pages`, collecting all rows into a list of dicts across countries and indicators.
4. **DataFrame construction:** One DataFrame per indicator with columns `country`, `year`, `value`. Cleaned nulls, cast `year` to `int` and `value` to `float`.
5. **Visualization:**
   - Line chart: GDP per capita by country from 2010–2024 — reveals diverging growth trajectories
   - Scatter plot: GDP per capita vs CO2 per capita for the most recent available year — explores the income–emissions relationship
6. **SQL persistence:** SQLAlchemy `create_engine("sqlite:///world_bank_analysis.db")` + `df.to_sql(..., if_exists="replace")` for each indicator table. Validated with `pd.read_sql()`.

## Results

- **GDP per capita** shows clear income-tier separation: Chile and Mexico consistently higher than Colombia and Argentina (post-2018 currency crisis). Brazil's trajectory is notably volatile.
- **CO2 vs GDP scatter** shows a positive correlation in 2022 — higher-income countries in this group tend to emit more per capita — though the relationship is not perfectly linear across just 5 data points.
- **Life expectancy** converged across all five countries in the 2010s, then dipped in 2021 (COVID-19 mortality impact visible in the data).

## Tech Stack

`Python` · `requests` · `pandas` · `Matplotlib` · `Seaborn` · `SQLAlchemy` · `SQLite`

## Run It Locally

```bash
git clone https://github.com/matthewkane-ml/API_MTK.git
cd API_MTK
pip install -r requirements.txt

# Open the solution notebook
jupyter notebook src/solution.ipynb
```

The `explore.ipynb` notebook is the blank working file. `INSTRUCTIONS.md` contains the full step-by-step brief. `solution.ipynb` shows the complete implementation.

## What I'd Do Next

- Add more indicators (unemployment rate, literacy, access to electricity) to build a richer cross-country comparison
- Cache API responses locally to avoid redundant network calls during iterative analysis
- Build a Streamlit dashboard so the charts update dynamically when the user selects different countries or indicators

---

**Author:** Matthew Kane — [LinkedIn](https://www.linkedin.com/in/thomas-k-392094410/) · [GitHub portfolio](https://github.com/matthewkane-ml)
