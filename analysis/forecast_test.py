import numpy as np
import pandas as pd

inv = pd.read_csv("exported_tables/invoices.csv")
inv["total"] = pd.to_numeric(inv["total"], errors="coerce")
inv["created_at"] = pd.to_datetime(inv["created_at"], errors="coerce", utc=True)
act = inv[inv["status"] != "CANCELLED"].copy()

daily = act.groupby(act["created_at"].dt.date)["total"].sum()
daily.index = pd.to_datetime(daily.index)
daily = daily.asfreq("D", fill_value=0)

split = pd.Timestamp("2026-11-09")
train, test = daily[daily.index < split], daily[daily.index >= split]

pred_mean = pd.Series(train.tail(14).mean(), index=test.index)

x = np.arange(len(train))
slope, intercept = np.polyfit(x, train.values, 1)
pred_trend = pd.Series(intercept + slope * np.arange(len(train), len(train) + len(test)), index=test.index)

def mae(p):
    return round(float((test - p).abs().mean()))

print("أيام التدريب:", len(train), "| أيام الاختبار:", len(test))
print("متوسط اليوم في الاختبار:", round(float(test.mean())))
print("خطأ متوسط آخر 14 يوم (MAE):", mae(pred_mean))
print("خطأ الاتجاه الخطي (MAE):", mae(pred_trend))
print("ميل الاتجاه (جنيه/يوم):", round(float(slope), 1))