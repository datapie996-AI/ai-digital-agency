import sqlite3
from pathlib import Path

conn = sqlite3.connect(Path('data/business_repository.sqlite3'))
rows = conn.execute('SELECT business_id, business_name, status FROM businesses ORDER BY created_at DESC LIMIT 10').fetchall()
print(rows)
conn.close()
