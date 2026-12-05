import csv
import json
import os
import uuid
from pathlib import Path
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="IncluaTech | Assistente ESG", page_icon="💬", layout="wide")

BASE_DIR = Path(__file__).resolve().parent.parent
JSON_PATH = BASE_DIR / "data" / "raw" / "amostra_pcd_uf.json"
CSV_NOTICIAS = BASE_DIR / "data" / "processed" / "noticias_pcd.csv"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_MODEL = "openrouter/free"

if "chat_session_id" not in st.session_state:
    st.session_state.chat_session_id = str(uuid.uuid4())[:8]
if "mensagens_chat" not in st.session_state:
    st.session_state.mensagens_chat = [
        {
            "role": "assistant",
            "content": (
                "Olá! Sou o **Assistente Consultivo ESG do IncluaTech** (conectado via OpenRouter). "
                "Tenho acesso aos **120 registros simulados** de retenção/acessibilidade PcD e às **manchetes reais** "
                "coletadas da Agência Brasil. O que você gostaria de analisar hoje?"
            )
        }
    ]


def obter_chave_openrouter(chave_digitada: str) -> str:
    """Prioriza chave digitada, depois st.secrets (Streamlit Cloud) e variável de ambiente."""
    if chave_digitada and chave_digitada.strip():
        return chave_digitada.strip()
    try:
        if "OPENROUTER_API_KEY" in st.secrets:
            return str(st.secrets["OPENROUTER_API_KEY"]).strip()
    except Exception:
        pass
    return os.getenv("OPENROUTER_API_KEY", "").strip()


def consultar_openrouter_direto(pergunta: str, historico: list[dict], chave_api: str) -> tuple[str, list[str]]:
    """Fallback em nuvem (Streamlit Community Cloud) quando a API local localhost:8000 não está ativa."""
    fontes = []
    resumo_colab = "Base simulada indisponível."
    if JSON_PATH.exists():
        registros = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        total = len(registros)
        if total > 0:
            acess_sim = sum(1 for r in registros if r.get("Acessibilidade") == "Sim")
            acess_parc = sum(1 for r in registros if r.get("Acessibilidade") == "Parcial")
            acess_nao = sum(1 for r in registros if r.get("Acessibilidade") == "Não")
            remoto = sum(1 for r in registros if r.get("Modelo") == "Remoto")
            hibrido = sum(1 for r in registros if r.get("Modelo") == "Híbrido")
            media_meses = round(sum(r.get("Tempo Casa (Meses)", 0) for r in registros) / total, 1)
            setores_stats = {}
            for r in registros:
                s = r.get("Setor", "Outros")
                setores_stats.setdefault(s, []).append(r.get("Tempo Casa (Meses)", 0))
            detalhe_setores = "; ".join(
                f"{s}: {len(v)} colab. (média {round(sum(v)/len(v), 1)} meses)"
                for s, v in setores_stats.items()
            )
            resumo_colab = (
                f"Base SIMULADA com {total} colaboradores PcD (fins acadêmicos/LGPD). "
                f"Acessibilidade Plena: {acess_sim}/{total} ({round(acess_sim/total*100, 1)}%); "
                f"Acessibilidade Parcial: {acess_parc}/{total} ({round(acess_parc/total*100, 1)}%); "
                f"Sem Acessibilidade: {acess_nao}/{total} ({round(acess_nao/total*100, 1)}%). "
                f"Trabalho Remoto: {remoto}/{total}; Híbrido: {hibrido}/{total}. "
                f"Tempo médio de casa geral: {media_meses} meses. "
                f"Por setor -> {detalhe_setores}."
            )
            fontes.append("data/raw/amostra_pcd_uf.json (base simulada - 120 registros)")

    resumo_noticias = "Nenhuma notícia raspada disponível."
    if CSV_NOTICIAS.exists():
        with open(CSV_NOTICIAS, "r", encoding="utf-8") as f:
            leitor = list(csv.DictReader(f))
        if leitor:
            manchetes = [row["manchete"] for row in leitor[:25] if row.get("manchete")]
            resumo_noticias = (
                f"Total de {len(leitor)} manchetes REAIS acumuladas via Web Scraping (Agência Brasil): "
                + " | ".join(manchetes)
            )
            fontes.append(f"data/processed/noticias_pcd.csv ({len(leitor)} manchetes reais)")

    system_prompt = (
        "Você é o Assistente Estratégico de Governança ESG e Inclusão PcD da plataforma IncluaTech, "
        "alinhado aos ODS 8 (Meta 8.5) e ODS 10 (Meta 10.2) da Agenda 2030.\n"
        "Use EXCLUSIVAMENTE os dados do projeto abaixo para fundamentar suas respostas, deixando claro "
        "que os dados internos de colaboradores pertencem a uma base simulada de 120 registros e as manchetes são dados reais da Agência Brasil.\n"
        "Responda sempre em português claro, objetivo e com recomendações práticas para equipes de RH.\n\n"
        f"DADOS INTERNOS SIMULADOS DE RH:\n{resumo_colab}\n\nMONITORAMENTO DE MÍDIA REAL (WEB SCRAPING):\n{resumo_noticias}"
    )

    if not chave_api:
        return (
            f"Com base nos dados consolidados do IncluaTech ({', '.join(fontes)}):\n\n"
            f"• **Panorama de Retenção & Acessibilidade (Base Simulada):** {resumo_colab}\n"
            f"• **Contexto de Mídia Real:** {resumo_noticias}\n\n"
            "💡 *Nota:* Configure `OPENROUTER_API_KEY` nos Secrets do Streamlit ou informe sua chave na barra lateral.",
            fontes
        )

    mensagens = [{"role": "system", "content": system_prompt}]
    for turno in historico[1:][-8:]:
        mensagens.append({"role": turno["role"], "content": turno["content"]})
    mensagens.append({"role": "user", "content": pergunta})

    resp = requests.post(
        OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {chave_api}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://incluatech.streamlit.app",
            "X-Title": "IncluaTech ESG Assistant"
        },
        json={"model": OPENROUTER_MODEL, "messages": mensagens, "temperature": 0.3},
        timeout=90
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"], fontes


