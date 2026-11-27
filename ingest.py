import os
import requests
import psycopg
from dotenv import load_dotenv

load_dotenv()

URL = "https://api.worldbank.org/v2/country/RWA/indicator/SP.POP.TOTL"
resp = requests.get(URL, params={"format": "json", "per_page": 200}, timeout=30)
resp.raise_for_status()
rows = resp.json()[1]  # index 0 is metadata, index 1 is the data

conn = psycopg.connect(
    host=os.environ["PERSONAL_NEON_HOST"],
    dbname=os.environ["PERSONAL_NEON_DB"],
    user=os.environ["PERSONAL_NEON_USER"],
    password=os.environ["PERSONAL_NEON_PASSWORD"],
    sslmode="require",
)

with conn:
    with conn.cursor() as cur:
        cur.execute("create schema if not exists raw")
        cur.execute("""
            create table if not exists raw.wb_population (
                country_code text,
                year int,
                value bigint,
                loaded_at timestamptz default now(),
                primary key (country_code, year)
            )
        """)
        for r in rows:
            cur.execute("""
                insert into raw.wb_population (country_code, year, value)
                values (%s, %s, %s)
                on conflict (country_code, year)
                do update set value = excluded.value, loaded_at = now()
            """, (r["countryiso3code"], int(r["date"]), r["value"]))

        cur.execute("select count(*), min(year), max(year) from raw.wb_population")
        print("Rows in table, first year, last year:", cur.fetchone())

conn.close()
print("Load complete")