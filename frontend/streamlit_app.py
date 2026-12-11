import requests
import streamlit as st

st.set_page_config(page_title="Dev Assistant", page_icon="🛠️")
st.title("Dev Assistant")
st.caption("GitHub Issue Triage Specialist · Gemini Function Calling + MCP")

api = st.sidebar.text_input("API", "http://localhost:8000")
repo = st.sidebar.text_input("Repositório", "crgross10/dev-assistant-demo")
question = st.text_area(
    "O que o especialista deve investigar?",
    "Analise as issues abertas, escolha as três mais prioritárias e justifique a classificação.",
)

if st.button("Executar especialista", type="primary"):
    with st.spinner("O especialista está selecionando ferramentas e analisando o GitHub..."):
        try:
            response = requests.post(
                f"{api}/api/ask",
                json={"question": question, "repository": repo},
                timeout=180,
            )
            response.raise_for_status()
            data = response.json()
            st.subheader("Análise do especialista")
            st.markdown(data["answer"])
            st.caption(f"{data.get('specialist')} · {data.get('provider')} · {data.get('model')}")

            with st.expander("Function Calling — ferramentas realmente chamadas", expanded=True):
                calls = data.get("tool_calls", [])
                if calls:
                    for index, call in enumerate(calls, start=1):
                        st.markdown(f"**{index}. {call['tool']}**")
                        st.json(call.get("arguments", {}))
                else:
                    st.info("Nenhuma chamada de ferramenta foi registrada nesta execução.")

            with st.expander("Ferramentas disponíveis via MCP"):
                st.write(data.get("tools_available", []))

            with st.expander("Uso de tokens reportado pelo Gemini"):
                if data.get("usage"):
                    st.json(data["usage"])
                else:
                    st.info("O provedor não reportou métricas nesta resposta.")
        except requests.HTTPError:
            st.error(response.text)
        except requests.RequestException as exc:
            st.error(f"Falha ao acessar a API: {exc}")
