# Documentacao do Pipeline Weather com Airflow

Este documento explica a sequencia logica do projeto e o que cada arquivo/função faz dentro do pipeline.

## 1. Visao Geral

O projeto implementa um pipeline ETL para coletar dados de clima da cidade de Sao Paulo usando a API OpenWeather.

O fluxo geral e:

```text
OpenWeather API
    -> Extract
    -> Transform
    -> Load
    -> PostgreSQL
```

No Airflow, esse fluxo e representado pela DAG:

```text
youtube_weather_pipeline
```

A ordem das tarefas e:

```text
extract() >> transform() >> load()
```

## 2. Estrutura Principal do Projeto

```text
tutotirial_pipeline_weather_vjoao/
├── dags/
│   └── weather_dag.py
├── src/
│   ├── Extract_data.py
│   ├── transform_data.py
│   └── load_data.py
├── data/
│   ├── weather_data.json
│   └── temp_data.parquet
├── config/
│   └── .env
├── docker-compose.yaml
├── .env
└── main.py
```

## 3. Sequencia Logica da Pipeline

### Etapa 1: Extract

Arquivo:

```text
src/Extract_data.py
```

Funcao principal:

```python
extract_weather_data(url)
```

Responsabilidade:

Coletar os dados da API OpenWeather e salvar o retorno em um arquivo JSON.

Entrada:

```text
url da API OpenWeather
```

Saida:

```text
data/weather_data.json
```

Resumo:

```text
Chama a API
Valida se a resposta foi bem-sucedida
Converte a resposta para JSON
Salva o JSON em data/weather_data.json
Retorna os dados coletados
```

### Etapa 2: Transform

Arquivo:

```text
src/transform_data.py
```

Funcao principal:

```python
data_transformations()
```

Responsabilidade:

Ler o JSON bruto salvo pela etapa de extracao e transformar em um DataFrame organizado.

Entrada:

```text
data/weather_data.json
```

Saida:

```text
DataFrame pandas tratado
```

No Airflow, esse DataFrame e salvo temporariamente em:

```text
data/temp_data.parquet
```

### Etapa 3: Load

Arquivo:

```text
src/load_data.py
```

Funcao principal:

```python
load_weather_data(table_name, df)
```

Responsabilidade:

Enviar o DataFrame tratado para uma tabela no PostgreSQL.

Entrada:

```text
table_name = nome da tabela
df = DataFrame tratado
```

Saida:

```text
Tabela criada/atualizada no PostgreSQL
```

Tabela usada atualmente:

```text
sp_weather
```

Banco atual:

```text
database: airflow
host dentro do Docker: postgres
host no pgAdmin: localhost
porta no pgAdmin: 5433
```

## 4. Arquivo dags/weather_dag.py

Esse arquivo e o ponto de entrada do Airflow.

Ele define a DAG:

```python
@dag(
    dag_id='youtube_weather_pipeline',
    schedule='0 */1 * * *',
    start_date=datetime(2026, 2, 7),
    catchup=False,
)
```

### O que significa cada parte

```python
dag_id='youtube_weather_pipeline'
```

Nome da DAG que aparece na interface do Airflow.

```python
schedule='0 */1 * * *'
```

Agenda a DAG para rodar de hora em hora.

```python
start_date=datetime(2026, 2, 7)
```

Data inicial considerada pelo Airflow.

```python
catchup=False
```

Impede que o Airflow tente executar horarios antigos automaticamente.

### Importacao dos modulos do projeto

```python
sys.path.insert(0, '/opt/airflow/src')
```

Essa linha faz o Airflow encontrar os arquivos dentro da pasta `src`.

Dentro do container, sua pasta local `src` aparece como:

```text
/opt/airflow/src
```

### Task extract

```python
@task
def extract():
    extract_weather_data(url)
```

O que faz:

Chama a funcao `extract_weather_data(url)` para buscar dados na API.

Arquivo usado:

