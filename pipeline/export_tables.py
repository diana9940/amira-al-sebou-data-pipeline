import psycopg
from pathlib import Path

out = Path("exported_tables")
out.mkdir(exist_ok=True)

conn = psycopg.connect(
    host="localhost",
    dbname="amira",
    user="postgres",
    
)
cur = conn.cursor()
cur.execute(
    "SELECT table_name FROM information_schema.tables "
    "WHERE table_schema = 'public' ORDER BY table_name"
)
tables = [row[0] for row in cur.fetchall()]

for t in tables:
    with open(out / f"{t}.csv", "wb") as f:
        f.write(b"\xef\xbb\xbf")
        with cur.copy(f'COPY "{t}" TO STDOUT WITH (FORMAT CSV, HEADER)') as copy:
            for chunk in copy:
                f.write(chunk)
    print("saved", t)