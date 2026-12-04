import pandas as pd
from cleaning import normalize

inv = pd.read_csv("exported_tables/invoices.csv")
cus = pd.read_csv("exported_tables/customers.csv")
inv["total"] = pd.to_numeric(inv["total"], errors="coerce")
act = inv[inv["status"] != "CANCELLED"]

per = act.groupby("customer_id")["total"].agg(["count", "sum"]).sort_values("count", ascending=False)
top5 = per.head(5)
print("أكتر 5 عملاء من حيث عدد الفواتير:", top5["count"].tolist())
print("نسبة مبيعاتهم من الإجمالي (%):", (top5["sum"] / act["total"].sum() * 100).round(1).tolist())

print("عملاء من غير تليفون:", cus["phone"].isna().sum(), "من", len(cus))
ph = cus["phone"].dropna().astype(str).str.replace(r"\D", "", regex=True)
ph = ph[ph != ""]
print("أرقام تليفون مكررة (صفوف زيادة):", ph.duplicated().sum())

names = cus["name"].dropna().apply(normalize)
print("أسماء مكررة بعد التنضيف (صفوف زيادة):", names.duplicated().sum())

row = cus[cus["id"] == per.index[0]].iloc[0]
print("العميل الأكتر فواتير: تليفون فاضي؟", pd.isna(row["phone"]), "| إيميل فاضي؟", pd.isna(row["email"]))