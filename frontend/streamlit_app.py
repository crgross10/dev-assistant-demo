import requests
import streamlit as st

st.set_page_config(page_title="Dev Assistant", page_icon="🛠️")
st.title("Dev Assistant")
st.caption("Assistente de engenharia conectado ao GitHub via MCP e Gemini")

api = st.sidebar.text_input("API", "http://localhost:8000")
repo = st.sidebar.text_input("Repositório", "crgross10/dev-assistant-demo")
question = st.text_area("Pergunta", "Analise as issues abertas e sugira três prioridades.")

if st.button("Consultar", type="primary"):
    with st.spinner("Consultando GitHub MCP e Gemini..."):
        try:
            response = requests.post(
                f"{api}/api/ask",
                json={"question": question, "repository": repo},
                timeout=180,
            )
            response.raise_for_status()
            data = response.json()
            st.markdown(data["answer"])
            st.caption(f"{data.get('provider')} · {data.get('model')}")
            st.write("Ferramentas disponibilizadas pelo MCP")
            st.code("\n".join(data.get("tools_available", [])) or "Nenhuma")
            st.write("Uso reportado pelo modelo")
            if data.get("usage"):
                st.json(data["usage"])
            else:
                st.info("O provedor não reportou métricas de tokens nesta resposta.")
        except requests.HTTPError:
            st.error(response.text)
        except requests.RequestException as exc:
            st.error(f"Falha ao acessar a API: {exc}")