```text
src/Extract_data.py
```

Resultado:

```text
/opt/airflow/data/weather_data.json
```

### Task transform

```python
@task
def transform():
    df = data_transformations()
    df.to_parquet('/opt/airflow/data/temp_data.parquet', index=False)
```

O que faz:

Executa as transformacoes e salva o resultado em formato Parquet.

Arquivo usado:

```text
src/transform_data.py
```

Resultado:

```text
/opt/airflow/data/temp_data.parquet
```

### Task load

```python
@task
def load():
    import pandas as pd
    df = pd.read_parquet('/opt/airflow/data/temp_data.parquet')
    load_weather_data('sp_weather', df)
```

O que faz:

Le o arquivo Parquet gerado pela etapa anterior e grava no PostgreSQL.

Arquivo usado:

```text
src/load_data.py
```

Resultado:

```text
Tabela sp_weather no PostgreSQL
```

### Ordem das tasks

```python
extract() >> transform() >> load()
```

Isso significa:

```text
1. Primeiro executa extract
2. Depois executa transform
3. Por ultimo executa load
```

## 5. Arquivo src/Extract_data.py

Esse arquivo contem a logica de extracao dos dados da API.

### Funcao extract_weather_data

```python
def extract_weather_data(url: str) -> list:
```

Responsabilidade:

Fazer uma requisicao HTTP para a URL da API e salvar a resposta em JSON.

Passo a passo:

```python
response = requests.get(url)
```

Faz a chamada para a API.

```python
data = response.json()
```

Converte a resposta da API para JSON/dicionario Python.

```python
if response.status_code != 200:
    logging.error("Erro na requisicao")
    return []
```

Se a API responder com erro, registra o problema e retorna lista vazia.

```python
if not data:
    logging.warning("Nenhum dado retornado")
    return []
```

Se a API nao retornar dados, tambem retorna lista vazia.

```python
output_path = 'data/weather_data.json'
```

Define onde o arquivo sera salvo.

```python
with open(output_path, 'w') as f:
    json.dump(data, f, indent=4)
```

Salva o JSON em arquivo.

Resultado final:

```text
data/weather_data.json
```

## 6. Arquivo src/transform_data.py

Esse arquivo transforma os dados brutos da API em uma tabela mais organizada.

### Variavel path_name

```python
path_name = Path(__file__).parent.parent / 'data' / 'weather_data.json'
```

Define o caminho do arquivo JSON que sera lido.

### Funcao create_dataframe

```python
def create_dataframe(path_name: str) -> pd.DataFrame:
```

Responsabilidade:

Ler o arquivo JSON e criar um DataFrame pandas.

Passo a passo:

```python
if not path.exists():
    raise FileNotFoundError(...)
```

Verifica se o arquivo existe.

```python
with open(path) as f:
    data = json.load(f)
```

Carrega o JSON do arquivo.

```python
df = pd.json_normalize(data)
```

Transforma o JSON em formato tabular.

Retorno:

```text
DataFrame inicial com os dados brutos normalizados
```

### Funcao normalize_weather_columns

```python
def normalize_weather_columns(df: pd.DataFrame) -> pd.DataFrame:
```

Responsabilidade:

Tratar a coluna `weather`, que vem da API como uma lista de objetos.

Exemplo do JSON:

```json
"weather": [
  {
    "id": 800,
    "main": "Clear",
    "description": "clear sky",
    "icon": "01d"
  }
]
```

O codigo:

```python
df_weather = pd.json_normalize(df['weather'].apply(lambda x: x[0]))
```

Pega o primeiro item da lista `weather` e transforma em colunas.

Depois renomeia:

```text
id -> weather_id
main -> weather_main
description -> weather_description
icon -> weather_icon
```

Retorno:

```text
DataFrame com colunas de clima abertas
```

### Funcao drop_columns

```python
def drop_columns(df: pd.DataFrame, columns_names: list[str]) -> pd.DataFrame:
```

