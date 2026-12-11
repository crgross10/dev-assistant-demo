import requests
import streamlit as st

st.set_page_config(page_title="Dev Assistant", page_icon="🛠️", layout="wide")
st.title("Dev Assistant")
st.caption("GitHub Issue Triage Specialist · LangChain + Gemini + GitHub MCP")

api = st.sidebar.text_input("API", "http://localhost:8000")
repo = st.sidebar.text_input("Repositório", "crgross10/dev-assistant-demo")
question = st.text_area(
    "O que o especialista deve investigar?",
    "Analise as issues abertas, escolha as três mais prioritárias e justifique a classificação.",
)

def show_usage(title: str, usage: dict | None):
    st.markdown(f"**{title}**")
    if not usage:
        st.info("O Gemini não retornou métricas de tokens nesta execução.")
        return
    cols = st.columns(4)
    cols[0].metric("Tokens de entrada", f"{usage.get('input_tokens', 0):,}")
    cols[1].metric("Tokens de saída", f"{usage.get('output_tokens', 0):,}")
    cols[2].metric("Total de tokens", f"{usage.get('total_tokens', 0):,}")
    cols[3].metric("Chamadas ao modelo", usage.get("model_calls", "—"))
    st.caption(
        f"Métricas de uso reportadas em {usage.get('usage_reported_calls', '—')} "
        "resposta(s) do modelo."
    )


def show_result(data: dict, heading: str):
    st.subheader(heading)
    st.markdown(data.get("answer", "Sem resposta."))
    show_usage("Consumo reportado pelo Gemini", data.get("usage"))
    if data.get("mode") == "without_tools":
        st.caption(
            f"Issues carregadas: {data.get('issues_loaded', 0)} · "
            f"Contexto: {data.get('context_characters', 0):,} caracteres · "
            f"Conjunto truncado: {'sim' if data.get('issues_truncated') else 'não'}"
        )
    calls = data.get("tool_calls", [])
    if calls:
        with st.expander("Function Calling — ferramentas realmente chamadas"):
            for index, call in enumerate(calls, start=1):
                st.markdown(f"**{index}. {call['tool']}**")
                st.json(call.get("arguments", {}))
    elif data.get("mode") == "function_calling":
        st.info("Nenhuma chamada de ferramenta foi registrada nesta execução.")


col1, col2 = st.columns(2)
with col1:
    run_single = st.button("Executar agente (com MCP)", type="primary", use_container_width=True)
with col2:
    run_comparison = st.button("Comparar sem tools × com MCP", use_container_width=True)

if run_single:
    with st.spinner("O agente está consultando o GitHub via MCP..."):
        try:
            response = requests.post(
                f"{api}/api/ask",
                json={"question": question, "repository": repo},
                timeout=240,
            )
            response.raise_for_status()
            show_result(response.json(), "Análise do agente com Function Calling")
        except requests.HTTPError:
            st.error(response.text)
        except requests.RequestException as exc:
            st.error(f"Falha ao acessar a API: {exc}")

if run_comparison:
    with st.spinner("Executando baseline e agente MCP. Isso pode levar alguns minutos..."):
        try:
            response = requests.post(
                f"{api}/api/compare",
                json={"question": question, "repository": repo},
                timeout=480,
            )
            response.raise_for_status()
            result = response.json()
            left, right = st.columns(2)
            with left:
                show_result(result["baseline"], "A — Sem Function Calling")
            with right:
                show_result(result["agent"], "B — Com Function Calling + MCP")

            baseline_tokens = (result["baseline"].get("usage") or {}).get("total_tokens")
            agent_tokens = (result["agent"].get("usage") or {}).get("total_tokens")
            st.divider()
            st.subheader("Comparação de consumo")
            if baseline_tokens is not None and agent_tokens is not None:
                delta = agent_tokens - baseline_tokens
                percent = (delta / baseline_tokens * 100) if baseline_tokens else 0
                metrics = st.columns(3)
                metrics[0].metric("Sem tools", f"{baseline_tokens:,} tokens")
                metrics[1].metric("Com MCP", f"{agent_tokens:,} tokens", delta=f"{delta:+,}")
                metrics[2].metric("Variação do agente", f"{percent:+.1f}%")
                st.caption(
                    "Variação calculada como (com MCP − sem tools) / sem tools. "
                    "Valor negativo indica menor consumo no agente."
                )
            else:
                st.warning("Não foi possível comparar tokens: o provedor não reportou uso em uma das execuções.")
            st.info(result.get("comparison_note", ""))
        except requests.HTTPError:
            st.error(response.text)
        except requests.RequestException as exc:
            st.error(f"Falha ao acessar a API: {exc}")
