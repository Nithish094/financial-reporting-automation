import pandas as pd
import os
from extract import extract_kaggle_data


def transform_data():

    # -------------------------
    # Extract Kaggle Data
    # -------------------------
    df = extract_kaggle_data()

    # -------------------------
    # Create report_date (Year-end)
    # -------------------------
    df['report_date'] = pd.to_datetime(df['Year'].astype(str) + "-12-31")

    # -------------------------
    # Create dim_company
    # -------------------------
    dim_company = df[['Company', 'Category']].drop_duplicates().reset_index(drop=True)
    dim_company['company_id'] = dim_company.index + 1

    # -------------------------
    # Create FULL Calendar dim_date
    # -------------------------
    start_date = "2018-01-01"
    end_date = "2024-12-31"

    date_range = pd.date_range(start=start_date, end=end_date)

    dim_date = pd.DataFrame({
        "report_date": date_range
    })

    dim_date["date_id"] = dim_date.index + 1
    dim_date["year"] = dim_date["report_date"].dt.year
    dim_date["month"] = dim_date["report_date"].dt.month
    dim_date["quarter"] = dim_date["report_date"].dt.quarter
    dim_date["day"] = dim_date["report_date"].dt.day

    # -------------------------
    # Create dim_metric
    # -------------------------
    exclude_cols = ['Company', 'Category', 'Year', 'report_date']
    metric_columns = [col for col in df.columns if col not in exclude_cols]

    dim_metric = pd.DataFrame({
        'metric_name': metric_columns
    })
    dim_metric['metric_id'] = dim_metric.index + 1

    # -------------------------
    # Create fact_financials
    # -------------------------
    df_merged = df.merge(dim_company, on=['Company', 'Category'])
    df_merged = df_merged.merge(dim_date, on='report_date')

    fact_financials = df_merged.melt(
        id_vars=['company_id', 'date_id'],
        value_vars=metric_columns,
        var_name='metric_name',
        value_name='metric_value'
    )

    fact_financials = fact_financials.merge(dim_metric, on='metric_name')
    fact_financials = fact_financials[['company_id', 'date_id', 'metric_id', 'metric_value']]

    # -------------------------
    # Save Processed Files
    # -------------------------
    os.makedirs("data/processed", exist_ok=True)

    dim_company.to_csv("data/processed/dim_company.csv", index=False)
    dim_date.to_csv("data/processed/dim_date.csv", index=False)
    dim_metric.to_csv("data/processed/dim_metric.csv", index=False)
    fact_financials.to_csv("data/processed/fact_financials.csv", index=False)

    print("\nDimension: Company ✅")
    print(dim_company.head())

    print("\nDimension: Date (Full Calendar) ✅")
    print(dim_date.head())
    print(f"\nTotal Dates: {len(dim_date)}")

    print("\nDimension: Metric ✅")
    print(dim_metric.head())

    print("\nFact Table (Financials) ✅")
    print(fact_financials.head())
    print(f"\nTotal Financial Fact Rows: {len(fact_financials)}")

    print("\nFiles saved to data/processed ✅")

    return dim_company, dim_date, dim_metric, fact_financials


if __name__ == "__main__":
    transform_data()