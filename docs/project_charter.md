# Project Charter - IncluaTech (Inclusão PcD no Mercado de Trabalho)

## 1. Visão Geral
* **Nome do Projeto:** IncluaTech - Observatório de Inclusão PcD no Mercado de Trabalho
* **Pergunta Afiada (Sharp Question):** Quais setores econômicos e modelos de trabalho apresentam os maiores déficits de retenção e acessibilidade para pessoas com deficiência (PcD), e como o monitoramento de mídia recente e a gestão de dados internos podem subsidiar decisões estratégicas de RH/ESG?
* **Público-Alvo:** Equipes de Recursos Humanos, Gestores de ESG/Diversidade, Lideranças Corporativas e Profissionais PcD.
* **Cientista de Dados / Desenvolvedora:** Carolina Ramos da Costa Passos.

## 2. Metas e Indicadores de Sucesso (SMART)
* **Entrega Técnica:** Aplicação web analítica interativa multipáginas no Streamlit integrada à API REST FastAPI, contemplando:
  * Ingestão automatizada e acumulada de **160 manchetes reais** sobre PcD via Web Scraping (`src/coleta_web.py` e `src/coleta_dinamica.py` $\rightarrow$ `data/processed/noticias_pcd.csv`).
  * Consumo de **120 registros simulados** de colaboradores PcD (`data/raw/amostra_pcd_uf.json`, declarados como base sintética para fins acadêmicos em conformidade com a LGPD) via API REST (`GET /colaboradores`).
  * Processamento de linguagem natural para termos frequentes e Nuvem de Palavras (`WordCloud`).
  * Classificação local de sentimento ESG com BERT multilíngue (`POST /processar_texto`) e assistente conversacional com memória de sessão via OpenRouter (`POST /chat_esg`).
* **Impacto de Negócio:** Reduzir o tempo de diagnóstico de aderência ESG/ODS para equipes de RH e fornecer monitoramento contínuo do ecossistema de inclusão PcD.

## 3. Enquadramento ESG & ODS
* **ODS 8:** Trabalho Decente e Crescimento Econômico (Meta 8.5 - Alcançar o emprego pleno e produtivo e trabalho decente para todas as pessoas, incluindo pessoas com deficiência).
* **ODS 10:** Redução das Desigualdades (Meta 10.2 - Empoderar e promover a inclusão social, econômica e política de todos, independentemente de deficiência).

## 4. Arquitetura de IA Generativa, OpenRouter & Prompt Engineering
* **Infraestrutura LLM Conversacional (OpenRouter — `openrouter/free`):** Integrada à solução na TP5 por meio do endpoint `POST /chat_esg` (`api/main.py`) e da interface `pages/4_💬_Assistente_ESG.py`, com armazenamento de histórico de conversação por `session_id` em memória (`historico_conversas`) e fallback direto via `st.secrets` para publicação em nuvem.
* **Engenharia de System Prompt (Grounding e Restrição de Escopo):** O *System Prompt* define o papel de *Assistente Estratégico de Governança ESG e Inclusão PcD da plataforma IncluaTech*, vincula explicitamente a análise às metas **ODS 8 (Meta 8.5)** e **ODS 10 (Meta 10.2)** da Agenda 2030 e restringe a geração **exclusivamente** aos indicadores consolidados da base simulada de 120 colaboradores (`data/raw/amostra_pcd_uf.json`) e às **160 manchetes reais** coletadas da Agência Brasil (`data/processed/noticias_pcd.csv`), prevenindo alucinações.
* **Modelo LLM Embarcado Localmente (Execução Offline):** `nlptown/bert-base-multilingual-uncased-sentiment` (arquitetura BERT multilíngue), carregado offline via `transformers` (`local_files_only=True`) para classificação de sentimento e impacto ESG das notícias PcD.
* **Ferramentas de Apoio ao Desenvolvimento:** Gemini (Google AI) e NotebookLM (Google) para suporte na estruturação de código Python/Streamlit/FastAPI e síntese de material didático.

## 5. Riscos e Mitigações
* **Risco 1:** Indisponibilidade de portais públicos ou captura de notícias fora do escopo PcD durante o Web Scraping.
  * **Mitigação:** Filtro léxico específico e abrangente voltado à temática PcD, paginação nas tags dedicadas da Agência Brasil, acúmulo incremental em `data/processed/noticias_pcd.csv` (sem sobrescrever coletas anteriores) e tratamento de exceções com `try...except`.
* **Risco 2:** Exposição de dados pessoais sensíveis de colaboradores PcD (LGPD).
  * **Mitigação:** Uso declarado de base de dados simulada (`data/raw/amostra_pcd_uf.json`, 120 registros anonimizados com identificadores `PCD-001` a `PCD-120`).
* **Risco 3:** Indisponibilidade do servidor local FastAPI durante acesso online no Streamlit Community Cloud.
  * **Mitigação:** Execução híbrida na página `4_💬_Assistente_ESG.py` e leitura direta de `data/raw/amostra_pcd_uf.json` como fallback automático.

## 6. Arquitetura de Evolução com LLMs
Os dados coletados e estruturados nas etapas anteriores viabilizam as seguintes capacidades de IA na aplicação:
* **Classificação de Sentimentos e Impacto ESG (Implementado na TP4):** Categorização automática do tom das manchetes de notícias (`noticias_pcd.csv`) entre alerta/denúncia, informativo neutro e avanço positivo via modelo BERT local (`POST /processar_texto`).
* **Memória Conversacional e Assistente ESG via OpenRouter (Implementado na TP5):** Assistente consultivo com gerenciamento de histórico por sessão (`POST /chat_esg` e `DELETE /chat_esg/{session_id}`), injeção dinâmica de contexto (*grounding* nos 120 registros simulados e nas 160 manchetes reais) e *System Prompt* alinhado aos ODS 8 e 10.

## 7. Cronograma de Evolução
* **Fase 1 (TP1):** Definição do escopo, Project Charter inicial, Data Summary Report preliminar e App Demo básico em Streamlit.
* **Fase 2 (TP2):** Implementação de Web Scraping, filtros interativos com formulário, persistência de estado (`session_state`), geração de nuvem de palavras, caching, upload/download de dados e atualização da documentação técnica.
* **Fase 3 (TP3):** Reestruturação da aplicação em ambiente multipáginas (`pages/`), criação de API REST com FastAPI (endpoints `GET` e `POST`), implementação de Web Scraping dinâmico com Selenium e consolidação do repositório modular.
* **Fase 4 (TP4):** Seleção documentada do modelo LLM local (`docs/escolha_do_modelo.md`), script de cache offline (`src/baixar_modelo.py`), integração do BERT multilíngue na rota `POST /processar_texto` com `Response Models` Pydantic e tratamento robusto de exceções HTTP (`400`, `422`, `500`, `503`), além da integração com a interface Streamlit.
* **Fase 5 (TP5 — Implementado e Consolidado):** Implementação de **Memória Conversacional e Prompt Engineering via OpenRouter** (`POST /chat_esg`), refinamento do filtro específico de Web Scraping PcD com acúmulo histórico (**160 manchetes reais**), expansão e declaração explícita da **base simulada de 120 colaboradores** (`data/raw/amostra_pcd_uf.json`) e implantação online no Streamlit Community Cloud.