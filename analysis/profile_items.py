import pandas as pd

items = pd.read_csv("exported_tables/invoice_items.csv")
prods = pd.read_csv("products_clean.csv")

for c in ["unit_sale_price", "unit_cost_price"]:
    items[c] = pd.to_numeric(items[c], errors="coerce")
prods["sale_price"] = pd.to_numeric(prods["sale_price"], errors="coerce")

print("عدد البنود:", len(items))
print("بنود من غير product_id:", items["product_id"].isna().sum())
print(items["price_review_status"].value_counts(dropna=False))

zero_ids = prods.loc[prods["sale_price"].fillna(0) <= 0, "id"]
sold = items[items["product_id"].isin(zero_ids)]
print("منتجات سعرها صفر واتباعت:", sold["product_id"].nunique(), "من", len(zero_ids))

print("بنود سعر البيع فيها صفر أو فاضي:", (items["unit_sale_price"].fillna(0) <= 0).sum())
print("بنود التكلفة فيها أكبر من سعر البيع:", (items["unit_cost_price"] > items["unit_sale_price"]).sum())