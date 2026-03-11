import pandas as pd
import os


def transform_yahoo_data():

    # -------------------------
    # Load Yahoo Raw Data
    # -------------------------
    yahoo_df = pd.read_csv("data/raw/yahoo_stock_data.csv")

    yahoo_df['Date'] = pd.to_datetime(yahoo_df['Date'], utc=True)
    yahoo_df['Date'] = yahoo_df['Date'].dt.tz_localize(None)
    yahoo_df['Date'] = yahoo_df['Date'].dt.date

    # -------------------------
    # Load Existing Dimensions
    # -------------------------
    dim_company = pd.read_csv("data/processed/dim_company.csv")
    dim_date = pd.read_csv("data/processed/dim_date.csv")

    dim_date['report_date'] = pd.to_datetime(dim_date['report_date']).dt.date

    # -------------------------
    # Merge to get company_id
    # -------------------------
    yahoo_df = yahoo_df.merge(
        dim_company,
        on="Company",
        how="left"
    )

    # -------------------------
    # Merge to get date_id
    # -------------------------
    yahoo_df = yahoo_df.merge(
        dim_date,
        left_on="Date",
        right_on="report_date",
        how="left"
    )

    # -------------------------
    # Create Stock Fact Table
    # -------------------------
    fact_stock = yahoo_df[[
        "company_id",
        "date_id",
        "Open",
        "High",
        "Low",
        "Close",
        "Volume"
    ]]

    # Remove rows where no matching date_id
    fact_stock = fact_stock.dropna(subset=["date_id"])

    os.makedirs("data/processed", exist_ok=True)

    fact_stock.to_csv("data/processed/fact_stock_prices.csv", index=False)

    print("\nStock Fact Table Created Successfully ✅")
    print(fact_stock.head())

    return fact_stock


if __name__ == "__main__":
    transform_yahoo_data()