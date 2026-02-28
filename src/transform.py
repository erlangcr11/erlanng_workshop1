import pandas as pd

def transform_data(df):

    # Convertir tipos
    df["Application Date"] = pd.to_datetime(df["Application Date"], errors="coerce")
    df["YOE"] = pd.to_numeric(df["YOE"], errors="coerce")
    df["Code Challenge Score"] = pd.to_numeric(df["Code Challenge Score"], errors="coerce")
    df["Technical Interview Score"] = pd.to_numeric(df["Technical Interview Score"], errors="coerce")

    # Eliminar filas inválidas
    df = df.dropna(subset=["Application Date", "YOE"])

    # Regla de negocio (HIRED)
    df["contratado_flag"] = (
        (df["Code Challenge Score"] >= 7) &
        (df["Technical Interview Score"] >= 7)
    ).astype(int)

    # Atributos de fecha
    df["anio"] = df["Application Date"].dt.year
    df["mes"] = df["Application Date"].dt.month
    df["dia"] = df["Application Date"].dt.day

    print("Data transformed successfully")

    return df