with st.sidebar:
    st.title("♿ IncluaTech")
    st.caption("Painel de Governança ESG & Inclusão PcD")
    st.divider()

    st.markdown("### 🔑 Configuração OpenRouter")
    api_key_input = st.text_input(
        "OpenRouter API Key (opcional se já estiver em Secrets):",
        type="password",
        placeholder="sk-or-v1-...",
        help="Cole sua chave do OpenRouter (openrouter.ai). Ela não fica salva no repositório."
    )
    st.caption(f"ID da Sessão em Memória: `{st.session_state.chat_session_id}`")

    if st.button("🗑️ Limpar Memória da Conversa", use_container_width=True):
        st.session_state.mensagens_chat = [st.session_state.mensagens_chat[0]]
        try:
            requests.delete(f"http://localhost:8000/chat_esg/{st.session_state.chat_session_id}", timeout=2)
        except Exception:
            pass
        st.rerun()

st.title("💬 Assistente Conversacional ESG & Ciclo de Ciência de Dados")
st.caption("Ciclo completo: Coleta (Scraping Real + JSON Simulado) → Classificação BERT Local → Insights com Memória (OpenRouter)")
st.divider()

st.markdown("### 🔄 Pipeline de Ciência de Dados Integrado")
col1, col2, col3, col4 = st.columns(4)

total_colab = 0
pct_acess = 0.0
media_retencao = 0.0
if JSON_PATH.exists():
    df_colab = pd.DataFrame(json.loads(JSON_PATH.read_text(encoding="utf-8")))
    total_colab = len(df_colab)
    pct_acess = (len(df_colab[df_colab["Acessibilidade"] == "Sim"]) / total_colab) * 100
    media_retencao = df_colab["Tempo Casa (Meses)"].mean()

