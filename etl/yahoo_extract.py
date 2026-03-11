import yfinance as yf
import pandas as pd
import os


def extract_yahoo_data():

    # Companies to extract
    tickers = ["AAPL", "MSFT", "GOOGL", "AMZN"]

    all_data = []

    for ticker in tickers:

        stock = yf.Ticker(ticker)

        # Get last 5 years of stock data
        df = stock.history(period="5y")

        df.reset_index(inplace=True)

        df = df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]

        df['Company'] = ticker

        all_data.append(df)

        print(f"{ticker} data extracted ✅")

    # Combine all companies
    final_df = pd.concat(all_data, ignore_index=True)

    # -------------------------
    # Save to raw folder
    # -------------------------
    os.makedirs("data/raw", exist_ok=True)

    final_df.to_csv("data/raw/yahoo_stock_data.csv", index=False)

    print("\nAll Yahoo Data Extracted Successfully ✅")
    print("Yahoo data saved to data/raw/yahoo_stock_data.csv ✅")

    print("\nSample Data:")
    print(final_df.head())

    return final_df


if __name__ == "__main__":
    extract_yahoo_data()