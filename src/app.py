import pandas as pd
import plotly.express as px
import streamlit as st

from src.llm import ask_openrouter
from src.metrics import (
    average_ticket_value,
    monthly_revenue,
    total_orders,
    total_revenue,
)


@st.cache_data
def load_data():
    return pd.read_csv("data_processed/sales_clean.csv", sep=";", decimal=",")


def format_brl(value) -> str:
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def dashboard():
    df = load_data()

    with st.sidebar:
        st.subheader(":material/tune: Controle")
        st.caption("Filtre a visualização")
        categories = st.pills(
            "Categorias",
            sorted(df["categoria"].unique()),
            selection_mode="multi",
            width="stretch",
            key="categories",
        )
    filtered_df = df[df["categoria"].isin(categories)] if categories else df

    data = monthly_revenue(filtered_df)

    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        with st.container(gap="xxsmall"):
            st.title(":material/space_dashboard: :violet[DataPilot]", anchor=False)
            st.caption("Visão consolidada das vendas por categoria e período.")
        st.badge("Painel de vendas", icon=":material/space_dashboard:", color="violet")

    st.space("small")

    col_main, col_side = st.columns([2, 1])
    with col_main:
        st.metric(
            ":material/payments: Receita total",
            format_brl(total_revenue(filtered_df)),
            chart_data=data["receita"].tolist(),
            chart_type="area",
            border=True,
            height="stretch",
        )
    with col_side:
        st.metric(
            ":material/receipt_long: Pedidos",
            f"{total_orders(filtered_df)}",
            border=True,
        )
        st.metric(
            ":material/credit_card: Ticket médio",
            format_brl(average_ticket_value(filtered_df)),
            border=True,
        )

    st.space("small")

    fig = px.line(data, x="mes", y="receita", markers=True)
    fig.update_traces(
        line={"color": "#cba6f7", "width": 3},
        marker={"color": "#b4befe", "size": 7},
        fill="tozeroy",
        fillcolor="rgba(203, 166, 247, 0.08)",
    )
    fig.update_layout(
        height=380,
        margin={"l": 20, "r": 20, "t": 20, "b": 16},
        hovermode="x unified",
        xaxis_title=None,
        yaxis_title=None,
    )
    fig.update_yaxes(tickprefix="R$ ", tickformat="~s")

    with st.container(border=True):
        with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
            st.subheader(":material/show_chart: Receita por mês")
            st.badge("Mensal", color="blue")
        st.plotly_chart(
            fig,
            width="stretch",
            config={"displayModeBar": False, "scrollZoom": False},
        )


def data_chat():
    df = load_data()

    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        with st.container(gap="xxsmall"):
            st.title(":material/forum: Converse com os dados", anchor=False)
            st.caption("O agente consulta os indicadores calculados para responder sobre as vendas.")
        st.badge("IA · OpenRouter", icon=":material/auto_awesome:", color="violet")

    st.space("small")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Faça uma pergunta sobre os dados"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Analisando os dados..."):
                answer = ask_openrouter(prompt, df)
            st.markdown(answer)

        st.session_state.messages.append({"role": "assistant", "content": answer})
