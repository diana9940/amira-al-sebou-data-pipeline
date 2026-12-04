import difflib
import pandas as pd
from cleaning import normalize

df = pd.read_csv("exported_tables/products.csv")
df["name_norm"] = df["name"].apply(normalize)
names = df["name_norm"].drop_duplicates().tolist()

pairs = []
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a, b = names[i], names[j]
        score = difflib.SequenceMatcher(None, a, b).ratio()
        if score >= 0.8:
            pairs.append((a, b, round(score, 2)))

out = pd.DataFrame(pairs, columns=["name_a", "name_b", "score"])
out.to_csv("candidate_pairs.csv", index=False, encoding="utf-8-sig")
print("عدد الأزواج المرشحة:", len(pairs))