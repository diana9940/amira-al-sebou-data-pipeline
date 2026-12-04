import pandas as pd

inv = pd.read_csv("exported_tables/invoices.csv")
pay = pd.read_csv("exported_tables/payments.csv")

pay["amount"] = pd.to_numeric(pay["amount"], errors="coerce")
inv["paid_amount"] = pd.to_numeric(inv["paid_amount"], errors="coerce")

paid_sum = pay.groupby("invoice_id")["amount"].sum()
inv["payments_sum"] = inv["id"].map(paid_sum).fillna(0)

print("فواتير المدفوع فيها لا يساوي مجموع الدفعات:", ((inv["paid_amount"] - inv["payments_sum"]).abs() > 0.01).sum())
print("دفعات فاتورتها مش موجودة:", (~pay["invoice_id"].isin(inv["id"])).sum())
print("أرقام إيصالات مكررة:", pay["receipt_number"].duplicated().sum())
print("دفعات مبلغها صفر أو سالب:", (pay["amount"].fillna(0) <= 0).sum())

cancelled = inv.loc[inv["status"] == "CANCELLED", "id"]
print("دفعات على فواتير ملغية:", pay["invoice_id"].isin(cancelled).sum())

print(pay["method"].value_counts(dropna=False)) 