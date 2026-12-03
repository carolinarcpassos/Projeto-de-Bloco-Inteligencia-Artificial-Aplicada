# Data Summary Report - IncluaTech (Consolidado CRISP-DM / TDSP)

## 1. Fontes de Dados e Artefatos do Projeto

| Fonte / Artefato | Tipo de Dado | Acesso / Método | Localização / Arquivo | Objetivo e Uso na Aplicação |
| :--- | :--- | :--- | :--- | :--- |
| **Portal Agência Brasil / Notícias PcD** | Não Estruturado (Texto / HTML) — **Dados Reais** | Web Scraping acumulado (`BeautifulSoup` + `requests` e `Selenium`) | `src/coleta_web.py` e `src/coleta_dinamica.py` $\rightarrow$ `data/processed/noticias_pcd.csv` | Capturar e acumular **160 manchetes reais** sobre PcD para análise de termos frequentes, Nuvem de Palavras, classificação BERT e contexto do Assistente ESG. |
| **Base de Colaboradores PcD** | Estruturado (JSON) — **Base Simulada** | API REST (`GET /colaboradores`) com fallback para leitura local | `data/raw/amostra_pcd_uf.json` (**120 registros simulados**) | Alimentar o painel principal com indicadores de colaboradores por setor, modelo de trabalho, acessibilidade e tempo de casa (fins acadêmicos / LGPD). |
| **Upload de Dados do Usuário** | Estruturado (CSV) | Upload dinâmico com validação de encoding (`st.file_uploader`) | Memória da Sessão (`Pandas DataFrame`) | Permitir que gestores de RH façam a carga e validação de novas bases de colaboradores para diagnóstico imediato. |
| **Relatório Consolidado Filtrado** | Estruturado (CSV) | Exportação dinâmica (`st.download_button`) | Gerado sob demanda (`relatorio_incluatech_pcd.csv`) | Permitir a exportação dos dados filtrados no painel para análise externa em planilhas ou relatórios de ESG. |

---

## 2. Pipeline de Processamento e Transformação de Dados

1. **Coleta e Extração Acumulada (`coleta_web.py` e `coleta_dinamica.py`):**
   * Percorre as tags temáticas de Pessoas com Deficiência e Acessibilidade e a editoria de Direitos Humanos da Agência Brasil.
   * Aplica dicionário específico do domínio PcD (43 termos ligados à legislação, tipos de deficiência, neurodivergência e tecnologia assistiva), extraindo exclusivamente o título limpo da matéria (`/noticia/`).
   * Carrega o arquivo `noticias_pcd.csv` existente e realiza acúmulo incremental sem duplicatas, mantendo sincronizados `noticias_pcd.csv` e `noticias_pcd.txt` (totalizando **160 manchetes reais**).

2. **Limpeza e Processamento de Texto (`2_📰_Noticias.py`):**
   * Tokenização limpa via expressão regular (`re.findall`), removendo pontuações e *stopwords*.
   * Contagem de frequência absoluta utilizando `collections.Counter` para gráfico de barras e geração da Nuvem de Palavras via `WordCloud`.

3. **Filtragem, Caching e Gestão de Estado (`1_📊_Indicadores.py`):**
   * Consumo da base simulada de 120 registros via API REST (`GET /colaboradores`) com `@st.cache_data` e fallback local.
   * Agrupamento de filtros por *Setor* e *Modelo de Trabalho* via `st.form` e persistência de setores favoritos via `st.session_state`.

---

## 3. Qualidade, Desafios e Boas Práticas

* **Otimização e Caching:** Utilização do decorator `@st.cache_data` na leitura dos 120 registros simulados, garantindo resposta imediata na interface.
* **Código Defensivo e Tratamento de Exceções:** Validação de encodings (`utf-8-sig`, `utf-8`, `latin-1`) e arquivos vazios no upload de CSV, além de tratamento de `ConnectionError`, `Timeout` e códigos HTTP semânticos (`400`, `422`, `500`, `503`) na API FastAPI.
* **Privacidade e LGPD:** A base interna de colaboradores é declaradamente **simulada** (`data/raw/amostra_pcd_uf.json`, 120 registros sintéticos `PCD-001` a `PCD-120`), sem exposição de dados pessoais reais.

---

## 4. Novas Fontes e Fluxos de Dados (TP3)

### 4.1. Coleta Dinâmica via Selenium (Dados Brutos)
* **Origem:** Raspagem dinâmica da tag de Pessoas com Deficiência do portal Agência Brasil.
* **Arquivo Salvo:** `data/raw/pagina_dinamica.html`
* **Formato:** HTML bruto (snapshot da página carregada via JavaScript).
* **Finalidade:** Base complementar para extração acumulada de manchetes reais (`data/processed/noticias_pcd.csv`).

