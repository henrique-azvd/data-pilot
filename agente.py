import json
import os
import requests
from dotenv import load_dotenv
import dados_metricas as dm

load_dotenv()

URL_OPENROUTER = "https://openrouter.ai/api/v1/chat/completions"

FERRAMENTAS = [
    {
        "type": "function",
        "function": {
            "name": "receita_total",
            "description": "Retorna a receita total de pedidos concluidos.",
            "parameters": {"type": "object", "properties": {"categoria": {"type": "string"}, "data_inicio": {"type": "string"}, "data_fim": {"type": "string"}}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "total_pedidos",
            "description": "Retorna o numero de pedidos concluidos.",
            "parameters": {"type": "object", "properties": {"categoria": {"type": "string"}, "data_inicio": {"type": "string"}, "data_fim": {"type": "string"}}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "ticket_medio",
            "description": "Retorna o ticket medio dos pedidos concluidos.",
            "parameters": {"type": "object", "properties": {"categoria": {"type": "string"}, "data_inicio": {"type": "string"}, "data_fim": {"type": "string"}}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "clientes_unicos",
            "description": "Retorna a quantidade de clientes unicos com pedidos concluidos.",
            "parameters": {"type": "object", "properties": {"categoria": {"type": "string"}, "data_inicio": {"type": "string"}, "data_fim": {"type": "string"}}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "taxa_cancelamento",
            "description": "Retorna a taxa de cancelamento em porcentagem.",
            "parameters": {"type": "object", "properties": {"categoria": {"type": "string"}}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "receita_por_cliente",
            "description": "Retorna a receita media por cliente em pedidos concluidos.",
            "parameters": {"type": "object", "properties": {"categoria": {"type": "string"}, "data_inicio": {"type": "string"}, "data_fim": {"type": "string"}}},
        },
    },
]

FUNCOES = {
    "receita_total": dm.receita_total,
    "total_pedidos": dm.total_pedidos,
    "ticket_medio": dm.ticket_medio,
    "clientes_unicos": dm.clientes_unicos,
    "taxa_cancelamento": dm.taxa_cancelamento,
    "receita_por_cliente": dm.receita_por_cliente,
}


def responder_pergunta(pergunta, api_key=None, modelo=None):
    chave = api_key or os.getenv("OPENROUTER_API_KEY")
    modelo = modelo or os.getenv("OPENROUTER_MODEL", "openrouter/free")
    if not chave:
        return "Falta configurar a OPENROUTER_API_KEY."

    mensagens = [
        {
            "role": "system",
            "content": "Responda em portugues. Nunca invente numeros: chame as ferramentas.",
        },
        {"role": "user", "content": pergunta},
    ]
    headers = {"Authorization": f"Bearer {chave}", "Content-Type": "application/json"}

    resp = requests.post(
        URL_OPENROUTER,
        headers=headers,
        json={"model": modelo, "messages": mensagens, "tools": FERRAMENTAS, "tool_choice": "auto"},
        timeout=45,
    )
    resp.raise_for_status()
    msg = resp.json()["choices"][0]["message"]
    chamadas = msg.get("tool_calls") or []

    if not chamadas:
        return msg.get("content") or "Nao consegui responder."

    mensagens.append(msg)
    for chamada in chamadas:
        nome = chamada["function"]["name"]
        args = json.loads(chamada["function"].get("arguments") or "{}")
        fn = FUNCOES.get(nome)
        valor = {"erro": "funcao nao encontrada"} if fn is None else {"resultado": fn(**args)}
        mensagens.append({
            "role": "tool",
            "tool_call_id": chamada["id"],
            "content": json.dumps(valor, ensure_ascii=False),
        })

    resp2 = requests.post(
        URL_OPENROUTER,
        headers=headers,
        json={"model": modelo, "messages": mensagens, "tools": FERRAMENTAS},
        timeout=45,
    )
    resp2.raise_for_status()
    return resp2.json()["choices"][0]["message"].get("content") or ""
