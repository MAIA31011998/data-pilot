import os
import json
import requests
import pandas as pd
import streamlit as st
import plotly.express as px

def obter_config(chave, padrao=""):
    valor = os.getenv(chave)
    if valor:
        return valor
    try:
        return st.secrets.get(chave, padrao)
    except Exception:
        return padrao

def preparar_dados():
    df = None
    for c in ["data/sales.csv", "sales.csv"]:
        if os.path.exists(c):
            df = pd.read_csv(c)
            break
    if df is None:
        df = pd.DataFrame({
            "order_id": range(1, 61),
            "date": pd.date_range("2024-01-01", periods=60, freq="5D").astype(str),
            "customer_id": [f"C{(i % 15) + 1}" for i in range(60)],
            "city": (["São Paulo", "Rio de Janeiro", "Belo Horizonte", "Curitiba", "Salvador"] * 12),
            "category": (["eletronicos", "roupas", "casa", "livros"] * 15),
            "price": [100.0 + (i % 7) * 50 for i in range(60)],
            "quantity": [1 + (i % 3) for i in range(60)],
            "status": (["concluído"] * 48 + ["cancelado"] * 6 + ["pendente"] * 6),
        })

    df.columns = [str(c).strip().lower() for c in df.columns]
    mapa = {
        "data": "date", "data_venda": "date", "order_date": "date",
        "status_pedido": "status", "categoria": "category", "cidade": "city",
        "cliente": "customer_id", "cliente_id": "customer_id",
        "pedido": "order_id", "pedido_id": "order_id",
        "preco": "price", "preço": "price", "preco_unitario": "price", "valor_unitario": "price",
        "quantidade": "quantity", "qtd": "quantity",
        "receita": "revenue", "valor_total": "revenue", "total": "revenue"
    }
    df = df.rename(columns={c: mapa.get(c, c) for c in df.columns})
    df = df.drop_duplicates()

    if "status" in df.columns:
        df["status"] = df["status"].astype(str).str.strip().str.lower().replace({
            "concluido": "concluído", "completed": "concluído",
            "canceled": "cancelado", "cancelled": "cancelado"
        })
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce", dayfirst=True)
    if "revenue" not in df.columns and "price" in df.columns and "quantity" in df.columns:
        df["revenue"] = df["price"] * df["quantity"]
    return df

STATUS_OK = ["concluído", "concluido", "completed"]

def calcular_metricas(categoria=None):
    df = preparar_dados()
    if categoria and str(categoria).lower() != "todas" and "category" in df.columns:
        df = df[df["category"].astype(str).str.lower() == str(categoria).lower()]
    ok = df[df["status"].isin(STATUS_OK)] if "status" in df.columns else df
    receita = float(ok["revenue"].sum()) if "revenue" in ok.columns else 0.0
    pedidos = int(ok["order_id"].nunique()) if "order_id" in ok.columns else len(ok)
    ticket = round(receita / pedidos, 2) if pedidos else 0.0
    clientes = int(ok["customer_id"].nunique()) if "customer_id" in ok.columns else 0
    total = len(df)
    canc = int(df["status"].isin(["cancelado", "canceled", "cancelled"]).sum()) if "status" in df.columns else 0
    taxa = round((canc / total) * 100, 2) if total else 0.0
    return {
        "receita_total": round(receita, 2),
        "total_pedidos": pedidos,
        "ticket_medio": ticket,
        "clientes_unicos": clientes,
        "taxa_cancelamento_pct": taxa
    }

def receita_media_por_cliente(categoria=None):
    df = preparar_dados()
    if categoria and str(categoria).lower() != "todas" and "category" in df.columns:
        df = df[df["category"].astype(str).str.lower() == str(categoria).lower()]
    ok = df[df["status"].isin(STATUS_OK)] if "status" in df.columns else df
    clientes = int(ok["customer_id"].nunique()) if "customer_id" in ok.columns else 0
    receita = float(ok["revenue"].sum()) if "revenue" in ok.columns else 0.0
    return {
        "receita_media_por_cliente": round(receita / clientes, 2) if clientes else 0.0,
        "clientes_unicos": clientes
    }

