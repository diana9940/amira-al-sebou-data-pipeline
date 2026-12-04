import pandas as pd

inv = pd.read_csv("exported_tables/invoices.csv")
cus = pd.read_csv("exported_tables/customers.csv")
inv["total"] = pd.to_numeric(inv["total"], errors="coerce")
act = inv[inv["status"] != "CANCELLED"]

print("أعمدة العملاء:", cus.columns.tolist())
print("عدد العملاء:", len(cus))
print("فواتير من غير عميل:", act["customer_id"].isna().sum(), "من", len(act))
print("أنواع party_type:", act["party_type"].value_counts(dropna=False).to_dict())

per = act.dropna(subset=["customer_id"]).groupby("customer_id")["total"].agg(["count", "sum"])
print("عملاء ليهم فواتير:", len(per))
print("عملاء اشتروا أكتر من مرة:", (per["count"] > 1).sum())
print("أكتر عدد فواتير لعميل واحد:", int(per["count"].max()))
print("نسبة مبيعات أكبر 10 عملاء من إجمالي المبيعات (%):", round(per["sum"].nlargest(10).sum() / act["total"].sum() * 100, 1))