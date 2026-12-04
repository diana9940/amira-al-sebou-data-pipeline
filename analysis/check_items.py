import pandas as pd

items = pd.read_csv("exported_tables/invoice_items.csv")
inv = pd.read_csv("exported_tables/invoices.csv")

for c in ["quantity", "unit_sale_price", "line_total"]:
    items[c] = pd.to_numeric(items[c], errors="coerce")

expected = items["quantity"] * items["unit_sale_price"]
mismatch = (items["line_total"] - expected).abs() > 0.01
print("بنود الإجمالي فيها لا يساوي الكمية × السعر:", mismatch.sum())

orphans = ~items["invoice_id"].isin(inv["id"])
print("بنود فاتورتها مش موجودة:", orphans.sum())

print("فواتير من غير أي بند:", (~inv["id"].isin(items["invoice_id"])).sum())
print(inv.columns.tolist())