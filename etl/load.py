from google.cloud import bigquery
import pandas as pd


def load_to_bigquery():

    # Create BigQuery client
    client = bigquery.Client()

    project_id = "financial-reporting-dw"
    dataset_id = "financial_dw"

    # Tables to upload
    tables = {
        "dim_company": "data/processed/dim_company.csv",
        "dim_date": "data/processed/dim_date.csv",
        "dim_metric": "data/processed/dim_metric.csv",
        "fact_financials": "data/processed/fact_financials.csv",
        "fact_stock_prices": "data/processed/fact_stock_prices.csv"   # ⭐ added
    }

    for table_name, file_path in tables.items():

        table_id = f"{project_id}.{dataset_id}.{table_name}"

        df = pd.read_csv(file_path)

        job_config = bigquery.LoadJobConfig(
            write_disposition="WRITE_TRUNCATE"
        )

        job = client.load_table_from_dataframe(
            df,
            table_id,
            job_config=job_config
        )

        job.result()

        print(f"{table_name} loaded successfully ✅")


if __name__ == "__main__":
    load_to_bigquery()