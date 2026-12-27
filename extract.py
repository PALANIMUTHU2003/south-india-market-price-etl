import os, sys, time
from datetime import datetime, timedelta, timezone
import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()
URL = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
STATES = ["Tamil Nadu", "Kerala", "Karnataka", "Andhra Pradesh", "Telangana"]

def get_page(offset):
    params = {"api-key": os.environ["DATA_GOV_KEY"], "format": "json",
              "limit": 100, "offset": offset}
    headers = {"User-Agent": "Mozilla/5.0"}
    for attempt in range(3):
        try:
            r = requests.get(URL, params=params, headers=headers, timeout=180)
            r.raise_for_status()
            return r.json()["records"]
        except Exception as e:
            print("Retrying:", type(e).__name__)
            time.sleep(10)
    sys.exit("API failed after 3 tries")

rows, offset = [], 0
while True:
    page = get_page(offset)
    if not page:
        break
    rows += page
    offset += len(page)
    print("Fetched", offset)

df = pd.DataFrame(rows)
if df.empty:
    sys.exit("No records returned")
df.columns = df.columns.str.lower()
names = {s.lower(): s for s in STATES}
df["state"] = df["state"].astype(str).str.split().str.join(" ").str.lower().map(names)
df = df[df["state"].notna()]

today_ist = datetime.now(timezone(timedelta(hours=5, minutes=30)))
path = f"data/raw/mandi_{today_ist:%Y%m%d}.csv"
os.makedirs("data/raw", exist_ok=True)
df.to_csv(path, index=False)

print(len(df), "rows saved to", path)
print(df.head())