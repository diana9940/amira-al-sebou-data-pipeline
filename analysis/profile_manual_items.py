import pandas as pd
from cleaning import normalize

items = pd.read_csv("exported_tables/invoice_items.csv")
prods = pd.read_csv("products_clean.csv")

manual = items[items["product_id"].isna()].copy()
manual["name_norm"] = manual["product_name"].apply(normalize)

known = set(prods["name_norm"]) | set(prods["canonical_name"])
manual["matched"] = manual["name_norm"].isin(known)

print("قيم manual_product:", manual["manual_product"].value_counts(dropna=False).to_dict())
print("أسماء مختلفة في البنود اليدوية:", manual["name_norm"].nunique())
print("بنود اسمها موجود في المنتجات:", manual["matched"].sum())
print("بنود اسمها مش موجود:", (~manual["matched"]).sum())
print("أسماء مختلفة مش موجودة:", manual.loc[~manual["matched"], "name_norm"].nunique())