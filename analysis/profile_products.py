import pandas as pd

df = pd.read_csv("exported_tables/products.csv")

print(df.columns.tolist())
print("عدد الصفوف:", len(df))
print("أسماء مختلفة:", df["name"].nunique())
print("أسماء فاضية:", df["name"].isna().sum())