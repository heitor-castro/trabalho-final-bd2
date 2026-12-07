# SCRIPT PARA MINERAÇÃO DE DADOS
from sqlalchemy import create_engine,text
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import MiniBatchKMeans
from mlxtend.frequent_patterns import apriori, association_rules
import matplotlib.pyplot as plt

# CONEXÃO COM O BANCO
usuario ="root"
senha="123admim"
host="127.0.0.1"
porta="3306"
banco = "mineracao"

# url para do banco para conexão
engine = create_engine(
    f"mysql+pymysql://{usuario}:{senha}@{host}:{porta}/{banco}"
)

# EXTRACAO DOS DADOS
def carregarDados():
    query = "select * from vendas"

    dados = pd.read_sql(query,engine)
    return dados

def resumoInicial(dados):
    print("\n --- PRIMEIROS RESGISTROS---")
    print(dados.head())

    print("\n--- DIMENSÕES DA BASE---")
    print(f"Linhas: {dados.shape[0]}")
    print(f"Colunas: {dados.shape[1]}")

    print("\n--- INFORMAÇÕES DAS COLUNAS---")
    print(dados.info())

    print("\n--- ESTATÍSTICAS DESCRITIVAS ---")
    print(dados.describe())
    
# ANALISE EXPLORATORIA
def analisarDados(dados):

    print("\n--- VALORES AUSENTES ---")
    print(dados.isnull().sum())

    print("\n--- REGISTROS DUPLICADOS ---")
    print(dados.duplicated().sum())

    print("\n--- TIPOS DE PRODUTOS ---")
    print(dados["Item Type"].value_counts())

    print("\n--- CANAIS DE VENDA ---")
    print(dados["Sales Channel"].value_counts())

    print("\n--- PAÍSES COM MAIS REGISTROS ---")
    print(dados["Country"].value_counts().head(10))

    print("\n--- LUCRO POR TIPO DE PRODUTO")
    print(dados.groupby("Item Type")["Total Profit"]
          .agg(["count","mean","sum"])
          .sort_values("sum", ascending=False)
          )
    print("\n--- LUCRO POR CANAL DE VENDA ---")
    print(
        dados.groupby("Sales Channel")["Total Profit"]
        .agg(["count", "mean", "sum"])
    )



# MINERACÃO COM K-MEANS

def aplicarKmeans(dados):
    # Seleciona os atributos utilizados no agrupamento
    X = dados[[
        "Units Sold",
        "Unit Price",
        "Unit Cost"
    ]].copy()

    # Padroniza os valores
    scaler = StandardScaler()
    X_escalonado = scaler.fit_transform(X)

    # Cria e treina o modelo
    modelo = MiniBatchKMeans(
        n_clusters=4,
        random_state=42,
        batch_size=10000,
        n_init=10
    )

    # Identifica o grupo de cada registro
    dados["Cluster"] = modelo.fit_predict(X_escalonado)

    print("\n--- QUANTIDADE DE VENDAS POR GRUPO ---")
    print(dados["Cluster"].value_counts().sort_index())

    print("\n--- CARACTERÍSTICAS DOS GRUPOS ---")
    print(
        dados.groupby("Cluster")[[
            "Units Sold",
            "Unit Price",
            "Unit Cost",
            "Total Revenue",
            "Total Profit"
        ]].mean().round(2)
    )

    return dados

# MINERACAO COM APRIORI
def aplicarApriori(dados):

    # Seleciona os atributos categoricos
    colunas = [
        "Region",
        "Item Type",
        "Sales Channel",
        "Order Priority"
    ]

    # Transforma categorias em matriz binaria esparsa
    matriz = pd.get_dummies(
        dados[colunas],
        columns=colunas,
        sparse=True,
        dtype=bool
    )

    # Identifica conjuntos frequentes
    conjuntos = apriori(
        matriz,
        min_support=0.02,
        use_colnames=True,
        max_len=3,
        low_memory=True
    )

    print("\n--- CONJUNTOS FREQUENTES ---")

    print(
        conjuntos.sort_values(
            "support",
            ascending=False
        ).head(20)
    )

    # Gera regras de associacao
    regras = association_rules(
        conjuntos,
        metric="confidence",
        min_threshold=0.1
    )

    if regras.empty:
        print("\nNenhuma regra encontrada.")
        return

    # Organiza as regras por forca de associacao
    regras = regras.sort_values(
        ["lift", "confidence"],
        ascending=False
    )

    # Formata os conjuntos para facilitar a leitura
    regras["antecedents"] = regras["antecedents"].apply(
        lambda x: ", ".join(sorted(x))
    )

    regras["consequents"] = regras["consequents"].apply(
        lambda x: ", ".join(sorted(x))
    )

    print("\n--- REGRAS DE ASSOCIACAO ---")

    print(
        regras[[
            "antecedents",
            "consequents",
            "support",
            "confidence",
            "lift"
        ]].head(20).round(4).to_string(index=False)
    )

    return regras

# ANALISE GRAFICA

def gerarGraficosKmeans(dados):

    # GRÁFICO 1: quantidade de vendas por cluster
    contagem = dados["Cluster"].value_counts().sort_index()

    plt.figure(figsize=(8, 5))
    contagem.plot(kind="bar")

    plt.title("Quantidade de Vendas por Cluster")
    plt.xlabel("Cluster")
    plt.ylabel("Quantidade de Vendas")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.show()

    # GRÁFICO 2: distribuição das vendas por quantidade e preço
    # Utiliza uma amostra para facilitar a visualização
    amostra = dados.sample(
        n=min(5000, len(dados)),
        random_state=42
    )

    plt.figure(figsize=(9, 6))

    for cluster in sorted(amostra["Cluster"].unique()):

        grupo = amostra[amostra["Cluster"] == cluster]

        plt.scatter(
            grupo["Units Sold"],
            grupo["Unit Price"],
            label=f"Cluster {cluster}",
            alpha=0.5,
            s=12
        )

    plt.title("Agrupamento de Vendas pelo K-Means")
    plt.xlabel("Unidades Vendidas")
    plt.ylabel("Preço Unitário")
    plt.legend()
    plt.tight_layout()
    plt.show()

def gerarGraficoApriori(regras):

    if regras is None or regras.empty:
        print("Não existem regras para visualizar.")
        return

    # Seleciona as 10 regras com maior Lift
    top = regras.nlargest(10, "lift").copy()

    # Cria nomes para as regras
    top["regra"] = (
        top["antecedents"] + " → " + top["consequents"]
    )

    plt.figure(figsize=(11, 6))

    plt.barh(
        top["regra"],
        top["confidence"]
    )

    plt.title("Principais Regras de Associação - Apriori")
    plt.xlabel("Confiança")
    plt.ylabel("Regras")
    plt.gca().invert_yaxis()

    plt.tight_layout()
    plt.show()

# CODIGO DE EXECUÇÃO
if __name__ == "__main__":
    dados = carregarDados()
    resumoInicial(dados)      
    analisarDados(dados)

    dados = aplicarKmeans(dados)
    gerarGraficosKmeans(dados)

    regras = aplicarApriori(dados)   
    gerarGraficoApriori(regras)





