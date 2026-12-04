import pandas as pd

inv = pd.read_csv("exported_tables/invoices.csv")
inv["total"] = pd.to_numeric(inv["total"], errors="coerce")
inv["created_at"] = pd.to_datetime(inv["created_at"], errors="coerce", utc=True)
act = inv[inv["status"] != "CANCELLED"].copy()
act["أسبوع"] = act["created_at"].dt.tz_localize(None).dt.to_period("W").dt.start_time.dt.strftime("%d/%m")

g = act.groupby("أسبوع")["total"].agg(["count", "sum", "median", "max"]).round(0)
g.columns = ["عدد الفواتير", "المبيعات", "وسيط الفاتورة", "أكبر فاتورة"]
print(g)