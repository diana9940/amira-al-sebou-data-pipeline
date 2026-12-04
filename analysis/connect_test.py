import psycopg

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
print("عدد الجداول:", len(tables))