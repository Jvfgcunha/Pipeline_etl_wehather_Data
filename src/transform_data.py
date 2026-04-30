import json
import pandas as pd
from pathlib import Path 

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


path_name = Path(__file__).parent.parent / 'data' / 'weather_data.json'  # ✅ Corrigido: era 'weather_data_json'


def create_dataframe(path_name: str) -> pd.DataFrame: 
    logging.info("-> Criando Dataframe do arquivo JSON... ")
    path = path_name

    if not path.exists():
        raise FileNotFoundError(f"Arquivo nao encontrado: {path}")
    
    with open(path) as f:
        data = json.load(f)

    df = pd.json_normalize(data)
    logging.info(f"\n Dataframe criado com {len(df)} linha(s)")
    return df


path_name = Path(__file__).parent.parent / 'data' / 'weather_data.json'
columns_names_to_drop = ['weather', 'weather_icon', 'sys.type']
columns_names_to_rename = {
    "name": "city_name",
    "cod": "code",
    "coord.lon": "longitude",
    "coord.lat": "latitude",
    "main.temp": "temperature",
    "main.feels_like": "feels_like",
    "main.temp_min": "temp_min",
    "main.temp_max": "temp_max",
    "main.pressure": "pressure",
    "main.humidity": "humidity",
    "main.sea_level": "sea_level",
    "main.grnd_level": "grnd_level",
    "wind.speed": "wind_speed",
    "wind.deg": "wind_deg",
    "wind.gust": "wind_gust",
    "clouds.all": "clouds",
    "sys.type": "sys_type",
    "sys.id": "sys_id",
    "sys.country": "country",
    "sys.sunrise": "sunrise",
    "sys.sunset": "sunset",
}
columns_to_normalize_datetime = ['dt', 'sunrise', 'sunset']  # ✅ Corrigido: 'datetime' → 'dt'


def normalize_weather_columns(df: pd.DataFrame) -> pd.DataFrame:     
    df_weather = pd.json_normalize(df['weather'].apply(lambda x: x[0]))

    df_weather = df_weather.rename(columns={
        'id': 'weather_id', 
        'main': 'weather_main', 
        'description': 'weather_description',  # ✅ Corrigido: faltava vírgula
        'icon': 'weather_icon' 
    })

    df = pd.concat([df, df_weather], axis=1)
    logging.info(f"\n Colunas weather normalizadas")
    return df


def drop_columns(df: pd.DataFrame, columns_names: list[str]) -> pd.DataFrame:
    logging.info(f"\n -> removendo colunas: {columns_names}")
    df = df.drop(columns=columns_names)
    logging.info(f" Colunas removidas - {len(df.columns)} colunas restantes")
    return df


def rename_columns(df: pd.DataFrame, columns_names: dict[str, str]) -> pd.DataFrame: 
    logging.info(f"\n -> renomeando {len(columns_names)} colunas...")
    df = df.rename(columns=columns_names)  # ✅ Corrigido: era 'df -' (hífen)
    logging.info("Colunas renomeadas")
    return df


def normalize_datetime_columns(df: pd.DataFrame, columns_names: list[str]) -> pd.DataFrame:
    logging.info(f"\n convertendo colunas para datetime: {columns_names}")
    for name in columns_names:
        df[name] = pd.to_datetime(df[name], unit='s', utc=True).dt.tz_convert('America/Sao_Paulo')
    logging.info("Colunas convertidas para datetime \n")
    return df


def data_transformations():  # ✅ Corrigido: era 'data_tansformations'
    print("\n Iniciando transformacoes")
    df = create_dataframe(path_name)
    df = normalize_weather_columns(df)
    df = drop_columns(df, columns_names_to_drop)
    df = rename_columns(df, columns_names_to_rename)  # ✅ Corrigido: era 'columns_names_to_drop'
    df = normalize_datetime_columns(df, columns_to_normalize_datetime)
    logging.info("Transformacoes Concluidas")
    return df