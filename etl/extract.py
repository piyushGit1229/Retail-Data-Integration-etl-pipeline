from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def extract_data(data_dir: Path = DATA_DIR):
    data_dir = Path(data_dir)

    features_df = pd.read_csv(data_dir / "Features_dataset.csv")
    sales_df = pd.read_csv(data_dir / "sales_dataset.csv")
    store_df = pd.read_csv(data_dir / "stores_dataset.csv")

    print("Features Dataset")
    print(features_df.head())
    print(features_df.dtypes)

    print("Sales Dataset")
    print(sales_df.head())
    print(sales_df.dtypes)

    print("Store Dataset")
    print(store_df.head())
    print(store_df.dtypes)

    return features_df, sales_df, store_df
