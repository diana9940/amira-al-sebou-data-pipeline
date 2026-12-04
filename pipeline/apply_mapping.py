import pandas as pd
from cleaning import normalize

products = pd.read_csv("exported_tables/products.csv")
mapping = pd.read_csv("name_mapping.csv")

products["name_norm"] = products["name"].apply(normalize)
lookup = dict(zip(mapping["name_norm"], mapping["canonical_name"]))
products["canonical_name"] = products["name_norm"].map(lookup).fillna(products["name_norm"])

products.to_csv("products_clean.csv", index=False, encoding="utf-8-sig")

print("عدد الصفوف:", len(products))
print("أسماء مختلفة قبل:", products["name"].nunique())
print("أسماء مختلفة بعد:", products["canonical_name"].nunique())
print("صفوف اتغيّر اسمها:", (products["name_norm"] != products["canonical_name"]).sum())