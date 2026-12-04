import pandas as pd

for t in ["payments", "expenses", "treasury_additions", "partner_transactions"]:
    df = pd.read_csv(f"exported_tables/{t}.csv")
    print(t, len(df), df.columns.tolist())