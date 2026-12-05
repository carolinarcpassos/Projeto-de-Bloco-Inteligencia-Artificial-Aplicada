import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="IncluaTech | Ingestão e API", page_icon="📥", layout="wide")

with st.sidebar:
    st.title("♿ IncluaTech")
    st.caption("Painel de Governança ESG & Inclusão PcD")
    st.divider()

st.title("📥 Ingestão de Dados & Integração com API")
st.divider()

st.markdown("### 1. Serviço de Upload e Validação de Dados Internos")
arquivo_upload = st.file_uploader("Selecione um arquivo CSV com novos registros:", type=["csv"])

if arquivo_upload is not None:
    df_uploaded = None
    for enc in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            arquivo_upload.seek(0)
            df_uploaded = pd.read_csv(arquivo_upload, encoding=enc)
            break
        except UnicodeDecodeError:
            continue
        except Exception as e:
            st.error(f"Erro ao processar o arquivo enviado: {e}")
            break

    if df_uploaded is not None:
        if df_uploaded.empty:
            st.warning("⚠️ O arquivo CSV enviado está vazio. Envie um arquivo com cabeçalho e ao menos 1 linha.")
        else:
            st.success(f"Arquivo carregado com sucesso! ({len(df_uploaded)} registros identificados)")
            st.dataframe(df_uploaded.head(10), use_container_width=True, hide_index=True)

csv_exemplo = (
    "ID,Setor,Tipo Deficiência,Modelo,Tempo Casa (Meses),Acessibilidade,Escolaridade\n"
    "PCD-121,Tecnologia,Visual,Remoto,24,Sim,Superior Completo\n"
    "PCD-122,Logística,Física/Motora,Presencial,6,Não,Médio Completo\n"
)
st.download_button(
    "📄 Baixar CSV de Exemplo para Teste de Upload",
    data=csv_exemplo,
    file_name="exemplo_colaboradores_pcd.csv",
    mime="text/csv"
)

st.divider()

st.markdown("### 2. Integração via API REST (FastAPI & LLM Local)")
st.write("""
A aplicação possui um serviço autônomo de **API REST** desenvolvido em FastAPI para consulta/envio de registros da base simulada (`data/raw/amostra_pcd_uf.json` — 120 registros) e análise inteligente de textos com modelos LLM.

* **URL Local do Servidor:** `http://localhost:8000`
* **Documentação Interativa (Swagger UI):** [Acessar /docs](http://localhost:8000/docs)
* **Rotas Disponíveis:**
  * `GET /`: Verifica o status da API e se o modelo LLM local está carregado na memória.
  * `GET /colaboradores`: Consulta toda a base simulada de colaboradores PcD (120 registros).
  * `POST /colaboradores`: Registra um novo colaborador na base JSON simulada.
  * `POST /processar_texto`: Processa manchetes ou textos sobre inclusão PcD utilizando o modelo BERT local (`nlptown/bert-base-multilingual-uncased-sentiment`) e retorna a classificação de impacto ESG validada via *Response Model*.
  * `POST /chat_esg` e `DELETE /chat_esg/{session_id}`: Assistente conversacional ESG com memória de sessão via OpenRouter e *grounding* nos dados simulados de RH e nas notícias reais raspadas.
""")

if st.button("Verificar Status da API e do Modelo LLM"):
    try:
        resp = requests.get("http://localhost:8000/", timeout=5)
        if resp.status_code == 200:
            info = resp.json()
            if info.get("llm_carregado"):
                st.success("✅ API online e modelo LLM local carregado com sucesso!")
            else:
                st.warning("⚠️ API online, mas o modelo LLM não está carregado (erro 503 será retornado nas análises). Execute `python src/baixar_modelo.py`.")
        else:
            st.error(f"❌ A API respondeu com status inesperado: {resp.status_code}")
    except requests.exceptions.ConnectionError:
        st.error("🔌 Não foi possível conectar em `http://localhost:8000`. Certifique-se de rodar o Uvicorn no terminal.")

st.info("💡 **Dica:** Execute `uvicorn api.main:app --reload --port 8000` em outro terminal para deixar a API acessível localmente.")