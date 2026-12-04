import pandas as pd

pay = pd.read_csv("exported_tables/payments.csv")
exp = pd.read_csv("exported_tables/expenses.csv")
add = pd.read_csv("exported_tables/treasury_additions.csv")
par = pd.read_csv("exported_tables/partner_transactions.csv")

for df in (pay, exp, add, par):
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

print("قيم transaction_type:")
print(par.groupby("transaction_type")["amount"].agg(["count", "sum"]))

for name, df in [("payments", pay), ("expenses", exp), ("treasury_additions", add), ("partner_transactions", par)]:
    print(name, "- المجموع:", round(df["amount"].sum()), "| طرق الدفع:", df["method"].value_counts(dropna=False).to_dict())