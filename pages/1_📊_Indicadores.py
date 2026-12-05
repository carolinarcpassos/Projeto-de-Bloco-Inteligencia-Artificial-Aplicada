import json
from pathlib import Path
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="IncluaTech | Indicadores", page_icon="📊", layout="wide")

BASE_DIR = Path(__file__).resolve().parent.parent
JSON_PATH = BASE_DIR / "data" / "raw" / "amostra_pcd_uf.json"
API_URL = "http://localhost:8000/colaboradores"

if "setores_favoritos" not in st.session_state:
    st.session_state.setores_favoritos = []


@st.cache_data(ttl=60)
def carregar_dados_colaboradores() -> tuple[pd.DataFrame, str]:
    """Consome a rota GET /colaboradores da FastAPI com fallback para data/raw/amostra_pcd_uf.json."""
    try:
        resp = requests.get(API_URL, timeout=2)
        if resp.status_code == 200:
            return pd.DataFrame(resp.json()), "API REST FastAPI (GET /colaboradores → amostra_pcd_uf.json)"
    except requests.RequestException:
        pass

    if JSON_PATH.exists():
        dados = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        return pd.DataFrame(dados), "Arquivo Estruturado Local (data/raw/amostra_pcd_uf.json)"

    return pd.DataFrame(), "Fonte não encontrada"


df_dados, fonte_ativa = carregar_dados_colaboradores()

with st.sidebar:
    st.title("♿ IncluaTech")
    st.caption("Painel de Governança ESG & Inclusão PcD")
    st.divider()

    if not df_dados.empty:
        with st.form("form_filtros_interativos"):
            st.markdown("### ⚙️ Filtros do Painel")
            setores_disponiveis = df_dados["Setor"].unique().tolist()
            setores_sel = st.multiselect(
                "Filtrar por Setor de Trabalho:", setores_disponiveis, default=setores_disponiveis
            )

            modelos_disponiveis = df_dados["Modelo"].unique().tolist()
            modelos_sel = st.multiselect(
                "Filtrar por Modelo de Trabalho:", modelos_disponiveis, default=modelos_disponiveis
            )

            st.form_submit_button("Aplicar Filtros")

        st.divider()
        st.markdown("### ⭐ Favoritar Sessão")
        setor_fav = st.selectbox("Escolha um Setor para favoritar:", setores_disponiveis)
        if st.button("Favoritar Setor"):
            if setor_fav not in st.session_state.setores_favoritos:
                st.session_state.setores_favoritos.append(setor_fav)
                st.success(f"Setor {setor_fav} adicionado aos favoritos!")

        if st.session_state.setores_favoritos:
            st.write("**Seus favoritos:**", ", ".join(st.session_state.setores_favoritos))

st.title("📊 Indicadores de Impacto & Governança PcD")
st.warning(
    f"⚠️ **Declaração de Base Simulada:** Os **{len(df_dados)} registros** de colaboradores analisados nesta página "
    f"pertencem a uma **base de dados simulada** (`data/raw/amostra_pcd_uf.json`), elaborada exclusivamente para "
    f"fins acadêmicos e demonstração analítica em conformidade com a LGPD. **Fonte ativa:** `{fonte_ativa}`."
)
st.divider()

if not df_dados.empty:
    df_filtrado = df_dados[
        (df_dados["Setor"].isin(setores_sel)) &
        (df_dados["Modelo"].isin(modelos_sel))
    ]

    total_registros = len(df_filtrado)

    if total_registros > 0:
        remoto_hibrido = len(df_filtrado[df_filtrado["Modelo"].isin(["Remoto", "Híbrido"])])
        acessivel_pleno = len(df_filtrado[df_filtrado["Acessibilidade"] == "Sim"])
        media_permanencia = df_filtrado["Tempo Casa (Meses)"].mean()

        pct_flexivel = (remoto_hibrido / total_registros) * 100
        pct_acessivel = (acessivel_pleno / total_registros) * 100

        col_m1, col_m2, col_m3, col_m4 = st.columns(4)
        col_m1.metric(label="Total de Registros (Simulados)", value=f"{total_registros} Colaboradores")
        col_m2.metric(label="Trabalho Flexível", value=f"{pct_flexivel:.1f}%")
        col_m3.metric(label="Acessibilidade Plena", value=f"{pct_acessivel:.1f}%")
        col_m4.metric(label="Tempo Médio de Casa", value=f"{media_permanencia:.1f} Meses")

        st.divider()

        col_g1, col_g2 = st.columns(2)

        with col_g1:
            st.subheader("⏱️ Retenção por Setor (Meses)")
            retencao_setor = (
                df_filtrado.groupby("Setor", as_index=False)["Tempo Casa (Meses)"]
                .mean()
                .round(1)
            )
            st.bar_chart(retencao_setor, x="Setor", y="Tempo Casa (Meses)", sort="-Tempo Casa (Meses)")

        with col_g2:
            st.subheader("♿ Retenção por Acessibilidade (Meses)")
            retencao_acess = (
                df_filtrado.groupby("Acessibilidade", as_index=False)["Tempo Casa (Meses)"]
                .mean()
                .round(1)
            )
            st.bar_chart(retencao_acess, x="Acessibilidade", y="Tempo Casa (Meses)", sort="-Tempo Casa (Meses)")

        st.divider()

        st.markdown("### 📊 Amostra Simulada de Colaboradores PcD")
        tab_tabela, tab_json = st.tabs(["📋 Tabela Interativa", "🔍 Estrutura JSON"])
        with tab_tabela:
            st.dataframe(df_filtrado, use_container_width=True, hide_index=True)
        with tab_json:
            st.json(df_filtrado.to_dict(orient="records"))

        st.markdown("#### 📤 Exportar Relatório Personalizado")
        csv_export = df_filtrado.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="💾 Baixar Dados Filtrados (CSV)",
            data=csv_export,
            file_name="relatorio_incluatech_pcd.csv",
            mime="text/csv"
        )
    else:
        st.warning("Nenhum registro encontrado para a combinação de filtros selecionada.")