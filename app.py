import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from cleaning import normalize

st.set_page_config(page_title="Amira Al Sebou", page_icon="🍼", layout="wide")

TEAL, VIOLET, AMBER, ROSE, GREEN = "#2DD4BF", "#818CF8", "#FBBF24", "#FB7185", "#34D399"
px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = [TEAL, VIOLET, AMBER, ROSE, "#38BDF8", "#A3E635"]
SCALE = [[0, "#1E3A5F"], [1, TEAL]]
STATUS = {"PAID": GREEN, "PARTIAL": AMBER, "UNPAID": ROSE}

st.markdown(
    """<style>
@keyframes up{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
.stApp{background:radial-gradient(circle at 12% 0%,#13244a 0%,#0B1220 48%)}
.hero{padding:18px 24px;border-radius:18px;background:linear-gradient(120deg,#0f766e,#4338ca);animation:up .6s ease both;margin-bottom:14px}
.hero h1{margin:0;font-size:1.9rem;color:#fff}.hero p{margin:4px 0 0;color:#cbd5e1}
.kpi{background:linear-gradient(135deg,#16233f,#0f1a30);border:1px solid #243556;border-radius:16px;padding:14px 18px;animation:up .7s ease both;transition:transform .2s,border-color .2s,box-shadow .2s}
.kpi:hover{transform:translateY(-4px);border-color:#2DD4BF;box-shadow:0 8px 24px rgba(45,212,191,.15)}
.kpi b{display:block;color:#94A3B8;font-size:.8rem;font-weight:500}
.kpi span{display:block;color:#F1F5F9;font-size:1.75rem;font-weight:700}
.kpi i{color:#64748B;font-size:.72rem;font-style:normal}
button[data-baseweb=tab]{font-size:1rem}
</style>""",
    unsafe_allow_html=True,
)


def kpi(col, label, value, note=""):
    col.markdown(f'<div class="kpi"><b>{label}</b><span>{value}</span><i>{note}&nbsp;</i></div>', unsafe_allow_html=True)


