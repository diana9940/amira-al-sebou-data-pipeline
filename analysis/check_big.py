import pandas as pd

add = pd.read_csv("exported_tables/treasury_additions.csv")
add["amount"] = pd.to_numeric(add["amount"], errors="coerce")
big = add[add["amount"] >= 1_000_000].copy()
big["created_at"] = pd.to_datetime(big["created_at"], errors="coerce", utc=True)
print(big[["id", "amount", "method", "created_at", "branch_id", "created_by_id"]])
print("طول نص السبب:", big["reason"].astype(str).str.len().tolist())
print("طول نص الملاحظات:", big["notes"].astype(str).str.len().tolist())