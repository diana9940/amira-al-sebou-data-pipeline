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
costed["profit"] = costed["line_total"] - costed["quantity"] * costed["unit_cost_price"]

g = costed.groupby("canonical_name").agg(revenue=("line_total", "sum"), profit=("profit", "sum"))
g["margin_pct"] = g["profit"] / g["revenue"] * 100
g = g.sort_values("profit", ascending=False)

total_profit = g["profit"].sum()
print("إجمالي الربح على المنتجات ذات التكلفة:", round(total_profit))
print("نسبة أعلى 10 منتجات من الربح (%):", round(g["profit"].head(10).sum() / total_profit * 100, 1))
print("نسبة أعلى 20 منتج من الربح (%):", round(g["profit"].head(20).sum() / total_profit * 100, 1))

big_rev = g[g["revenue"] >= g["revenue"].quantile(0.9)]
print("منتجات في أعلى 10% إيرادًا:", len(big_rev))
print("منهم هامشهم أقل من 20%:", (big_rev["margin_pct"] < 20).sum())