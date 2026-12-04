import json
import requests
import pandas as pd
from cleaning import attributes_match

LIMIT = 217

RULES = """You compare two product names from an Arabic baby-gift shop.
Answer "same": true ONLY if both names are the same product written differently: spelling mistakes, singular/plural, extra spaces, or word order.
Answer "same": false if ANY of these differ: a number, a color, a size, or an extra item.

Examples:
"حقيبه سفر" vs "حقيبة سفر" -> {"same": true, "reason": "spelling variant"}
"اطباق" vs "طبق" -> {"same": true, "reason": "plural"}
"قميص ابيض" vs "قميص احمر" -> {"same": false, "reason": "color differs"}
"زجاجه 250" vs "زجاجه 500" -> {"same": false, "reason": "number differs"}

Reply with JSON only: {"same": true or false, "reason": "max 6 words"}
"""
pairs = pd.read_csv("manual_candidates.csv")
pairs = pairs[pairs["score"] >= 0.7].rename(
    columns={"manual_name": "name_a", "best_catalog_name": "name_b"}
)
rows = []

for i, r in pairs.iterrows():
    prompt = f'{RULES}\nName A: {r["name_a"]}\nName B: {r["name_b"]}'
    resp = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "qwen2.5:3b",
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0},
        },
        timeout=300,
    )
    try:
        out = json.loads(resp.json()["response"])
        same, reason = out.get("same"), out.get("reason")
    except Exception:
        same, reason = None, "bad model output"
    if same and not attributes_match(r["name_a"], r["name_b"]):
        same, reason = False, "rule: numbers/colors/sizes differ"
    rows.append((r["name_a"], r["name_b"], r["score"], same, reason))
    print(i + 1, "done")

pd.DataFrame(
    rows, columns=["name_a", "name_b", "score", "same", "reason"]
).to_csv("manual_decisions.csv", index=False, encoding="utf-8-sig")