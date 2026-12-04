import pandas as pd

inv = pd.read_csv("exported_tables/invoices.csv")
items = pd.read_csv("invoice_items_clean.csv")
for c in ["total", "paid_amount", "remaining_amount"]:
    inv[c] = pd.to_numeric(inv[c], errors="coerce")
items["line_total"] = pd.to_numeric(items["line_total"], errors="coerce")
items["unit_cost_price"] = pd.to_numeric(items["unit_cost_price"], errors="coerce")

act = inv[inv["status"] != "CANCELLED"]

owed = act[act["remaining_amount"] > 0].sort_values("remaining_amount", ascending=False)
print("فواتير عليها متبقي:", len(owed), "| مجموع المتبقي:", round(owed["remaining_amount"].sum()))
print("أكبر 10 فواتير من المتبقي (%):", round(owed["remaining_amount"].head(10).sum() / owed["remaining_amount"].sum() * 100, 1))
print("فواتير متبقي فيها ليها due_date:", owed["due_date"].notna().sum(), "من", len(owed))
print("فواتير متبقي فيها ليها عميل:", owed["customer_id"].notna().sum(), "من", len(owed))

nocost = items[items["invoice_id"].isin(act["id"]) & (items["unit_cost_price"].fillna(0) <= 0)]
nocost = nocost.sort_values("line_total", ascending=False)
tot = nocost["line_total"].sum()
print("بنود من غير تكلفة:", len(nocost), "| قيمتها:", round(tot))
print("أكبر 20 بند من القيمة دي (%):", round(nocost["line_total"].head(20).sum() / tot * 100, 1))
print("أسماء مختلفة:", nocost["product_name"].nunique())