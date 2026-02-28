from src.extract import extract_data
from src.transform import transform_data
from src.load import get_engine, load_dimensions, load_fact

def main():

    # ======================
    # EXTRACT
    # ======================
    df = extract_data("data/raw/candidates.csv")

    # ======================
    # TRANSFORM
    # ======================
    df = transform_data(df)

    # ======================
    # LOAD
    # ======================
    engine = get_engine()

    load_dimensions(df, engine)
    load_fact(df, engine)

    print("ETL PIPELINE COMPLETED SUCCESSFULLY")

if __name__ == "__main__":
    main()