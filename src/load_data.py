from sqlalchemy import create_engine
from sqlalchemy.engine import URL
import os 
from pathlib import Path
import pandas as pd 
from dotenv import load_dotenv

import logging


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

env_path = Path(__file__).resolve().parent.parent / 'config' / '.env'

load_dotenv(env_path)

user = os.getenv('user')
password = os.getenv('password')
database = os.getenv('database')
host = os.getenv('host', 'localhost')


def _require_env_vars():
    missing = [
        var_name
        for var_name, var_value in {
            'user': user,
            'password': password,
            'database': database,
        }.items()
        if not var_value
    ]

    if missing:
        raise RuntimeError(
            "Variaveis ausentes no config/.env: "
            + ", ".join(missing)
        )

def get_engine():
    _require_env_vars()
    logging.info(f"Conectando em {host}:5432/{database}")
    url = URL.create(
        drivername="postgresql+psycopg2",
        username=user,
        password=password,
        host=host,
        port=5432,
        database=database,
    )
    return create_engine(url)


def load_weather_data(table_name: str, df):
    engine = get_engine()

    df.to_sql(
        name=table_name,
        con=engine, 
        if_exists='append',
        index=False
    )

    logging.info(f"Dados carregados com sucesso! \n")

    df_check = pd.read_sql(f'SELECT * FROM {table_name}', con=engine)

    logging.info(f"Total de registros na tabela: {len(df_check)}\n")
