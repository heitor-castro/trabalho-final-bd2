# SCRIPT PARA TRANSFERIR OS DADOS DA PLANILHA CSV PARA O BANCO DE DADOS MYSQL

# BIBLIOTECAS
import pandas as pd;

# EXTRAIR DADOS DO ARQUIVO CSV
dadosPlanilha = pd.read_csv("2m-Sales-Records.csv")

# remover resgistros duplicados
dadosPlanilha = dadosPlanilha.drop_duplicates()

# remover registro sem informa;ões essenciais
dadosPlanilha = dadosPlanilha.dropna(subset=["Item Type","Country"])

# ARMAZENAR DADOS DA PLANILHA NO BANCO
# SQLAlchemy é a biblioteca
# create engine é o mecanismo de conexão que permite o py
# enviar comando sql ao banco
from sqlalchemy import create_engine
import pymysql;

usuario ="root"
senha="123admim"
host="127.0.0.1"
porta="3306"
banco = "mineracao"

# url para do banco para conexão
engine = create_engine(
    f"mysql+pymysql://{usuario}:{senha}@{host}:{porta}/{banco}"
)

# método do pandas para transferencia de dados
dadosPlanilha.to_sql( 
    "vendas",
    con=engine, # conexão
    if_exists="append", # adiciona sem apagar
    index=False # n transfere o indice do DataFrame como coluna
)



