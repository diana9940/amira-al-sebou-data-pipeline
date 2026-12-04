from pathlib import Path

for p in sorted(Path(".").glob("*.py")):
    print(p.name)