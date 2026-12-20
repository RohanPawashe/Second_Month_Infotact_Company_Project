from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

REPO_DIR = "/workspaces/Second_Month_Infotact_Company_Project"

default_args = {
    "owner": "rohan",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="spatial_cannibalization_pipeline",
    description="Orchestrate PySpark spatial job, Snowflake staging/load, and dbt incremental mart",
    default_args=default_args,
    start_date=datetime(2026, 11, 18),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,
    tags=["spatial", "cannibalization", "spark", "snowflake", "dbt"],
) as dag:

    run_spark_spatial_job = BashOperator(
        task_id="run_spark_spatial_job",
        bash_command=f"cd {REPO_DIR} && python3 spark/jobs/spatial_cannibalization.py",
    )

    run_dbt_models = BashOperator(
        task_id="run_dbt_models",
        bash_command=(
            f"cd {REPO_DIR}/dbt && "
            "dbt run --select fct_spatial_cannibalization --profiles-dir /home/codespace/.dbt"
        ),
    )

    run_dbt_tests = BashOperator(
        task_id="run_dbt_tests",
        bash_command=(
            f"cd {REPO_DIR}/dbt && "
            "dbt test --select fct_spatial_cannibalization --profiles-dir /home/codespace/.dbt"
        ),
    )

    run_spark_spatial_job >> run_dbt_models >> run_dbt_tests
