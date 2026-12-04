import pandas as pd
from cleaning import normalize

items = pd.read_csv("exported_tables/invoice_items.csv")
dec = pd.read_csv("manual_decisions.csv")
prods = pd.read_csv("products_clean.csv")

yes = dec[dec["same"].astype(str) == "True"]
lookup = dict(zip(yes["name_a"], yes["name_b"]))

items["name_norm"] = items["product_name"].apply(normalize)
is_manual = items["product_id"].isna()

items["matched_product"] = None
items.loc[is_manual, "matched_product"] = items.loc[is_manual, "name_norm"].map(lookup)

items["item_class"] = "catalog"
items.loc[is_manual & items["matched_product"].notna(), "item_class"] = "manual_matched"
items.loc[is_manual & items["matched_product"].isna(), "item_class"] = "no_product_id"

items.to_csv("invoice_items_clean.csv", index=False, encoding="utf-8-sig")
print(items["item_class"].value_counts())