total_noticias = 0
if CSV_NOTICIAS.exists():
    df_not = pd.read_csv(CSV_NOTICIAS)
    total_noticias = len(df_not)

col1.metric("1. Base Simulada (JSON)", f"{total_colab} Colaboradores", "Dados Sintéticos LGPD")
col2.metric("2. Web Scraping (Real)", f"{total_noticias} Manchetes PcD", "Agência Brasil")
col3.metric("3. Acessibilidade Plena", f"{pct_acess:.1f}%", f"Retenção Média: {media_retencao:.1f}m")
col4.metric("4. Turnos na Memória", f"{len(st.session_state.mensagens_chat) - 1}", "Contexto Ativo")

with st.expander("📊 Ver Gráfico Comparativo de Retenção Média por Setor (Base Simulada — 120 Registros)"):
    if JSON_PATH.exists():
        resumo_setor = (
            df_colab.groupby("Setor", as_index=False)
            .agg(Tempo_Medio_Casa=("Tempo Casa (Meses)", "mean"))
            .round(1)
        )
        st.bar_chart(resumo_setor, x="Setor", y="Tempo_Medio_Casa", sort="-Tempo_Medio_Casa")

st.divider()

st.markdown("### 🤖 Converse com os Dados do Projeto")
st.caption("Experimente perguntar em sequência: 1) *'Quais setores têm menor retenção na base simulada?'* → 2) *'Quais ações de acessibilidade e metas dos ODS 8 e 10 você recomenda para esses setores?'*")

for msg in st.session_state.mensagens_chat:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt_usuario := st.chat_input("Digite sua pergunta sobre inclusão PcD, retenção ou notícias..."):
    st.session_state.mensagens_chat.append({"role": "user", "content": prompt_usuario})
    with st.chat_message("user"):
        st.markdown(prompt_usuario)

    chave_resolvida = obter_chave_openrouter(api_key_input)

    with st.chat_message("assistant"):
        with st.spinner("Consultando bases de dados e histórico da conversa via OpenRouter..."):
            try:
                resp = requests.post(
                    "http://localhost:8000/chat_esg",
                    json={
                        "session_id": st.session_state.chat_session_id,
                        "mensagem": prompt_usuario,
                        "api_key": chave_resolvida or None
                    },
                    timeout=95
                )
                if resp.status_code == 200:
                    dados_resp = resp.json()
                    resposta_texto = dados_resp["resposta"]
                    st.markdown(resposta_texto)
                    st.caption(
                        f"Via FastAPI Local | Fontes: {', '.join(dados_resp['fontes_utilizadas'])} | "
                        f"Memória: {dados_resp['turnos_na_memoria']} mensagens"
                    )
                    st.session_state.mensagens_chat.append({"role": "assistant", "content": resposta_texto})
                else:
                    erro = resp.json().get("detail", "Erro ao consultar o assistente.")
                    st.error(f"Erro {resp.status_code}: {erro}")
            except requests.exceptions.ConnectionError:
                try:
                    resposta_texto, fontes = consultar_openrouter_direto(
                        prompt_usuario, st.session_state.mensagens_chat[:-1], chave_resolvida
                    )
                    st.markdown(resposta_texto)
                    st.caption(
                        f"Via Streamlit Cloud (Execução Direta) | Fontes: {', '.join(fontes)} | "
                        f"Memória na sessão: {len(st.session_state.mensagens_chat)} mensagens"
                    )
                    st.session_state.mensagens_chat.append({"role": "assistant", "content": resposta_texto})
                except Exception as exc_cloud:
                    st.error(f"Erro ao consultar OpenRouter: {exc_cloud}")
            except requests.exceptions.Timeout:
                st.warning("⏳ O modelo gratuito do OpenRouter demorou mais que o esperado. Envie a pergunta novamente.")