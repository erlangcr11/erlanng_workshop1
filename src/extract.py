import pandas as pd

def extract_data(path: str):

    # Ajusta el separador si es necesario
    df = pd.read_csv(path, sep=";")

    print("Data extracted successfully")
    print(f"Rows: {df.shape[0]}")
    print(f"Columns: {df.shape[1]}")
    print("Column names:")
    print(df.columns)

    return df
