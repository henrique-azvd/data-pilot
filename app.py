import os
import streamlit as st
import plotly.express as px
import dados_metricas as dm
from agente import responder_pergunta

st.set_page_config(page_title="Data Pilot", layout="wide")
st.title("Data Pilot")

df = dm.carregar_dados()
categorias = ["Todas"] + sorted(df["category"].dropna().astype(str).unique().tolist())
menu = st.sidebar.radio("Menu", ["Painel", "Conversa com os dados"])

if menu == "Painel":
    escolha = st.selectbox("Categoria", categorias)
    cat = None if escolha == "Todas" else escolha

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Receita total", f"R$ {dm.receita_total(cat):,.2f}")
    c2.metric("Pedidos", dm.total_pedidos(cat))
    c3.metric("Ticket medio", f"R$ {dm.ticket_medio(cat):,.2f}")
    c4.metric("Receita / cliente", f"R$ {dm.receita_por_cliente(cat):,.2f}")

    mensal = dm.receita_mensal(cat)
    if not mensal.empty:
        fig = px.bar(mensal, x="mes", y="receita", title="Receita por mes")
        st.plotly_chart(fig)
    else:
        st.info("Sem pedidos concluidos para esse filtro.")
else:
    chave = os.getenv("OPENROUTER_API_KEY") or st.sidebar.text_input("OpenRouter API Key", type="password")

    if "chat" not in st.session_state:
        st.session_state.chat = []

    for m in st.session_state.chat:
        with st.chat_message(m["role"]):
            st.markdown(m["content"].replace("$", "\\$"))

    pergunta = st.chat_input("Pergunte sobre as vendas...")
    if pergunta:
        st.session_state.chat.append({"role": "user", "content": pergunta})
        with st.chat_message("user"):
            st.markdown(pergunta.replace("$", "\\$"))

        try:
            resposta = responder_pergunta(pergunta, api_key=chave)
        except Exception as erro:
            resposta = f"Erro ao consultar o modelo: {erro}"

        st.session_state.chat.append({"role": "assistant", "content": resposta})
        with st.chat_message("assistant"):
            st.markdown(resposta.replace("$", "\\$"))
