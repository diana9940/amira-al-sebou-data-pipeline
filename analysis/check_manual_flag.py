import pandas as pd

items = pd.read_csv("exported_tables/invoice_items.csv")

print(items["manual_product"].value_counts(dropna=False))
print(pd.crosstab(items["manual_product"].astype(str), items["product_id"].isna()))