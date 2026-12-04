import pandas as pd
from cleaning import normalize, attributes_match

dec = pd.read_csv("llm_decisions.csv")
yes = dec[dec["same"].astype(str) == "True"]

print("أزواج True قبل الحارس:", len(yes))
yes = yes[yes.apply(lambda r: attributes_match(r["name_a"], r["name_b"]), axis=1)]
print("أزواج True بعد الحارس:", len(yes))
parent = {}


def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


for a, b in zip(yes["name_a"], yes["name_b"]):
    parent[find(a)] = find(b)

products = pd.read_csv("exported_tables/products.csv")
counts = products["name"].apply(normalize).value_counts()

groups = {}
for name in list(parent):
    groups.setdefault(find(name), []).append(name)

rows = []
for members in groups.values():
    canonical = sorted(members, key=lambda n: (-counts.get(n, 0), len(n)))[0]
    for m in members:
        rows.append((m, canonical, len(members)))

out = pd.DataFrame(rows, columns=["name_norm", "canonical_name", "group_size"])
out.to_csv("name_mapping.csv", index=False, encoding="utf-8-sig")

print("عدد المجموعات:", len(groups))
print("أحجام المجموعات:")
print(out.drop_duplicates("canonical_name")["group_size"].value_counts().sort_index())