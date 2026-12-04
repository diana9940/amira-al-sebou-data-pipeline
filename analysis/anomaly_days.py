import pandas as pd

inv = pd.read_csv("exported_tables/invoices.csv")
inv["total"] = pd.to_numeric(inv["total"], errors="coerce")
inv["created_at"] = pd.to_datetime(inv["created_at"], errors="coerce", utc=True)
act = inv[inv["status"] != "CANCELLED"].copy()

daily = act.groupby(act["created_at"].dt.date)["total"].sum()
daily.index = pd.to_datetime(daily.index)
daily = daily.asfreq("D", fill_value=0)

median = daily.median()
mad = (daily - median).abs().median()
z = 0.6745 * (daily - median) / mad
flag = daily[z.abs() > 3.5]

print("أيام:", len(daily), "| وسيط اليوم:", round(float(median)))
print("أيام شاذة:", len(flag))
print("نسبة مبيعاتها من الإجمالي (%):", round(float(flag.sum() / daily.sum() * 100), 1))
print("أيام مبيعاتها صفر:", int((daily == 0).sum()))