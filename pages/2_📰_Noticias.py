import re
from collections import Counter
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import requests
import streamlit as st
from wordcloud import WordCloud

st.set_page_config(page_title="IncluaTech | Notícias", page_icon="📰", layout="wide")

with st.sidebar:
    st.title("♿ IncluaTech")
    st.caption("Painel de Governança ESG & Inclusão PcD")
    st.divider()

BASE_DIR = Path(__file__).resolve().parent.parent
path_noticias_csv = BASE_DIR / "data" / "processed" / "noticias_pcd.csv"

st.title("📰 Monitoramento de Notícias sobre Inclusão PcD")
st.caption("Dados reais capturados e acumulados via Web Scraping do portal Agência Brasil")
st.divider()

df_noticias = pd.DataFrame()

if path_noticias_csv.exists():
    df_noticias = pd.read_csv(path_noticias_csv)
    st.metric("Total de Manchetes PcD Acumuladas", f"{len(df_noticias)} notícias")
    st.dataframe(df_noticias, use_container_width=True, hide_index=True)

    texto_completo = " ".join(df_noticias["manchete"].dropna()).lower()

    stopwords_custom = {
        "sobre", "para", "como", "com", "mais", "pela", "pelo", "entre",
        "esta", "estão", "está", "onde", "qual", "após", "diz", "são",
        "paulo", "das", "dos", "brasil", "agência", "pode", "podem",
        "será", "tem", "têm", "terão", "contra", "lança", "ainda",
        "fala", "quer", "cada", "novo", "nova", "novos", "novas"
    }
    palavras = [
        p for p in re.findall(r"\b[a-záàâãéêíóôõúç]{4,}\b", texto_completo)
        if p not in stopwords_custom
    ]

    col_graph1, col_graph2 = st.columns(2)

    with col_graph1:
        st.markdown("#### 📊 Termos Mais Frequentes na Mídia")
        contagem = Counter(palavras).most_common(10)
        df_chart = pd.DataFrame(contagem, columns=["Palavra", "Frequência"])
        st.bar_chart(df_chart, x="Palavra", y="Frequência", sort="-Frequência")

    with col_graph2:
        st.markdown("#### ☁️ Nuvem de Palavras das Notícias")
        if palavras:
            wordcloud = WordCloud(
                width=600,
                height=350,
                background_color="white",
                collocations=False
            ).generate(" ".join(palavras))
            fig, ax = plt.subplots(figsize=(6, 3.5))
            ax.imshow(wordcloud, interpolation="bilinear")
            ax.axis("off")
            st.pyplot(fig)
else:
    st.info("💡 Nenhuma notícia encontrada em `data/processed/noticias_pcd.csv`. Execute `python src/coleta_web.py` no terminal.")

st.divider()
st.markdown("### 🤖 Analisador Inteligente de Notícias (LLM Local via FastAPI)")

opcoes_manchetes = (
    df_noticias["manchete"].dropna().tolist()
    if not df_noticias.empty
    else ["Cargos de liderança são só 1,5% das vagas para pessoas com deficiência"]
)

manchete_selecionada = st.selectbox(
    "Escolha uma manchete real raspada para testar (ou edite livremente no campo abaixo):",
    options=opcoes_manchetes
)

texto_input = st.text_area(
    "Texto enviado para classificação de impacto ESG (5 a 500 caracteres):",
    value=manchete_selecionada,
    height=100
)

if st.button("Analisar Texto com IA Local", type="primary"):
    with st.spinner("Classificando manchete com o modelo BERT local..."):
        try:
            resp = requests.post(
                "http://localhost:8000/processar_texto",
                json={"texto": texto_input, "fonte": "Agência Brasil"},
                timeout=15
            )
            if resp.status_code == 200:
                dados = resp.json()
                res = dados["resultado"]
                st.success(f"**Classificação IncluaTech:** {res['categoria_incluatech']} (Confiança: {res['confianca']*100:.1f}%)")
                st.info(f"**Interpretação:** {res['resumo_interpretacao']}")
                with st.expander("Ver resposta JSON estruturada (Response Model)"):
                    st.json(dados)
            elif resp.status_code == 422:
                st.warning("⚠️ Erro de validação (422): informe um texto entre 5 e 500 caracteres.")
            else:
                detalhe = resp.json().get("detail", "Erro desconhecido na API.")
                st.error(f"❌ Erro {resp.status_code}: {detalhe}")
        except requests.exceptions.ConnectionError:
            st.warning("🔌 API FastAPI local offline (`http://localhost:8000`). Para testar o modelo BERT local, inicie `uvicorn api.main:app --reload --port 8000` em seu ambiente local.")
        except requests.exceptions.Timeout:
            st.error("⏳ Tempo limite excedido ao aguardar resposta do modelo LLM local.")