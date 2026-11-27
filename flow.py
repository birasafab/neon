import os
import shutil
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv
from prefect import flow, task, get_run_logger

ROOT = Path(__file__).parent
DBT_DIR = ROOT / "rwanda_dbt"

# Load credentials from .env so every step below can read them
load_dotenv(ROOT / ".env")


def run_command(cmd, cwd, env=None):
    """Run a command, log its output, and raise an error if it fails."""
    logger = get_run_logger()
    result = subprocess.run(
        cmd, cwd=cwd, env=env, capture_output=True, text=True
    )
    if result.stdout:
        logger.info(result.stdout)
    if result.returncode != 0:
        raise RuntimeError(
            f"Command failed with code {result.returncode}:\n"
            f"{result.stderr[-2000:] or result.stdout[-2000:]}"
        )


@task(retries=2, retry_delay_seconds=30)
def ingest_population():
    run_command([sys.executable, "ingest.py"], cwd=ROOT)


@task(retries=2, retry_delay_seconds=30)
def ingest_gdp():
    run_command([sys.executable, "ingest_gdp.py"], cwd=ROOT)


@task(retries=1, retry_delay_seconds=30)
def dbt_build():
    # Find dbt inside the same virtual environment that runs this file
    dbt_exe = shutil.which("dbt", path=str(Path(sys.executable).parent))
    if dbt_exe is None:
        raise RuntimeError("dbt was not found in this virtual environment")
    env = {**os.environ, "DBT_PROFILES_DIR": str(DBT_DIR)}
    run_command([dbt_exe, "build"], cwd=DBT_DIR, env=env)


@flow(name="rwanda-pipeline", log_prints=True)
def rwanda_pipeline():
    ingest_population()
    ingest_gdp()
    dbt_build()
    print("Pipeline finished")


if __name__ == "__main__":
    rwanda_pipeline()