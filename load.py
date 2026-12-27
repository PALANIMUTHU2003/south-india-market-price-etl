import glob, os, sys
import pandas as pd
import psycopg
from dotenv import load_dotenv

load_dotenv()
path = sys.argv[1] if len(sys.argv) > 1 else max(glob.glob("data/raw/mandi_*.csv"))
name = os.path.basename(path)

# 1. Clean
df = pd.read_csv(path)
df.columns = df.columns.str.lower()
text = ["state", "district", "market", "commodity", "variety", "grade"]
prices = ["min_price", "max_price", "modal_price"]
for c in text:
    df[c] = df[c].fillna("Unknown").astype(str).str.strip()
df["state"] = df["state"].str.split().str.join(" ")
for c in prices:
    df[c] = pd.to_numeric(df[c], errors="coerce")
df["arrival_date"] = pd.to_datetime(df["arrival_date"], format="%d/%m/%Y", errors="coerce")

# 2. Mark bad rows: the first reason found is kept
df["reason"] = ""

def mark(mask, reason):
    df.loc[mask & (df.reason == ""), "reason"] = reason

mark(df.arrival_date.isna(), "bad date")
mark(df[prices].isna().any(axis=1) | (df[prices] <= 0).any(axis=1), "bad price")
mark((df.min_price > df.modal_price) | (df.modal_price > df.max_price), "price order wrong")
dup = df[df.reason == ""].duplicated(["arrival_date"] + text)
df.loc[dup[dup].index, "reason"] = "duplicate"

good = df[df.reason == ""].copy()
bad = df[df.reason != ""]
good["arrival_date"] = good.arrival_date.dt.date
cols = ["arrival_date"] + text + prices

# 3. Load (all or nothing)
with psycopg.connect(os.environ["NEON_URL"]) as conn, conn.cursor() as cur:
    cur.execute("DELETE FROM temp_prices")
    cur.executemany(
        f"INSERT INTO temp_prices ({','.join(cols)}) VALUES ({','.join(['%s'] * len(cols))})",
        good[cols].values.tolist())
    cur.execute("DELETE FROM bad_rows WHERE file_name = %s", (name,))
    cur.executemany("INSERT INTO bad_rows VALUES (%s, %s, %s)",
                    [(name, r["reason"], r.to_json()) for _, r in bad.iterrows()])
    cur.execute("""INSERT INTO dates
        SELECT DISTINCT to_char(arrival_date, 'YYYYMMDD')::int, arrival_date,
               extract(month FROM arrival_date)::int, extract(year FROM arrival_date)::int
        FROM temp_prices ON CONFLICT DO NOTHING""")
    cur.execute("""INSERT INTO markets (state, district, market)
        SELECT DISTINCT state, district, market FROM temp_prices
        ON CONFLICT DO NOTHING""")
    cur.execute("""INSERT INTO items (commodity, variety, grade)
        SELECT DISTINCT commodity, variety, grade FROM temp_prices
        ON CONFLICT DO NOTHING""")
    cur.execute("""INSERT INTO daily_prices
        SELECT d.date_id, m.market_id, i.item_id,
               t.min_price, t.max_price, t.modal_price
        FROM temp_prices t
        JOIN dates d ON d.full_date = t.arrival_date
        JOIN markets m USING (state, district, market)
        JOIN items i USING (commodity, variety, grade)
        WHERE true
        ON CONFLICT (date_id, market_id, item_id) DO UPDATE SET
          min_price = excluded.min_price, max_price = excluded.max_price,
          modal_price = excluded.modal_price""")
    cur.execute("INSERT INTO run_log (file_name, rows_read, rows_loaded, rows_rejected) "
                "VALUES (%s, %s, %s, %s)", (name, len(df), len(good), len(bad)))

print(len(good), "loaded,", len(bad), "rejected")
if good.empty:
    sys.exit("No good rows: check bad_rows")