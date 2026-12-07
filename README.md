# Mineração de Dados em Banco Relacional

Projeto final da disciplina de **Banco de Dados II** (Sistemas de Informação, Universidade Federal de Uberlândia), tema **Mineração de Dados**.

A aplicação carrega uma base de vendas em um banco **MySQL** e aplica técnicas de mineração com **Python**: análise exploratória, agrupamento com **K-Means** e regras de associação com **Apriori**.

**Autores:** Caio Honorato e Heitor Castro
**Professor:** Igor da Penha Natal

---

## Como funciona

```
2m-Sales-Records.csv  ──►  csvToSQL.py  ──►  MySQL (banco "mineracao", tabela "vendas")  ──►  mineracao.py
```

1. **`csvToSQL.py`**: lê o CSV com o pandas, remove registros duplicados, descarta linhas sem `Item Type` ou `Country` e grava os dados na tabela `vendas` do MySQL.
2. **`mineracao.py`**: lê a tabela `vendas` com uma consulta SQL e executa:
   - **Análise exploratória:** dimensões, tipos, estatísticas descritivas, valores ausentes e duplicados, contagens por produto, canal e país, e lucro por produto e por canal.
   - **K-Means (MiniBatchKMeans):** agrupa as vendas usando `Units Sold`, `Unit Price` e `Unit Cost` padronizados, com 4 clusters.
   - **Apriori:** extrai regras de associação entre `Region`, `Item Type`, `Sales Channel` e `Order Priority` (suporte mínimo 0,02, confiança mínima 0,1, até 3 itens).
   - **Gráficos:** vendas por cluster, dispersão unidades × preço por cluster e as 10 regras de maior lift.

## Tecnologias

- Python 3
- MySQL (gerenciado com MySQL Workbench)
- pandas, SQLAlchemy e PyMySQL
- scikit-learn
- mlxtend
- matplotlib

## Base de dados

Foi usada a base sintética **2m-Sales-Records.csv**, disponível em:
<https://excelbianalytics.com/downloads-18-sample-csv-files-data-sets-for-testing-sales/>

O arquivo **não está incluído neste repositório** por causa do tamanho. Baixe-o e coloque na mesma pasta do `csvToSQL.py`.

## Como executar

### 1. Instalar as dependências

```bash
pip install pandas sqlalchemy pymysql scikit-learn mlxtend matplotlib
```

### 2. Criar o banco no MySQL

No MySQL Workbench (ou em qualquer cliente MySQL), execute:

```sql
CREATE DATABASE mineracao;
```

### 3. Configurar a conexão

Nos dois scripts, a conexão é definida pelas variáveis `usuario`, `senha`, `host`, `porta` e `banco`. Ajuste-as para o seu ambiente.

> **Atenção:** não envie sua senha para o GitHub. O ideal é ler as credenciais de variáveis de ambiente, por exemplo:
>
> ```python
> import os
> usuario = os.getenv("DB_USER", "root")
> senha = os.getenv("DB_PASSWORD")
> ```

### 4. Carregar os dados

```bash
python csvToSQL.py
```

O script usa `if_exists="append"`, então executá-lo mais de uma vez duplica os registros na tabela. Se precisar recarregar, esvazie antes a tabela `vendas`.

### 5. Executar a mineração

```bash
python mineracao.py
```

Os resultados são exibidos no terminal e os gráficos abrem em janelas do matplotlib.

## Resultados resumidos

Na execução do grupo, a tabela ficou com **1.614.528 registros**, sem valores ausentes e sem duplicados.

- **K-Means:** as vendas se separaram em quatro grupos que combinam preço (alto ou baixo) e volume (alto ou baixo). O grupo de preço e volume altos teve o maior lucro médio.
- **Apriori:** os valores de lift ficaram sempre muito próximos de 1, ou seja, não foram encontradas associações relevantes. Isso é coerente com o fato de a base ser sintética.

Os detalhes e a discussão estão no artigo que acompanha o projeto.

## Limitações

- O número de clusters foi fixado em 4, sem testar outros valores (por exemplo, com o método do cotovelo ou o coeficiente de silhueta).
- O K-Means usa apenas três variáveis numéricas e o Apriori usa apenas atributos categóricos.
- A base é sintética, o que limita a utilidade dos padrões encontrados.

## Estrutura do repositório

```
.
├── csvToSQL.py     # carga do CSV para o MySQL
├── mineracao.py    # análise exploratória, K-Means e Apriori
└── README.md
```
