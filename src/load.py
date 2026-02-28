import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus

def get_engine():
    user = "root"
    password = quote_plus("Ec75838916@")
    host = "localhost"
    port = "3306"
    database = "etl_workshop"

    connection_string = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"

    engine = create_engine(connection_string)

    return engine


# =============================
# LOAD DIMENSIONS
# =============================

print("Starting dimension load...")
def load_dimensions(df: pd.DataFrame, engine):

    # ======================
    # DIM CANDIDATO
    # ======================
    dim_candidato = df[["First Name", "Last Name", "Email"]].drop_duplicates().reset_index(drop=True)
    dim_candidato["candidato_key"] = dim_candidato.index + 1
    dim_candidato = dim_candidato[["candidato_key", "First Name", "Last Name", "Email"]]
    dim_candidato.columns = ["candidato_key", "nombre", "apellido", "correo"]

    dim_candidato.to_sql("dim_candidato", engine, if_exists="replace", index=False)
    
    print("dim_candidato loaded")
    # ======================
    # DIM TECNOLOGIA
    # ======================
    dim_tecnologia = df[["Technology"]].drop_duplicates().reset_index(drop=True)
    dim_tecnologia["tecnologia_key"] = dim_tecnologia.index + 1
    dim_tecnologia = dim_tecnologia[["tecnologia_key", "Technology"]]
    dim_tecnologia.columns = ["tecnologia_key", "nombre_tecnologia"]

    dim_tecnologia.to_sql("dim_tecnologia", engine, if_exists="replace", index=False)
    print("dim_tecnologia loaded")
    # ======================
    # DIM SENIORIDAD
    # ======================
    dim_senioridad = df[["Seniority"]].drop_duplicates().reset_index(drop=True)
    dim_senioridad["senioridad_key"] = dim_senioridad.index + 1
    dim_senioridad = dim_senioridad[["senioridad_key", "Seniority"]]
    dim_senioridad.columns = ["senioridad_key", "nivel_senioridad"]

    dim_senioridad.to_sql("dim_senioridad", engine, if_exists="replace", index=False)
    print("dim_senioridad loaded")

    # ======================
    # DIM PAIS
    # ======================
    dim_pais = df[["Country"]].drop_duplicates().reset_index(drop=True)
    dim_pais["pais_key"] = dim_pais.index + 1
    dim_pais = dim_pais[["pais_key", "Country"]]
    dim_pais.columns = ["pais_key", "nombre_pais"]

    dim_pais.to_sql("dim_pais", engine, if_exists="replace", index=False)
    print("dim_pais loaded")
    # ======================
    # DIM FECHA
    # ======================
    dim_fecha = df[["Application Date", "anio", "mes", "dia"]].drop_duplicates().reset_index(drop=True)
    dim_fecha["fecha_key"] = dim_fecha.index + 1
    dim_fecha = dim_fecha[["fecha_key", "Application Date", "anio", "mes", "dia"]]
    dim_fecha.columns = ["fecha_key", "fecha_completa", "anio", "mes", "dia"]

    dim_fecha.to_sql("dim_fecha", engine, if_exists="replace", index=False)
    print("dim_fecha loaded")
    print("Dimensions loaded successfully")

# =============================
# LOAD FACT TABLE
# =============================

def load_fact(df: pd.DataFrame, engine):

    # Load dimension tables from DW
    dim_candidato = pd.read_sql("SELECT * FROM dim_candidato", engine)
    dim_tecnologia = pd.read_sql("SELECT * FROM dim_tecnologia", engine)
    dim_senioridad = pd.read_sql("SELECT * FROM dim_senioridad", engine)
    dim_pais = pd.read_sql("SELECT * FROM dim_pais", engine)
    dim_fecha = pd.read_sql("SELECT * FROM dim_fecha", engine)

    #  IMPORTANTE: Convertir fecha para que el merge funcione
    dim_fecha["fecha_completa"] = pd.to_datetime(dim_fecha["fecha_completa"])

    # Merge to obtain surrogate keys
    df = df.merge(dim_candidato,
                  left_on=["First Name", "Last Name", "Email"],
                  right_on=["nombre", "apellido", "correo"],
                  how="left")

    df = df.merge(dim_tecnologia,
                  left_on="Technology",
                  right_on="nombre_tecnologia",
                  how="left")

    df = df.merge(dim_senioridad,
                  left_on="Seniority",
                  right_on="nivel_senioridad",
                  how="left")

    df = df.merge(dim_pais,
                  left_on="Country",
                  right_on="nombre_pais",
                  how="left")

    df = df.merge(dim_fecha,
                  left_on="Application Date",
                  right_on="fecha_completa",
                  how="left")

    # Build Fact Table aligned with grain
    fact_df = df[[
        "candidato_key",
        "fecha_key",
        "tecnologia_key",
        "senioridad_key",
        "pais_key",
        "YOE",  
        "Code Challenge Score",
        "Technical Interview Score",
        "contratado_flag"
    ]]

    fact_df.columns = [
        "candidato_key",
        "fecha_key",
        "tecnologia_key",
        "senioridad_key",
        "pais_key",
        "anios_experiencia",
        "puntaje_codigo",
        "puntaje_entrevista",
        "contratado_flag"
    ]
    print("Fact rows to insert:", len(fact_df))

    fact_df.to_sql(
        "fact_aplicaciones",
        engine,
        if_exists="append",
        index=False
    )

    print("Fact table loaded successfully")