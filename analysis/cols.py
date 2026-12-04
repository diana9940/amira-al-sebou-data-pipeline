import pandas as pd

for t in ["branches", "sales_people"]:
    df = pd.read_csv(f"exported_tables/{t}.csv")
    print(t, len(df), df.columns.tolist())