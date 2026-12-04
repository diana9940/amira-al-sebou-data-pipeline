import pandas as pd

items = pd.read_csv("exported_tables/invoice_items.csv")
inv = pd.read_csv("exported_tables/invoices.csv")
pay = pd.read_csv("exported_tables/payments.csv")

num = ["subtotal", "discount_amount", "shipping_price", "total", "paid_amount", "remaining_amount"]
for c in num:
    inv[c] = pd.to_numeric(inv[c], errors="coerce")
items["line_total"] = pd.to_numeric(items["line_total"], errors="coerce")

line_sum = items.groupby("invoice_id")["line_total"].sum()
inv["items_sum"] = inv["id"].map(line_sum)

print("فواتير subtotal فيها لا يساوي مجموع البنود:", ((inv["subtotal"] - inv["items_sum"]).abs() > 0.01).sum())

expected_total = inv["subtotal"] - inv["discount_amount"].fillna(0) + inv["shipping_price"].fillna(0)
print("فواتير total فيها غلط:", ((inv["total"] - expected_total).abs() > 0.01).sum())

print("فواتير المدفوع + المتبقي لا يساوي الإجمالي:", ((inv["paid_amount"] + inv["remaining_amount"] - inv["total"]).abs() > 0.01).sum())

print(inv["status"].value_counts(dropna=False))
print(inv["payment_status"].value_counts(dropna=False))
print(pay.columns.tolist())