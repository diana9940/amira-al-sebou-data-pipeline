import pandas as pd
from cleaning import normalize

dec = pd.read_csv("manual_decisions.csv")
print(dec["same"].value_counts(dropna=False))

items = pd.read_csv("exported_tables/invoice_items.csv")
manual = items[items["product_id"].isna()]
names = manual["product_name"].apply(normalize)

yes = set(dec.loc[dec["same"].astype(str) == "True", "name_a"])
print("بنود هتتربط:", names.isin(yes).sum(), "من", len(manual))