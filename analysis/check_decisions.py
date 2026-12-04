import pandas as pd

df = pd.read_csv("llm_decisions.csv")
print(df["same"].value_counts(dropna=False))