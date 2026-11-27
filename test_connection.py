import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

conn = psycopg.connect(
    host=os.environ["PERSONAL_NEON_HOST"],
    dbname=os.environ["PERSONAL_NEON_DB"],
    user=os.environ["PERSONAL_NEON_USER"],
    password=os.environ["PERSONAL_NEON_PASSWORD"],
    sslmode="require",
)

with conn.cursor() as cur:
    cur.execute("select current_database(), current_user, version()")
    print(cur.fetchone())

conn.close()
print("Connection OK")