import pandas as pd

def extract_kaggle_data():
    file_path = "data/raw/Financial Statements.csv"

    df = pd.read_csv(file_path)
    df.columns = df.columns.str.strip()

    print("Data Extracted Successfully ✅")
    print(df.head())

    return df


if __name__ == "__main__":
    extract_kaggle_data()