import pandas as pd

items = pd.read_csv("invoice_items_clean.csv")
inv = pd.read_csv("exported_tables/invoices.csv")
active_ids = inv.loc[inv["status"] != "CANCELLED", "id"]
items = items[items["invoice_id"].isin(active_ids)].copy()

for c in ["quantity", "unit_sale_price", "unit_cost_price", "line_total"]:
    items[c] = pd.to_numeric(items[c], errors="coerce")

costed = items[items["unit_cost_price"].fillna(0) > 0].copy()
costed["cost_total"] = costed["quantity"] * costed["unit_cost_price"]
revenue = costed["line_total"].sum()
profit = revenue - costed["cost_total"].sum()

print("بنود لها تكلفة:", len(costed), "من", len(items))
print("نسبة قيمة المبيعات المغطاة بتكلفة:", round(revenue / items["line_total"].sum() * 100, 1))
print("هامش الربح على البنود دي (%):", round(profit / revenue * 100, 1))
print("بنود بخسارة:", (costed["unit_cost_price"] > costed["unit_sale_price"]).sum())
print(costed["item_class"].value_counts())