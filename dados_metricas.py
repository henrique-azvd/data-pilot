from pathlib import Path
import pandas as pd

ARQUIVO_BRUTO = Path("sales.csv")
ARQUIVO_LIMPO = Path("sales_limpo.csv")
STATUS_OK = {"concluido", "concluído", "completed", "paid"}
STATUS_CANCELADO = {"cancelado", "canceled", "cancelled"}


def preparar_dados(caminho_bruto=ARQUIVO_BRUTO, caminho_limpo=ARQUIVO_LIMPO):
    df = pd.read_csv(caminho_bruto)
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df["status"] = df["status"].astype(str).str.strip().str.lower()
    df = df.drop_duplicates()
    df["revenue"] = df["quantity"] * df["unit_price"]
    df = df.dropna(subset=["order_date", "revenue"])

    caminho_limpo = Path(caminho_limpo)
    df.to_csv(caminho_limpo, sep=";", decimal=",", index=False)
    return df


def carregar_dados(caminho_limpo=ARQUIVO_LIMPO):
    caminho = Path(caminho_limpo)
    if not caminho.exists():
        return preparar_dados(caminho_limpo=caminho)
    df = pd.read_csv(caminho, sep=";", decimal=",")
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df["status"] = df["status"].astype(str).str.strip().str.lower()
    return df


def _filtrar_concluidos(df, categoria=None, data_inicio=None, data_fim=None):
    base = df[df["status"].isin(STATUS_OK)].copy()
    if categoria and categoria != "Todas":
        base = base[base["category"].astype(str).str.lower() == categoria.strip().lower()]
    if data_inicio:
        base = base[base["order_date"] >= pd.to_datetime(data_inicio)]
    if data_fim:
        base = base[base["order_date"] <= pd.to_datetime(data_fim)]
    return base


def receita_total(categoria=None, data_inicio=None, data_fim=None):
    base = _filtrar_concluidos(carregar_dados(), categoria, data_inicio, data_fim)
    return round(float(base["revenue"].sum()), 2)


def total_pedidos(categoria=None, data_inicio=None, data_fim=None):
    base = _filtrar_concluidos(carregar_dados(), categoria, data_inicio, data_fim)
    if "order_id" in base.columns:
        return int(base["order_id"].nunique())
    return int(len(base))


def ticket_medio(categoria=None, data_inicio=None, data_fim=None):
    pedidos = total_pedidos(categoria, data_inicio, data_fim)
    if pedidos == 0:
        return 0.0
    return round(receita_total(categoria, data_inicio, data_fim) / pedidos, 2)


def clientes_unicos(categoria=None, data_inicio=None, data_fim=None):
    base = _filtrar_concluidos(carregar_dados(), categoria, data_inicio, data_fim)
    if "customer_id" not in base.columns:
        return 0
    return int(base["customer_id"].nunique())


def taxa_cancelamento(categoria=None):
    df = carregar_dados()
    if categoria and categoria != "Todas":
        df = df[df["category"].astype(str).str.lower() == categoria.strip().lower()]
    if len(df) == 0:
        return 0.0
    cancelados = df["status"].isin(STATUS_CANCELADO).sum()
    return round(float(cancelados / len(df)) * 100, 2)


def receita_por_cliente(categoria=None, data_inicio=None, data_fim=None):
    clientes = clientes_unicos(categoria, data_inicio, data_fim)
    if clientes == 0:
        return 0.0
    return round(receita_total(categoria, data_inicio, data_fim) / clientes, 2)


def receita_mensal(categoria=None):
    base = _filtrar_concluidos(carregar_dados(), categoria).copy()
    if base.empty:
        return pd.DataFrame(columns=["mes", "receita"])
    base["mes"] = base["order_date"].dt.to_period("M").astype(str)
    resumo = base.groupby("mes", as_index=False)["revenue"].sum()
    resumo["revenue"] = resumo["revenue"].round(2)
    return resumo.rename(columns={"revenue": "receita"}).sort_values("mes")
