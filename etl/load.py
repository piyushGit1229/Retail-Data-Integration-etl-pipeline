import os

from sqlalchemy import create_engine
from sqlalchemy.engine import URL


def load_data(fact_sales, dim_store, dim_date, dim_feature):
    database_url = os.getenv("DATABASE_URL")

    if database_url:
        engine = create_engine(database_url)
    else:
        db_user = os.getenv("DB_USER", "postgres")
        db_pass = os.getenv("DB_PASSWORD", "your_password")
        db_host = os.getenv("DB_HOST", "localhost")
        db_port = int(os.getenv("DB_PORT", "5432"))
        db_name = os.getenv("DB_NAME", "retail_project")

        url = URL.create(
            drivername="postgresql",
            username=db_user,
            password=db_pass,
            host=db_host,
            port=db_port,
            database=db_name,
        )
        engine = create_engine(url)

    tables = {
        "dim_store": dim_store,
        "dim_date": dim_date,
        "dim_feature": dim_feature,
        "fact_sales": fact_sales,
    }

    try:
        with engine.begin() as connection:
            for table_name, df in tables.items():
                df.to_sql(
                    table_name,
                    connection,
                    schema="public",
                    if_exists="replace",
                    index=False,
                )
    finally:
        engine.dispose()

    print("Data loaded to PostgreSQL successfully.")
