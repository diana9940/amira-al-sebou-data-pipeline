import pandas as pd

from cleaning import attributes_match

prods = pd.read_csv("products_clean.csv")
items = pd.read_csv("exported_tables/invoice_items.csv")
items_clean = pd.read_csv("invoice_items_clean.csv")
inv = pd.read_csv("exported_tables/invoices.csv")
pay = pd.read_csv("exported_tables/payments.csv")
dec = pd.read_csv("llm_decisions.csv")
dec_manual = pd.read_csv("manual_decisions.csv")
mapping = pd.read_csv("name_mapping.csv")
branches_n = len(pd.read_csv("exported_tables/branches.csv"))
people_n = len(pd.read_csv("exported_tables/sales_people.csv"))

for c in ["sale_price", "cost_price"]:
    prods[c] = pd.to_numeric(prods[c], errors="coerce")

zero_price = (prods["sale_price"].fillna(0) <= 0).sum()
loss = (prods["cost_price"] > prods["sale_price"]).sum()
cancelled = inv.loc[inv["status"] == "CANCELLED", "id"]

# Pairs the model called "same" that also pass the number/colour/size guard
yes = dec[dec["same"].astype(str) == "True"]
pairs_after_guard = int(yes.apply(lambda r: attributes_match(r["name_a"], r["name_b"]), axis=1).sum()) if len(yes) else 0
manual_linked = int((items_clean["item_class"] == "manual_matched").sum())

no_pid = items["product_id"].isna()
cost = pd.to_numeric(items["unit_cost_price"], errors="coerce").fillna(0)

items["line_total_n"] = pd.to_numeric(items["line_total"], errors="coerce")
active_ids = inv.loc[inv["status"] != "CANCELLED", "id"]
act_items = items[items["invoice_id"].isin(active_ids)]
share = act_items.loc[act_items["product_id"].isna(), "line_total_n"].sum() / act_items["line_total_n"].sum()

act = inv[inv["status"] != "CANCELLED"]

NOTHING = "Nothing changed"
rows = [
    ("products", "Product names written in different forms (unified)", prods["name_norm"].ne(prods["canonical_name"]).sum(), "canonical_name column (LLM + rule guard)", "name column unchanged"),
    ("products", "Sale price and cost both zero", zero_price, "Logged only", NOTHING),
    ("products", "Cost above sale price", loss, "Logged only", NOTHING),
    ("invoice_items", "Items without product_id", no_pid.sum(), f"{manual_linked} linked by the LLM, the rest left unlinked", NOTHING),
    ("invoice_items", "price_review_status = pending", (items["price_review_status"] == "pending").sum(), "Logged only", NOTHING),
    ("invoices", "Cancelled invoices", len(cancelled), "Excluded from analysis", NOTHING),
    ("payments", "Payments on cancelled invoices", pay["invoice_id"].isin(cancelled).sum(), "Needs review", NOTHING),
    ("llm", "Names inside unification groups", len(mapping), "Number/colour guard", "-"),
    ("llm", "Pairs judged 'same' after the guard", pairs_after_guard, "Number/colour guard", "-"),
    ("llm", "Pairs judged by the model (products)", len(dec), "qwen2.5:3b (local)", "-"),
    ("llm", "Names judged by the model (items without product_id)", len(dec_manual), "qwen2.5:3b (local) + guard", "-"),
    ("invoice_items", "Items without product_id and with zero cost", (no_pid & (cost <= 0)).sum(), "Excluded from margin", NOTHING),
    ("invoice_items", "manual_product = t (meaning unconfirmed)", (items["manual_product"].astype(str) == "t").sum(), "Logged only", NOTHING),
    ("invoice_items", "Share of item sales value without product_id (%)", round(share * 100, 1), "Logged only", NOTHING),
    ("invoices", "Branches with no invoices", branches_n - act["branch_id"].nunique(), "Logged only", NOTHING),
    ("invoices", "Sales reps with no invoices", people_n - act["sales_person_id"].nunique(), "Logged only", NOTHING),
]

report = pd.DataFrame(rows, columns=["Table", "Issue", "Count", "Handling", "Original data"])
report["Count"] = report["Count"].apply(lambda v: str(int(v)) if float(v).is_integer() else str(v))
report.to_csv("data_quality_report.csv", index=False, encoding="utf-8-sig")
print(report.to_string(index=False))