def show(fig, h=340):
    fig.update_layout(height=h, margin=dict(l=8, r=8, t=46, b=8), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", title_font_size=15, legend_title_text="", transition={"duration": 400})
    st.plotly_chart(fig, width="stretch")


def pct(a, b):
    return a / b if b else 0.0


@st.cache_data(show_spinner=False)
def load():
    inv = pd.read_csv("exported_tables/invoices.csv")
    for c in ["total", "paid_amount", "remaining_amount"]:
        inv[c] = pd.to_numeric(inv[c], errors="coerce")
    inv["created_at"] = pd.to_datetime(inv["created_at"], errors="coerce", utc=True)
    inv["day"] = inv["created_at"].dt.date
    inv["week"] = inv["created_at"].dt.tz_localize(None).dt.to_period("W").dt.start_time
    reps = pd.read_csv("exported_tables/sales_people.csv")[["id", "name"]]
    reps.columns = ["sales_person_id", "rep"]
    inv = inv.merge(reps, on="sales_person_id", how="left")
    inv["rep"] = inv["rep"].fillna("Unassigned")

    prods = pd.read_csv("products_clean.csv")
    for c in ["sale_price", "cost_price"]:
        prods[c] = pd.to_numeric(prods[c], errors="coerce")
    items = pd.read_csv("invoice_items_clean.csv")
    for c in ["quantity", "unit_cost_price", "unit_sale_price", "line_total"]:
        items[c] = pd.to_numeric(items[c], errors="coerce")
    names = prods[["id", "canonical_name"]].rename(columns={"id": "product_id"})
    items = items.merge(names, on="product_id", how="left")
    items["product"] = items["canonical_name"].fillna(items["product_name"])

    money = {t: pd.read_csv(f"exported_tables/{t}.csv") for t in ["payments", "expenses", "treasury_additions", "partner_transactions"]}
    for d in money.values():
        d["amount"] = pd.to_numeric(d["amount"], errors="coerce")

    cus = pd.read_csv("exported_tables/customers.csv")
    cus["name_norm"] = cus["name"].fillna("").apply(normalize)
    ph = cus["phone"].fillna("").astype(str).str.replace(r"\D", "", regex=True)
    ph = ph[ph != ""].value_counts()
    cstat = {"customers": len(cus), "names": int(cus["name_norm"].nunique()), "shared_phones": int((ph > 1).sum())}

    path = "data_quality_report.csv"
    report = pd.read_csv(path, dtype=str) if os.path.exists(path) else pd.DataFrame()
    return inv, prods, items, money, cstat, report


inv, prods, items, money, cstat, report = load()
pay, exp, add, par = (money[k] for k in ["payments", "expenses", "treasury_additions", "partner_transactions"])

st.markdown('<div class="hero"><h1>🍼 Amira Al Sebou</h1><p>Sales, profitability, customers and cash. Data from PostgreSQL, cleaned with a local LLM.</p></div>', unsafe_allow_html=True)

base = inv[inv["status"] != "CANCELLED"]
with st.sidebar:
    st.markdown("### Filters")
    d0, d1 = base["day"].min(), base["day"].max()
    rng = st.date_input("Invoice date", (d0, d1), min_value=d0, max_value=d1)
    a, b = (rng[0], rng[1]) if isinstance(rng, (tuple, list)) and len(rng) == 2 else (d0, d1)
    all_reps = sorted(base["rep"].unique())
    reps_sel = st.multiselect("Sales rep", all_reps, default=all_reps)
    all_st = sorted(base["payment_status"].dropna().unique())
    st_sel = st.multiselect("Payment status", all_st, default=all_st)
    st.caption("Cancelled invoices are always excluded. Treasury and data-quality figures ignore these filters.")

f = base[base["day"].between(a, b) & base["rep"].isin(reps_sel) & base["payment_status"].isin(st_sel)].copy()
if f.empty:
    st.warning("No invoices match the current filters.")
    st.stop()

total, n = f["total"].sum(), len(f)
t_sales, t_prod, t_cust, t_cash, t_dq = st.tabs(["📈 Sales", "🛍️ Products & profit", "👥 Customers", "💰 Collections & treasury", "🧪 Data quality"])

# ---------------- Sales ----------------
with t_sales:
    c = st.columns(4)
    kpi(c[0], "Invoices", f"{n:,}", "non-cancelled")
    kpi(c[1], "Total sales", f"{total:,.0f}")
    kpi(c[2], "Average invoice", f"{f['total'].mean():,.0f}")
    kpi(c[3], "Median invoice", f"{f['total'].median():,.0f}", "less affected by big orders")

    left, right = st.columns(2)
    wk = f.groupby("week", as_index=False)["total"].sum()
    fig = px.bar(wk, x="week", y="total", color="total", color_continuous_scale=SCALE,
                 title="Weekly sales", labels={"week": "Week starting", "total": "Sales"})
    fig.update_coloraxes(showscale=False)
    fig.update_xaxes(tickformat="%d %b")
    with left:
        show(fig)
    daily = f.groupby("day")["total"].sum().sort_index().cumsum().reset_index()
    with right:
        show(px.area(daily, x="day", y="total", title="Cumulative sales", labels={"day": "", "total": "Cumulative sales"}))

    weeks = sorted(f["week"].dropna().unique())
    rep_names = sorted(f["rep"].unique())
    cum, rows = dict.fromkeys(rep_names, 0.0), []
    for w in weeks:
        s = f[f["week"] == w].groupby("rep")["total"].sum()
        for rn in rep_names:
            cum[rn] += float(s.get(rn, 0))
            rows.append((pd.Timestamp(w).strftime("%d %b"), rn, cum[rn]))
    race = pd.DataFrame(rows, columns=["Week", "Rep", "Cumulative sales"])
    fig = px.bar(race, x="Cumulative sales", y="Rep", orientation="h", color="Rep", animation_frame="Week",
                 range_x=[0, race["Cumulative sales"].max() * 1.1 + 1], title="Sales by rep, week by week (press play)")
    fig.update_layout(showlegend=False, yaxis={"categoryorder": "total ascending"})
    show(fig, 360)

    q1, q3 = f["total"].quantile([0.25, 0.75])
    upper = q3 + 1.5 * (q3 - q1)
    big = f[f["total"] > upper]
    st.info(f"{len(big)} invoices ({pct(len(big), n):.1%}) are above {upper:,.0f} and make up {pct(big['total'].sum(), total):.1%} of sales. "
            "Averages are pulled up by these large orders, so read the median next to the mean.")
    st.caption("Invoices span about 6 weeks, so the first and last weeks are partial.")

# ---------------- Products & profit ----------------
with t_prod:
    it = items[items["invoice_id"].isin(f["id"])]
    costed = it[it["unit_cost_price"].fillna(0) > 0].copy()
    costed["profit"] = costed["line_total"] - costed["quantity"] * costed["unit_cost_price"]
    rev, prof, all_rev = costed["line_total"].sum(), costed["profit"].sum(), it["line_total"].sum()
    c = st.columns(4)
    kpi(c[0], "Margin (items with a cost)", f"{pct(prof, rev):.1%}", "before invoice discounts and shipping")
    kpi(c[1], "Sales covered by a cost", f"{pct(rev, all_rev):.1%}")
    kpi(c[2], "Items with cost above price", int((costed["unit_cost_price"] > costed["unit_sale_price"]).sum()))
    kpi(c[3], "Sales without product_id", f"{pct(it.loc[it['product_id'].isna(), 'line_total'].sum(), all_rev):.1%}", "not in the catalogue charts")

    linked = it[it["product_id"].notna()]
    top = linked.groupby("product")["line_total"].sum().nlargest(10).sort_values().reset_index()
    top["label"] = top["product"].str.slice(0, 32)
    allm = costed.groupby("product").agg(revenue=("line_total", "sum"), profit=("profit", "sum"))
    allm["margin"] = allm["profit"] / allm["revenue"] * 100
    pm = allm[allm["revenue"] >= 1000].reset_index()
    best = pm.nlargest(10, "margin").sort_values("margin")
    worst = pm.nsmallest(10, "margin").sort_values("margin", ascending=False)
    for d in (best, worst):
        d["label"] = d["product"].str.slice(0, 32)

    left, right = st.columns(2)
    with left:
        show(px.bar(top, x="line_total", y="label", orientation="h", color="line_total", color_continuous_scale=SCALE,
                    hover_name="product", labels={"line_total": "Revenue", "label": ""},
                    title="Top 10 catalogue products by revenue").update_coloraxes(showscale=False), 380)
    with right:
        show(px.bar(best, x="margin", y="label", orientation="h", color="margin", color_continuous_scale=SCALE,
                    hover_name="product", labels={"margin": "Margin %", "label": ""},
                    title="Best margins (revenue 1,000 or more)").update_coloraxes(showscale=False), 380)
    left, right = st.columns(2)
    with left:
        show(px.bar(worst, x="margin", y="label", orientation="h", hover_name="product", labels={"margin": "Margin %", "label": ""},
                    title="Weakest margins (revenue 1,000 or more)", color_discrete_sequence=[ROSE]), 380)
    with right:
        cut = allm["revenue"].quantile(0.9) if len(allm) else 0
        weak = allm[(allm["revenue"] >= cut) & (allm["margin"] < 20)].sort_values("revenue", ascending=False).reset_index().head(10)
        st.markdown("**High revenue, margin under 20%** (price review candidates)")
        weak = weak.assign(product=weak["product"].str.slice(0, 40))[["product", "revenue", "margin"]].round(1)
        weak.columns = ["Product", "Revenue", "Margin %"]
        st.dataframe(weak, width="stretch", hide_index=True)
    st.caption("Margins use only items that have a cost (a minority of sales value), so they describe part of the shop, not all of it.")

    st.markdown("#### Product explorer")
    pick = st.selectbox("Choose a product", linked.groupby("product")["line_total"].sum().nlargest(40).index.tolist())
    one = linked[linked["product"] == pick]
    oc = one[one["unit_cost_price"].fillna(0) > 0]
    m = pct(oc["line_total"].sum() - (oc["quantity"] * oc["unit_cost_price"]).sum(), oc["line_total"].sum())
    e = st.columns(3)
    kpi(e[0], "Revenue", f"{one['line_total'].sum():,.0f}")
    kpi(e[1], "Units sold", f"{one['quantity'].sum():,.0f}")
    kpi(e[2], "Margin", f"{m:.1%}" if len(oc) else "n/a", "needs a recorded cost")

# ---------------- Customers ----------------
with t_cust:
    cust = f.groupby("customer_id").agg(invoices=("id", "count"), spend=("total", "sum")).reset_index()
    spend_cut = cust["spend"].quantile(0.9)
    cust["Segment"] = "One-time"
    cust.loc[cust["invoices"] > 1, "Segment"] = "Repeat"
    cust.loc[cust["spend"] >= spend_cut, "Segment"] = "Top spenders"
    n_rep = int((cust["invoices"] > 1).sum())
    c = st.columns(4)
    kpi(c[0], "Customers who bought", f"{len(cust):,}")
    kpi(c[1], "Bought more than once", n_rep)
    kpi(c[2], "Repeat share", f"{pct(n_rep, len(cust)):.1%}")
    kpi(c[3], "Top 10 customers' share", f"{pct(cust['spend'].nlargest(10).sum(), total):.1%}", "of sales")

    freq = cust["invoices"].clip(upper=4).value_counts().sort_index().reset_index()
    freq.columns = ["Invoices", "Customers"]
    freq["Invoices"] = freq["Invoices"].astype(str).replace({"4": "4+"})
    seg = cust.groupby("Segment").agg(Customers=("customer_id", "count"), Sales=("spend", "sum")).reset_index()
    seg["Share of sales %"] = (seg["Sales"] / seg["Sales"].sum() * 100).round(1)
    t10 = cust.nlargest(10, "spend").sort_values("spend")
    t10["Customer"] = "Customer #" + t10["customer_id"].astype(int).astype(str)

    left, right = st.columns(2)
    with left:
        fig = px.bar(freq, x="Invoices", y="Customers", title="Customers by number of invoices")
        fig.update_xaxes(type="category")
        show(fig)
    with right:
        show(px.bar(seg, x="Segment", y="Share of sales %", color="Segment", hover_data=["Customers"], title="Share of sales by segment"))
    show(px.bar(t10, x="spend", y="Customer", orientation="h", color="spend", color_continuous_scale=SCALE,
                labels={"spend": "Purchases"}, title="Top 10 customers by purchases").update_coloraxes(showscale=False), 360)
    st.info(f"A customer's name does not identify them: {cstat['customers']} customers share only {cstat['names']} distinct names, and "
            f"{cstat['shared_phones']} phone numbers are shared by several customers. The analysis therefore uses customer IDs. "
            "With about 6 weeks of data this is a simple segmentation, not a retention study.")

# ---------------- Collections & treasury ----------------
with t_cash:
    paid, rem = f["paid_amount"].sum(), f["remaining_amount"].sum()
    c = st.columns(3)
    kpi(c[0], "Collected", f"{paid:,.0f}")
    kpi(c[1], "Outstanding", f"{rem:,.0f}")
    kpi(c[2], "Collection rate", f"{pct(paid, total):.0%}")

    left, mid, right = st.columns(3)
    with left:
        g = go.Figure(go.Indicator(mode="gauge+number", value=pct(paid, total) * 100, number={"suffix": "%"},
                                   title={"text": "Collection rate"},
                                   gauge={"axis": {"range": [0, 100]}, "bar": {"color": TEAL}}))
        show(g)
    with mid:
        stt = f["payment_status"].value_counts().reset_index()
        stt.columns = ["Status", "Invoices"]
        show(px.bar(stt, x="Status", y="Invoices", color="Status", color_discrete_map=STATUS, title="Payment status"))
    with right:
        meth = pay[pay["invoice_id"].isin(f["id"])].groupby("method")["amount"].sum().reset_index()
        show(px.pie(meth, names="method", values="amount", hole=0.55, title="Payments by method"))

    st.markdown("#### Collection follow-up list")
    owed = f[f["remaining_amount"] > 0].sort_values("remaining_amount", ascending=False)
    if len(owed):
        half = int((owed["remaining_amount"].cumsum() <= owed["remaining_amount"].sum() * 0.5).sum()) + 1
        st.info(f"{len(owed)} invoices have a balance of {owed['remaining_amount'].sum():,.0f}. Following up the largest {half} covers half of it. "
                "Only one open invoice has a due date, so the list is ordered by amount, and age is measured from the invoice date.")
        tbl = pd.DataFrame({"Invoice": owed["number"], "Remaining": owed["remaining_amount"], "Total": owed["total"],
                            "Age (days)": (pd.Timestamp.now(tz="UTC") - owed["created_at"]).dt.days, "Status": owed["payment_status"]}).head(15)
        st.dataframe(tbl, width="stretch", hide_index=True,
                     column_config={"Remaining": st.column_config.ProgressColumn("Remaining", format="%d", min_value=0, max_value=float(tbl["Remaining"].max()))})
    else:
        st.success("No open balances for the current filters.")

    st.markdown("#### Treasury (all dates, not filtered)")
    huge = add["amount"] >= 1_000_000
    pay_s, exp_s, par_s = pay["amount"].sum(), exp["amount"].sum(), par["amount"].sum()
    add_n, add_big = add.loc[~huge, "amount"].sum(), add.loc[huge, "amount"].sum()
    bal_all = pay_s + add_n + add_big - exp_s - par_s
    left, right = st.columns([1, 2])
    with left:
        kpi(st, "Balance with all additions", f"{bal_all:,.0f}")
        kpi(st, "Balance without the 1,000,000 entries", f"{bal_all - add_big:,.0f}")
    with right:
        wf = go.Figure(go.Waterfall(
            x=["Payments", "Additions", "1,000,000 entries", "Expenses", "Partner withdrawals", "Balance"],
            measure=["relative"] * 5 + ["total"], y=[pay_s, add_n, add_big, -exp_s, -par_s, bal_all],
            increasing={"marker": {"color": GREEN}}, decreasing={"marker": {"color": ROSE}}, totals={"marker": {"color": VIOLET}}))
        show(wf, 340)
    st.caption(f"{int(huge.sum())} treasury additions are exactly 1,000,000 or more each (cash, same user, no branch); their meaning is unconfirmed. "
               "Balance = payments + additions - expenses - partner withdrawals, which is an assumption about what the tables mean.")

# ---------------- Data quality ----------------
with t_dq:
    c = st.columns(4)
    kpi(c[0], "Product names unified", int((prods["name_norm"] != prods["canonical_name"]).sum()), "by rules + local LLM")
    kpi(c[1], "Items without product_id", int(items["product_id"].isna().sum()))
    kpi(c[2], "Catalogue product priced at 0", int((prods["sale_price"].fillna(0) <= 0).sum()))
    kpi(c[3], "Cancelled invoices", int((inv["status"] == "CANCELLED").sum()))
    st.info("Cleaning used fixed rules plus a local LLM (qwen2.5:3b via Ollama) running on this machine. No data left the machine, "
            "and the original columns were never changed: every fix lives in a new column.")
    issues = pd.DataFrame({
        "Issue": ["Product names unified", "Items without product_id", "Items pending price review",
                  "Products with cost above price", "Products priced at 0", "Cancelled invoices"],
        "Count": [int((prods["name_norm"] != prods["canonical_name"]).sum()), int(items["product_id"].isna().sum()),
                  int((items["price_review_status"] == "pending").sum()), int((prods["cost_price"] > prods["sale_price"]).sum()),
                  int((prods["sale_price"].fillna(0) <= 0).sum()), int((inv["status"] == "CANCELLED").sum())],
    }).sort_values("Count")
    show(px.bar(issues, x="Count", y="Issue", orientation="h", color="Count", color_continuous_scale=SCALE,
                title="What the checks found (counts)").update_coloraxes(showscale=False), 330)
    