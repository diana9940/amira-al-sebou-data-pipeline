import pandas as pd

df = pd.read_csv("products_clean.csv")
for c in ["sale_price", "cost_price"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")

print("سعر بيع صفر أو فاضي:", ((df["sale_price"].isna()) | (df["sale_price"] <= 0)).sum())
print("تكلفة صفر أو فاضية:", ((df["cost_price"].isna()) | (df["cost_price"] <= 0)).sum())
print("تكلفة أكبر من سعر البيع:", ((df["sale_price"] > 0) & (df["cost_price"] > df["sale_price"])).sum())

prices = df.groupby("canonical_name")["sale_price"].nunique()
print("أسماء موحّدة ليها أكتر من سعر:", (prices > 1).sum())