### 4.2. Endpoints da API REST (FastAPI)
* **Base de Dados Simulada:** `data/raw/amostra_pcd_uf.json` (120 registros).
* **Estrutura dos Dados Trafegados (Schema Pydantic):**
  * `ID` (string): Identificador genérico do colaborador (`PCD-001` a `PCD-120`).
  * `Setor` (string): Setor de atuação (*Tecnologia*, *Financeiro*, *Varejo*, *Saúde*, *Indústria*, *Logística*).
  * `Tipo_Deficiencia` (string): Tipo de deficiência declarada.
  * `Modelo` (string): Modelo de trabalho (*Remoto*, *Híbrido*, *Presencial*).
  * `Tempo_Casa_Meses` (inteiro): Tempo de permanência na empresa em meses.
  * `Acessibilidade` (string): Nível de acessibilidade do posto (*Sim*, *Parcial*, *Não*).
  * `Escolaridade` (string): Grau de instrução do colaborador.
* **Rotas:**
  * `GET /colaboradores`: Retorna os 120 colaboradores simulados em formato JSON.
  * `POST /colaboradores`: Cadastra um novo registro simulado na base JSON.

---

## 5. Consolidação do Ciclo de Dados e Integração com LLMs (TP4 e TP5)

### 5.1. Volumetria e Natureza das Bases Utilizadas
* **Base Interna de Colaboradores PcD (`data/raw/amostra_pcd_uf.json`):** **120 registros estruturados simulados** (`PCD-001` a `PCD-120`, distribuídos equilibradamente em 20 registros por setor), criados exclusivamente para fins acadêmicos e demonstração analítica em conformidade com a LGPD.
  * **Distribuição por Acessibilidade:** 60 colaboradores com acessibilidade plena (`Sim`, 50,0% — retenção média de **26,4 meses**), 35 com acessibilidade parcial (`Parcial`, 29,2% — retenção média de **16,0 meses**) e 25 sem acessibilidade (`Não`, 20,8% — retenção média de **6,5 meses**).
  * **Tempo Médio de Casa Geral:** **19,2 meses**, destacando-se positivamente *Tecnologia* (**25,2 meses**) e *Financeiro* (**24,8 meses**) e criticamente *Indústria* (**15,3 meses**) e *Logística* (**15,7 meses**).
* **Base de Notícias PcD (`data/processed/noticias_pcd.csv`):** **160 manchetes reais acumuladas** via Web Scraping específico do portal Agência Brasil (`src/coleta_web.py` e `src/coleta_dinamica.py`), sem sobrescrita de execuções anteriores.

### 5.2. Pipeline Ponta a Ponta de Ciência de Dados
1. **Coleta (TP2/TP3 + Refinamento Final):** Extração automatizada e acumulada de **160 manchetes reais** sobre PcD da Agência Brasil (`BeautifulSoup` e `Selenium`), integrada à **base simulada de 120 colaboradores** (`data/raw/amostra_pcd_uf.json`) via FastAPI (`GET /colaboradores`).
2. **Enriquecimento Semântico Local (TP4):** Classificação automática das manchetes por meio do modelo BERT multilíngue (`nlptown/bert-base-multilingual-uncased-sentiment`) executado localmente via FastAPI (`POST /processar_texto`), categorizando notícias em *Alerta/Denúncia*, *Neutro/Informativo* ou *Avanço Positivo*.
3. **Síntese Conversacional e Apoio à Decisão (TP5):** Injeção dinâmica das métricas agregadas dos **120 registros simulados** e das **160 manchetes reais** no *System Prompt* do endpoint `POST /chat_esg` (integrado via OpenRouter com modelo `openrouter/free`), permitindo consultas contínuas com memória conversacional por sessão no painel Streamlit (`pages/4_💬_Assistente_ESG.py`).

### 5.3. Principais Insights Extraídos dos Dados do Projeto
* **Correlação entre Acessibilidade e Retenção (Base Simulada):** Colaboradores em postos com acessibilidade plena (`Sim`, média de **26,4 meses**) permanecem mais de quatro vezes mais tempo na empresa do que aqueles em postos sem adaptação (`Não`, média de **6,5 meses**).
* **Panorama Midiático (Dados Reais):** As **160 manchetes reais** acumuladas evidenciam temas centrais como cotas no ensino e no mercado de trabalho, impacto do BPC, acessibilidade urbana/digital e preparação das empresas para inclusão efetiva, alinhados aos ODS 8 e 10.