import pandas as pd

inv = pd.read_csv("exported_tables/invoices.csv")
inv["total"] = pd.to_numeric(inv["total"], errors="coerce")
active = inv[inv["status"] != "CANCELLED"]

print("فواتير حسب الفرع:")
print(active["branch_id"].value_counts(dropna=False))
print("فواتير حسب المندوب:")
print(active["sales_person_id"].value_counts(dropna=False))

share = active.groupby("sales_person_id")["total"].sum() / active["total"].sum()
print("نسبة كل مندوب من المبيعات:")
print((share * 100).round(1).sort_values(ascending=False))