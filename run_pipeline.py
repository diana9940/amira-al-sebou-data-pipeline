"""Run the whole cleaning pipeline in order.

    py run_pipeline.py              full run (needs PostgreSQL and Ollama, about 30 minutes)
    py run_pipeline.py --skip-llm   reuse the existing LLM decision files (fast)
"""
import subprocess
import sys
import time

import requests
import os

os.makedirs("outputs", exist_ok=True)

# (title, script, uses the local LLM)
STEPS = [
    ("Export tables from PostgreSQL", "export_tables.py", False),
    ("Find candidate product-name pairs", "find_candidates.py", False),
    ("Local LLM judges the pairs", "llm_judge.py", True),
    ("Build unification groups", "build_mapping.py", False),
    ("Apply unification to products", "apply_mapping.py", False),
    ("Find the closest catalogue product for items without product_id", "find_manual_matches.py", False),
    ("Local LLM judges those names", "llm_judge_manual.py", True),
    ("Classify invoice items", "apply_manual.py", False),
    ("Build the data quality report", "build_report.py", False),
]

skip_llm = "--skip-llm" in sys.argv

if not skip_llm:
    try:
        requests.get("http://localhost:11434", timeout=3)
    except requests.RequestException:
        sys.exit("Ollama is not reachable on localhost:11434. Start Ollama, or run with --skip-llm to reuse existing decisions.")

started = time.time()
for i, (title, script, uses_llm) in enumerate(STEPS, 1):
    if uses_llm and skip_llm:
        print(f"\n[{i}/{len(STEPS)}] {title} ({script}) SKIPPED: reusing the existing decisions file")
        continue
    print(f"\n[{i}/{len(STEPS)}] {title} ({script})")
    step_start = time.time()
    result = subprocess.run([sys.executable, "-m", "pipeline." + script.removesuffix(".py")])
    if result.returncode != 0:
        sys.exit(f"Step {i} failed: {script}. The pipeline stopped.")
    print(f"Done in {time.time() - step_start:.0f} s")

print(f"\nPipeline finished in {(time.time() - started) / 60:.1f} min. Start the dashboard with: py -m streamlit run app.py")