Responsabilidade:

Remover colunas que nao serao usadas.

Atualmente remove:

```python
columns_names_to_drop = ['weather', 'weather_icon', 'sys.type']
```

Retorno:

```text
DataFrame sem as colunas descartadas
```

### Funcao rename_columns

```python
def rename_columns(df: pd.DataFrame, columns_names: dict[str, str]) -> pd.DataFrame:
```

Responsabilidade:

Renomear colunas vindas da API para nomes mais legiveis.

Exemplos:

```text
name -> city_name
cod -> code
coord.lon -> longitude
coord.lat -> latitude
main.temp -> temperature
main.humidity -> humidity
wind.speed -> wind_speed
sys.country -> country
```

Retorno:

```text
DataFrame com nomes de colunas mais claros
```

### Funcao normalize_datetime_columns

```python
def normalize_datetime_columns(df: pd.DataFrame, columns_names: list[str]) -> pd.DataFrame:
```

Responsabilidade:

Converter timestamps Unix para datas legiveis.

Colunas convertidas:

```python
columns_to_normalize_datetime = ['dt', 'sunrise', 'sunset']
```

O codigo:

```python
df[name] = pd.to_datetime(df[name], unit='s', utc=True).dt.tz_convert('America/Sao_Paulo')
```

Faz:

```text
timestamp Unix -> datetime UTC -> timezone America/Sao_Paulo
```

Retorno:

```text
DataFrame com datas convertidas
```

### Funcao data_transformations

```python
def data_transformations():
```

Responsabilidade:

Orquestrar todas as funcoes de transformacao.

Sequencia:

```python
df = create_dataframe(path_name)
df = normalize_weather_columns(df)
df = drop_columns(df, columns_names_to_drop)
df = rename_columns(df, columns_names_to_rename)
df = normalize_datetime_columns(df, columns_to_normalize_datetime)
return df
```

Essa e a funcao chamada pela DAG.

Resultado final:

```text
DataFrame pronto para ser carregado no banco
```

## 7. Arquivo src/load_data.py

Esse arquivo contem a logica de conexao e carga no PostgreSQL.

### Leitura do .env

```python
env_path = Path(__file__).resolve().parent.parent / 'config' / '.env'
load_dotenv(env_path)
```

Carrega as variaveis do arquivo:

```text
config/.env
```

Variaveis usadas:

```python
user = os.getenv('user')
password = os.getenv('password')
database = os.getenv('database')
host = os.getenv('host', 'localhost')
```

Atualmente:

```env
database='airflow'
user='airflow'
password='airflow'
host='postgres'
```

### Funcao _require_env_vars

```python
def _require_env_vars():
```

Responsabilidade:

Garantir que as variaveis obrigatorias existem antes de tentar conectar ao banco.

Ela verifica:

```text
user
password
database
```

Se faltar alguma, gera erro:

```python
raise RuntimeError(...)
```

### Funcao get_engine

```python
def get_engine():
```

Responsabilidade:

Criar a conexao SQLAlchemy com o PostgreSQL.

Ela monta uma URL parecida com:

```text
postgresql+psycopg2://airflow:airflow@postgres:5432/airflow
```

Dentro do container Airflow:

```text
host = postgres
port = 5432
```

No pgAdmin no Windows:

```text
host = localhost
port = 5433
```

### Funcao load_weather_data

```python
def load_weather_data(table_name: str, df):
```

Responsabilidade:

Inserir os dados do DataFrame na tabela PostgreSQL.

Passo a passo:

```python
engine = get_engine()
```

Cria a conexao com o banco.

```python
df.to_sql(
    name=table_name,
    con=engine,
    if_exists='append',
    index=False
)
```

Grava os dados no banco.

O parametro:

```python
if_exists='append'
```

Significa:

```text
Se a tabela ja existir, adiciona novas linhas no final.
```

Por isso, se voce executar a DAG varias vezes com o mesmo arquivo JSON, pode criar registros duplicados.

