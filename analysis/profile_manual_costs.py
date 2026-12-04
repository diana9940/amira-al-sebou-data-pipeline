import pandas as pd

items = pd.read_csv("exported_tables/invoice_items.csv")
sug = pd.read_csv("exported_tables/manual_product_suggestions.csv")

for c in ["unit_cost_price", "unit_sale_price"]:
    items[c] = pd.to_numeric(items[c], errors="coerce")

manual = items[items["manual_product"].astype(str) == "t"]
others = items.drop(manual.index)

print("بنود manual_product:", len(manual))
print("تكلفة صفر أو فاضية في دول:", (manual["unit_cost_price"].fillna(0) <= 0).sum())
print("تكلفة صفر أو فاضية في باقي البنود:", (others["unit_cost_price"].fillna(0) <= 0).sum())
print(manual["price_review_status"].value_counts(dropna=False))
print(sug.columns.tolist())
print("صفوف جدول المقترحات:", len(sug))