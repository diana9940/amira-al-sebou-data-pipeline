import pandas as pd

inv = pd.read_csv("exported_tables/invoices.csv")
inv["total"] = pd.to_numeric(inv["total"], errors="coerce")
inv["created_at"] = pd.to_datetime(inv["created_at"], errors="coerce", utc=True)
act = inv[inv["status"] != "CANCELLED"].copy()

q1, q3 = act["total"].quantile([0.25, 0.75])
upper = q3 + 1.5 * (q3 - q1)
big = act[act["total"] > upper]

print("حد الشذوذ (IQR):", round(upper))
print("عدد الفواتير الشاذة:", len(big), "من", len(act))
print("نسبتها من المبيعات (%):", round(big["total"].sum() / act["total"].sum() * 100, 1))
print("أكبر 5 فواتير:", act["total"].nlargest(5).round().tolist())

wk = act[(act["created_at"] >= "2026-10-26") & (act["created_at"] < "2026-11-02")]
print("مبيعات أسبوع 26/10 من غير أكبر فاتورة:", round(wk["total"].sum() - wk["total"].max()))