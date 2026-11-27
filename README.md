# Rwanda Public Data Pipeline

A small, end-to-end data engineering project that loads public economic data for Rwanda into a Postgres warehouse (Neon) and models it with dbt.

## Architecture

```mermaid
flowchart LR
    A["World Bank API"] --> B["Python ingestion scripts"]
    B --> C["Neon Postgres: raw schema"]
    C --> D["dbt staging models"]
    D --> E["dbt mart: fct_country_economy"]
```

| Layer | Schema | What lives there |
|---|---|---|
| Raw | `raw` | Source data as loaded, with a `loaded_at` timestamp |
| Staging | `staging` | Cleaned, renamed, filtered models (`stg_population`, `stg_gdp`) |
| Marts | `marts` | Analysis-ready tables (`fct_country_economy`) |

## Data

- **Source:** World Bank Open Data API (CC BY 4.0), country = Rwanda
- **Indicators:** total population (`SP.POP.TOTL`) and GDP in current US$ (`NY.GDP.MKTP.CD`)
- **Output:** `marts.fct_country_economy`, with population, GDP and GDP per capita by year

## Project structure

```
.
├── ingest.py             # loads population into raw.wb_population
├── ingest_gdp.py         # loads GDP into raw.wb_gdp
├── flow.py               # Prefect flow: ingest population, ingest GDP, dbt build
├── test_connection.py    # checks the database connection
├── .env.example          # names of the required environment variables
└── rwanda_dbt/           # dbt project
    ├── profiles.yml      # reads credentials from environment variables
    ├── macros/           # generate_schema_name override
    └── models/
        ├── staging/
        └── marts/
```

## Design decisions

- **Idempotent loads.** Ingestion uses `insert ... on conflict do update`, so re-running a script never creates duplicates.
- **Secrets stay out of git.** Credentials live in a local `.env` file (git-ignored). `profiles.yml` contains only environment variable names.
- **Project-local dbt profile.** dbt runs with the `profiles.yml` in this repo rather than a global one, so the project is self-contained.
- **Clean schema names.** A `generate_schema_name` macro puts marts in `marts` rather than dbt's default `staging_marts`.
- **Tests on every model.** `not_null` and `unique` checks run with `dbt build`.

## Setup

1. Clone the repo and create a virtual environment:
   ```powershell
   git clone https://github.com/<your-username>/neon.git
   cd neon
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install requests "psycopg[binary]" python-dotenv dbt-postgres
   ```
2. Create a free [Neon](https://neon.tech) project, copy `.env.example` to `.env`, and fill in your connection details.
3. Load the raw data:
   ```powershell
   python ingest.py
   python ingest_gdp.py
   ```
4. Load the variables into your terminal and build the models (dbt does not read `.env` by itself):
   ```powershell
   cd rwanda_dbt
   Get-Content ..\.env | ForEach-Object {
     if ($_ -match '^\s*([^#=\s]+)\s*=\s*(.*)$') {
       [Environment]::SetEnvironmentVariable($matches[1], $matches[2].Trim('"'), 'Process')
     }
   }
   dbt build --profiles-dir .
   ```
5. Or run the whole pipeline with one command (from the repo root, venv active):
   ```powershell
   pip install prefect
   python flow.py
   ```

## Roadmap

- [ ] Add a second domain of data (for example health or supply deliveries)
- [ ] Dashboard in Metabase
- [x] Orchestration with Prefect (ingestion then `dbt build`, with retries)
- [ ] Schedule the flow to run automatically
- [ ] CI with GitHub Actions