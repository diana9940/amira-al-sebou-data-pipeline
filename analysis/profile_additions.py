import pandas as pd

add = pd.read_csv("exported_tables/treasury_additions.csv")
inv = pd.read_csv("exported_tables/invoices.csv")

add["amount"] = pd.to_numeric(add["amount"], errors="coerce")
add["created_at"] = pd.to_datetime(add["created_at"], errors="coerce", utc=True)
first_invoice = pd.to_datetime(inv["created_at"], errors="coerce", utc=True).min()

print("أسباب مختلفة:", add["reason"].nunique(), "من", len(add))
print("أكبر 5 مبالغ:", add["amount"].nlargest(5).round().tolist())
print("المتوسط والوسيط:", round(add["amount"].mean()), round(add["amount"].median()))
print("عدد الأيام المختلفة:", add["created_at"].dt.date.nunique())
print("أول وآخر حركة:", add["created_at"].min().date(), add["created_at"].max().date())
print("حركات قبل أول فاتورة:", (add["created_at"] < first_invoice).sum(),
      "بمجموع", round(add.loc[add["created_at"] < first_invoice, "amount"].sum()))
print("مبالغ مكررة بالظبط:", add["amount"].duplicated().sum())