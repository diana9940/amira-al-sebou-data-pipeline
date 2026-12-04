import difflib
import pandas as pd
from cleaning import normalize

items = pd.read_csv("exported_tables/invoice_items.csv")
prods = pd.read_csv("products_clean.csv")

manual = items[items["product_id"].isna()]
names = manual["product_name"].apply(normalize).drop_duplicates().tolist()
catalog = prods["canonical_name"].drop_duplicates().tolist()

rows = []
for n in names:
    best = difflib.get_close_matches(n, catalog, n=1, cutoff=0.0)[0]
    score = difflib.SequenceMatcher(None, n, best).ratio()
    rows.append((n, best, round(score, 2)))

out = pd.DataFrame(rows, columns=["manual_name", "best_catalog_name", "score"])
out.to_csv("manual_candidates.csv", index=False, encoding="utf-8-sig")

bins = pd.cut(out["score"], [0, 0.6, 0.7, 0.8, 0.9, 1.0], include_lowest=True)
print(bins.value_counts().sort_index())