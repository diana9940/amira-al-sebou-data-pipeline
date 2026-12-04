import pandas as pd
from cleaning import signature

m = pd.read_csv("name_mapping.csv")
bad = []

for canon, g in m.groupby("canonical_name"):
    sigs = set()
    for name in g["name_norm"]:
        nums, attrs = signature(name)
        sigs.add((frozenset(nums), frozenset(attrs)))
    if len(sigs) > 1:
        bad.append(canon)

total = m["canonical_name"].nunique()
print("مجموعات مشبوهة:", len(bad), "من", total)

sizes = m[m["canonical_name"].isin(bad)].drop_duplicates("canonical_name")["group_size"]
print("أحجامها:", sizes.tolist())