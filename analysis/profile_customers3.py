import pandas as pd
from cleaning import normalize

inv = pd.read_csv("exported_tables/invoices.csv")
cus = pd.read_csv("exported_tables/customers.csv")
act = inv[inv["status"] != "CANCELLED"].copy()

cus["name_norm"] = cus["name"].fillna("").apply(normalize)
cus["phone_norm"] = cus["phone"].fillna("").astype(str).str.replace(r"\D", "", regex=True)

nc = cus["name_norm"].value_counts()
print("أسماء مختلفة:", nc.size, "من", len(cus))
print("تكرار أكتر 5 أسماء:", nc.head(5).tolist())

has_phone = cus[cus["phone_norm"] != ""]
pc = has_phone["phone_norm"].value_counts()
print("أرقام تليفون مختلفة:", pc.size, "من", len(has_phone))
print("تكرار أكتر 3 أرقام:", pc.head(3).tolist())

shared = has_phone[has_phone["phone_norm"].isin(pc[pc > 1].index)]
print("عملاء بتليفون مشترك:", len(shared), "| مجموعات التليفون المشترك:", shared["phone_norm"].nunique())
print("مجموعات فيها أسماء مختلفة:", int((shared.groupby("phone_norm")["name_norm"].nunique() > 1).sum()))

key = cus.set_index("id")["phone_norm"].where(lambda s: s != "")
act["person"] = act["customer_id"].map(key).fillna("id" + act["customer_id"].astype(str))
print("متكررين بالـ customer_id:", int((act.groupby("customer_id")["id"].count() > 1).sum()))
print("متكررين بعد الدمج بالتليفون:", int((act.groupby("person")["id"].count() > 1).sum()))