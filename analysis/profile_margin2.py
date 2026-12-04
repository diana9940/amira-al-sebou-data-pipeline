import pandas as pd

items = pd.read_csv("invoice_items_clean.csv")
inv = pd.read_csv("exported_tables/invoices.csv")
prods = pd.read_csv("products_clean.csv")[["id", "canonical_name"]]
prods.columns = ["product_id", "canonical_name"]

items = items[items["invoice_id"].isin(inv.loc[inv["status"] != "CANCELLED", "id"])]
items = items.merge(prods, on="product_id", how="left")
for c in ["quantity", "unit_cost_price", "line_total"]:
    items[c] = pd.to_numeric(items[c], errors="coerce")

costed = items[items["unit_cost_price"].fillna(0) > 0].copy()
costed["cost_total"] = costed["quantity"] * costed["unit_cost_price"]
costed["profit"] = costed["line_total"] - costed["cost_total"]

g = costed.groupby("canonical_name").agg(revenue=("line_total", "sum"), profit=("profit", "sum"), qty=("quantity", "sum"))
g["margin_pct"] = g["profit"] / g["revenue"] * 100

print("منتجات ليها تكلفة:", len(g))
big = g[g["revenue"] >= 1000]
print("منتجات إيرادها 1000 أو أكتر:", len(big))
print("أعلى هامش (٪):", big["margin_pct"].nlargest(3).round(1).tolist())
print("أقل هامش (٪):", big["margin_pct"].nsmallest(3).round(1).tolist())
print("منتجات هامشها سالب:", (g["margin_pct"] < 0).sum())