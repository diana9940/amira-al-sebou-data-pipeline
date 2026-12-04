import pandas as pd

df = pd.read_csv("products_clean.csv")
for c in ["sale_price", "cost_price"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")

zero_sale = df["sale_price"].isna() | (df["sale_price"] <= 0)
zero_cost = df["cost_price"].isna() | (df["cost_price"] <= 0)
print("صفر في الاتنين:", (zero_sale & zero_cost).sum())
print("صفر في واحد بس:", (zero_sale ^ zero_cost).sum())

loss = (df["sale_price"] > 0) & (df["cost_price"] > df["sale_price"])
print("خسارة كبيرة (التكلفة أكتر من 1.5 ضعف):", (loss & (df["cost_price"] > 1.5 * df["sale_price"])).sum())

valid = df[~zero_sale]
before = valid.groupby("name_norm")["sale_price"].nunique()
after = valid.groupby("canonical_name")["sale_price"].nunique()
print("أسماء بأكتر من سعر قبل الدمج:", (before > 1).sum())
print("أسماء بأكتر من سعر بعد الدمج:", (after > 1).sum())

items = pd.read_csv("exported_tables/invoice_items.csv")
print(items.columns.tolist())