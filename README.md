# 🥬 South India Market Price ETL

A daily pipeline that collects wholesale market prices for five South Indian states and shows them in a simple web app.

**Live app:** https://nammamarket.streamlit.app/

<img width="1868" height="830" alt="Screenshot 2026-12-28 145331" src="https://github.com/user-attachments/assets/ac7e71f2-0502-4c93-b314-1b0c0e2f847a" />

<img width="1777" height="822" alt="Screenshot 2026-12-28 145347" src="https://github.com/user-attachments/assets/b9a58ccb-2660-443b-b483-25e1f27d4426" />

## What it answers

- Which market sells an item cheapest?
- What will my vegetables cost?
- Is my shop's price high?
- Which items went up or down? (same markets compared)
- What are prices in my district?

The shopping list can be shared on WhatsApp.

Item names appear in English and the state's language (Tamil, Malayalam, Kannada, Telugu).

## Architecture

```mermaid
flowchart TD
    A[data.gov.in API] --> B[GitHub Actions: daily schedule]
    B --> C[extract.py: fetch and filter 5 states]
    C --> D[CSV in data/raw]
    D --> E[load.py: clean and validate]
    E --> F[(Neon PostgreSQL)]
    F --> G[Streamlit app]
```

## Data model

Star schema:

| Table | Purpose |
|---|---|
| `daily_prices` | Fact table: min, max and modal price |
| `dates`, `markets`, `items` | Dimension tables |
| `temp_prices` | Staging |
| `bad_rows` | Rejected rows with a reason |
| `run_log` | Row counts for each load |
| `price_report` | View used by the app |

## How it works

- **Incremental load:** upsert on date, market and item, so reloading a file creates no duplicates.
- **Data quality:** rejects duplicates, missing or zero prices, bad dates and wrong price order, and keeps the first reason found.
- **Failure signal:** a run with no good rows is logged and then fails.
- **Security:** keys are kept in secrets, and the public app uses a read-only database user.

## A problem I found

One day's file loaded 5,776 rows and rejected 1,432. I checked the rejects: all were exact duplicate rows, so no price information was lost by removing them.

## Tech stack

Python, Pandas, PostgreSQL (Neon), SQL, GitHub Actions, Streamlit, Plotly.

## Run it locally

1. `python -m venv .venv` and activate it.
2. `pip install pandas requests python-dotenv "psycopg[binary]" streamlit plotly` (the app also needs the `theme_switch` component it imports)
3. Create the database tables and view.
4. Add `DATA_GOV_KEY` and `NEON_URL` to a `.env` file.
5. `python extract.py`, then `python load.py`, then `streamlit run app.py`.

## Limitations

- Prices are wholesale and depend on which markets report that day.
- History is short and grows daily.
- The retail price guide in the app assumes a 20–40% markup. It is not measured data.
- Translated names need review by native speakers.

## Next steps

- Automated tests
- A question-answering bot

## Data source

[data.gov.in](https://data.gov.in), Government of India (Agmarknet market prices).
