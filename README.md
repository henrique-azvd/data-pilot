# Data Pilot

Painel de vendas em Python que também responde perguntas em português. O Python calcula as métricas e a IA só explica.

## De onde vêm os dados
Os dados do sales.csv são fictícios, criados com ajuda de IA porque não encontrei a planilha das aulas.

## Como rodar
1. Instale as dependências: `pip install -r requirements.txt`
2. Copie o `.env.example` para `.env` e coloque sua chave do OpenRouter.
3. Rode: `streamlit run app.py`

## Arquivos
- `dados_metricas.py`: limpeza e métricas
- `agente.py`: ferramentas e chamada ao OpenRouter
- `app.py`: painel e chat

## Ferramentas que o modelo pode chamar
- `receita_total`
- `total_pedidos`
- `ticket_medio`
- `clientes_unicos`
- `taxa_cancelamento`
- `receita_por_cliente`

## Melhoria
Receita média por cliente, no painel e no chat.