Depois:

```python
df_check = pd.read_sql(f'SELECT * FROM {table_name}', con=engine)
```

Le a tabela para contar os registros.

Resultado:

```text
Dados inseridos na tabela sp_weather
```

## 8. Arquivo main.py

Esse arquivo permite rodar o pipeline fora do Airflow.

Ele executa:

```text
Extract
Transform
Load
```

Sequencia:

```python
extract_weather_data(url)
df = data_transformations()
load_weather_data(table_name, df)
```

Atencao:

Existe um detalhe no codigo:

```python
API_KEY = os.getenv('api_key')
```

Mas no arquivo `config/.env` a variavel esta como:

```env
API_KEY='...'
```

O ideal seria ajustar para:

```python
API_KEY = os.getenv('API_KEY')
```

## 9. Arquivos de Dados

### data/weather_data.json

Arquivo bruto retornado pela API OpenWeather.

Gerado pela etapa:

```text
extract
```

### data/temp_data.parquet

Arquivo intermediario gerado pela etapa de transformacao.

Gerado pela etapa:

```text
transform
```

Consumido pela etapa:

```text
load
```

## 10. Banco de Dados

O banco usado atualmente pela DAG e o PostgreSQL do Docker.

Conexao dentro do Airflow:

```text
host: postgres
port: 5432
database: airflow
user: airflow
password: airflow
```

Conexao pelo pgAdmin:

```text
host: localhost
port: 5433
database: airflow
user: airflow
password: airflow
```

Tabela final:

```text
public.sp_weather
```

Consulta:

```sql
SELECT * FROM sp_weather;
```

Contagem:

```sql
SELECT COUNT(*) FROM sp_weather;
```

## 11. Por que aparecem horarios repetidos?

O campo `dt` vem da API OpenWeather.

Ele representa o horario da medicao climatica, nao necessariamente o horario em que o Airflow carregou o dado.

Se voce rodar a task `load` varias vezes usando o mesmo arquivo:

```text
data/temp_data.parquet
```

ou o mesmo JSON:

```text
data/weather_data.json
```

o banco recebera varias linhas iguais.

Isso acontece porque:

```python
if_exists='append'
```

adiciona os dados no final da tabela toda vez.

## 12. Melhorias Recomendadas

### 1. Adicionar coluna loaded_at

Serve para saber quando a pipeline carregou o registro no banco.

Exemplo:

```python
from datetime import datetime, timezone

df["loaded_at"] = datetime.now(timezone.utc)
```

Assim voce teria:

```text
dt        = horario da medicao da API
loaded_at = horario em que a DAG carregou no banco
```

### 2. Evitar duplicados

Opcoes:

```text
Criar chave unica por city_name + dt
Verificar se o registro ja existe antes de inserir
Usar if_exists='replace' em vez de append
Criar tabela staging e fazer merge/upsert
```

### 3. Separar banco de dados

Hoje a tabela `sp_weather` esta no banco interno do Airflow:

```text
airflow
```

Para um projeto mais organizado, seria melhor criar outro banco:

```text
youtube_weather_data
```

Assim os dados do seu projeto ficam separados das tabelas internas do Airflow.

### 4. Remover API key hardcoded

O arquivo `src/Extract_data.py` ainda possui uma API key escrita diretamente no codigo.

O ideal e usar somente:

```text
config/.env
```

Isso evita expor credenciais no codigo.

## 13. Resumo Final

```text
dags/weather_dag.py
    Controla a DAG e a ordem das tasks.

src/Extract_data.py
    Busca dados na API e salva JSON.

src/transform_data.py
    Transforma JSON em DataFrame limpo.

src/load_data.py
    Grava DataFrame no PostgreSQL.

config/.env
    Guarda API key e dados de conexao do banco.

docker-compose.yaml
    Sobe Airflow, Postgres, Redis e demais servicos.

data/
    Guarda arquivos intermediarios do pipeline.
```

