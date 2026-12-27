import pandas as pd
d = pd.read_csv("data/raw/mandi_20261225.csv")
d.columns = d.columns.str.lower()
key = ["arrival_date", "state", "district", "market",
       "commodity", "variety", "grade"]
print("exact copies:", d.duplicated().sum())
print("same key:", d.duplicated(key).sum())