def top_cinco_cidades():
    df = preparar_dados()
    ok = df[df["status"].isin(STATUS_OK)] if "status" in df.columns else df
    if "city" not in ok.columns or "revenue" not in ok.columns:
        return {"erro": "Colunas city/revenue ausentes"}
    return {"top_5_cidades": ok.groupby("city")["revenue"].sum().nlargest(5).round(2).to_dict()}

TOOLS = [
    {"type": "function", "function": {"name": "calcular_metricas", "description": "Receita total, pedidos, ticket medio, clientes unicos e cancelamento.", "parameters": {"type": "object", "properties": {"categoria": {"type": "string"}}}}},
    {"type": "function", "function": {"name": "receita_media_por_cliente", "description": "Receita media por cliente unico.", "parameters": {"type": "object", "properties": {"categoria": {"type": "string"}}}}},
    {"type": "function", "function": {"name": "top_cinco_cidades", "description": "Top 5 cidades por receita.", "parameters": {"type": "object", "properties": {}}}}
]

st.set_page_config(page_title="Data Pilot", layout="wide")
st.title("Data Pilot — Analise Inteligente de Vendas")
aba1, aba2 = st.tabs(["Painel", "Conversa com os Dados"])

with aba1:
    df = preparar_dados()
    cats = ["Todas"] + sorted(df["category"].dropna().astype(str).unique().tolist()) if "category" in df.columns else ["Todas"]
    cat = st.selectbox("Filtrar por categoria:", cats)
    filtro = None if cat == "Todas" else cat
    m = calcular_metricas(filtro)
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Receita Total", f"R$ {m['receita_total']:,.2f}")
    c2.metric("Pedidos", m["total_pedidos"])
    c3.metric("Ticket Medio", f"R$ {m['ticket_medio']:,.2f}")
    c4.metric("Clientes Unicos", m["clientes_unicos"])
    c5.metric("Cancelamento", f"{m['taxa_cancelamento_pct']}%")
    dfp = df.copy()
    if filtro and "category" in dfp.columns:
        dfp = dfp[dfp["category"].astype(str).str.lower() == filtro.lower()]
    if "status" in dfp.columns:
        dfp = dfp[dfp["status"].isin(STATUS_OK)]
    if "date" in dfp.columns and "revenue" in dfp.columns:
        dfp["mes"] = dfp["date"].dt.to_period("M").astype(str)
        rm = dfp.groupby("mes")["revenue"].sum().reset_index()
        st.plotly_chart(px.bar(rm, x="mes", y="revenue", title="Receita Mensal"), use_container_width=True)

with aba2:
    if "msgs" not in st.session_state:
        st.session_state.msgs = []
    for msg in st.session_state.msgs:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    if prompt := st.chat_input("Pergunte sobre as vendas..."):
        st.session_state.msgs.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        api_key = obter_config("OPENROUTER_API_KEY")
        modelo = obter_config("OPENROUTER_MODEL", "openrouter/free")
        if not api_key:
            st.error("Configure OPENROUTER_API_KEY nos Secrets")
            st.stop()
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        msgs = [{"role": "system", "content": "Analista de vendas. Use ferramentas para numeros exatos."}, *st.session_state.msgs]
        payload = {"model": modelo, "messages": msgs, "tools": TOOLS, "tool_choice": "auto"}
        try:
            r = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload, timeout=60)
            msg = r.json()["choices"][0]["message"]
            if msg.get("tool_calls"):
                tc = msg["tool_calls"][0]
                nome = tc["function"]["name"]
                args = json.loads(tc["function"]["arguments"] or "{}")
                if nome == "calcular_metricas": res = calcular_metricas(**args)
                elif nome == "receita_media_por_cliente": res = receita_media_por_cliente(**args)
                elif nome == "top_cinco_cidades": res = top_cinco_cidades()
                else: res = {"erro": "funcao desconhecida"}
                msgs.append(msg)
                msgs.append({"role": "tool", "tool_call_id": tc["id"], "name": nome, "content": json.dumps(res, ensure_ascii=False)})
                payload["messages"] = msgs
                payload["tool_choice"] = "none"
                r2 = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload, timeout=60)
                resp = r2.json()["choices"][0]["message"]["content"]
            else:
                resp = msg.get("content", "Sem resposta.")
            st.session_state.msgs.append({"role": "assistant", "content": resp})
            with st.chat_message("assistant"):
                st.markdown(resp)
        except Exception as e:
            st.error(f"Erro OpenRouter: {e}")
