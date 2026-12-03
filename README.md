# IncluaTech: Painel de Monitoramento e Inteligência ESG para Inclusão PcD

## 1. Identificação do Problema de Negócio

### Definição do Problema
Apesar da Lei de Cotas (Lei nº 8.213/1991) no Brasil, as empresas frequentemente enfrentam dificuldades para atrair, integrar e reter talentos com deficiência (PcD). Por outro lado, profissionais PcD enfrentam barreiras de acessibilidade física, digital e organizacional. Há escassez de análises integradas sobre retenção, acessibilidade real e monitoramento de mídia sobre o tema.

### Metas e Indicadores de Sucesso (KPIs)
* **Meta Principal:** Desenvolver uma aplicação analítica multipáginas com IA para diagnosticar o nível de inclusão PcD e subsidiar decisões de RH e governança ESG.
* **Indicadores de Sucesso (KPIs):**
  1. **Taxa de Acessibilidade Plena:** Proporção de colaboradores em postos totalmente adaptados (`Sim`).
  2. **Índice de Retenção (Tempo Médio de Casa):** Medição da permanência dos colaboradores PcD por setor, modelo de trabalho e nível de acessibilidade.
  3. **Monitoramento Midiático PcD:** Volume acumulado e polaridade ESG de notícias reais sobre inclusão e direitos PcD.

### Alinhamento aos Objetivos de Desenvolvimento Sustentável (ODS)
* **ODS 8: Trabalho Decente e Crescimento Econômico** (Meta 8.5: Emprego pleno e produtivo e trabalho decente para todas as pessoas, incluindo pessoas com deficiência).
* **ODS 10: Redução das Desigualdades** (Meta 10.2: Promover a inclusão social, econômica e política de todos).

**Justificativa:** Promover a inclusão PcD combate a exclusão socioeconômica, reduz desigualdades e impulsiona o pilar Social (S) da governança ESG.

### Público-Alvo
* Equipes de RH e Gestores de ESG/Diversidade.
* Candidatos e Profissionais PcD
* Órgãos do Terceiro Setor e Gestores Públicos.

---

## 2. Organização do Projeto (CRISP-DM e TDSP)

1. **Entendimento do Negócio (*Business Understanding / Project Charter*):** Definição da pergunta afiada, métricas ESG/ODS 8 e 10 e arquitetura LLM (`docs/project_charter.md`).
2. **Entendimento dos Dados (*Data Acquisition and Understanding*):** Coleta acumulada de **160 manchetes reais** via Web Scraping (Agência Brasil) e integração com **120 registros simulados** de colaboradores PcD (`docs/data_summary_report.md`).
3. **Preparação dos Dados (*Data Preparation*):** Filtragem léxica específica para PcD, limpeza de texto/stopwords, estruturação JSON e validação via Pydantic.
4. **Modelagem e Aplicação (*Modeling / App Dev & LLMs*):** Interface multipáginas Streamlit (`pages/`), API REST FastAPI (`api/main.py`), classificador BERT local (`nlptown/bert-base-multilingual-uncased-sentiment`) e Assistente Conversacional ESG com memória via OpenRouter (`openrouter/free`).
5. **Implantação (*Deployment*):** Versionamento completo no GitHub e disponibilização online via Streamlit Community Cloud.

---

## 3. Estrutura do Repositório e Bases de Dados

* **Base de Notícias Reais (`data/processed/noticias_pcd.csv`):** **160 manchetes reais** coletadas e acumuladas via Web Scraping específico sobre inclusão PcD no portal Agência Brasil.
* **Base de Colaboradores Simulada (`data/raw/amostra_pcd_uf.json`):** **120 registros simulados** de colaboradores PcD (`PCD-001` a `PCD-120`), elaborados exclusivamente para fins acadêmicos e demonstração analítica em conformidade com a LGPD.

```text
Projeto-de-Bloco-Inteligencia-Artificial-Aplicada/
├── api/                         # Serviço de API REST (FastAPI + LLMs)
│   └── main.py                  # Endpoints CRUD, BERT local (/processar_texto) e Chat ESG (/chat_esg)
├── data/                        # Armazenamento de dados
│   ├── processed/               # Dados reais processados (noticias_pcd.csv, noticias_pcd.txt)
│   └── raw/                     # Base simulada (amostra_pcd_uf.json - 120 reg.) e HTML bruto (pagina_dinamica.html)
├── docs/                        # Artefatos CRISP-DM / TDSP e evidências visuais
│   ├── prints/                  # Capturas de tela do painel e resposta real do assistente LLM
│   ├── data_summary_report.md   # Relatório sumário dos dados e volumetria utilizada
│   ├── escolha_do_modelo.md     # Critérios de seleção e justificativa do modelo BERT local
│   ├── integracao_llm_api.md    # Arquitetura da API, Response Models e matriz de erros HTTP
│   └── project_charter.md       # Project Charter com escopo, OpenRouter, System Prompt e cronograma
├── pages/                       # Páginas do ecossistema multipáginas Streamlit
│   ├── 1_📊_Indicadores.py      # Dashboard analítico da base simulada (120 colaboradores via API/JSON)
│   ├── 2_📰_Noticias.py         # Visualizações de scraping real, WordCloud e classificador BERT local
│   ├── 3_📥_Ingestao_e_API.py   # Upload defensivo de CSV, documentação e status da API
│   └── 4_💬_Assistente_ESG.py   # Dashboard final com pipeline integrado e chat ESG com memória (OpenRouter)
├── src/                         # Scripts de raspagem e cache offline de modelo
│   ├── baixar_modelo.py         # Download prévio do modelo HuggingFace para o cache local
│   ├── coleta_dinamica.py       # Automação de coleta acumulada com Selenium
│   └── coleta_web.py            # Raspagem de dados web acumulada com BeautifulSoup
├── Home.py                      # Aplicação principal (Home Page)
├── README.md                    # Documentação geral do repositório
└── requirements.txt             # Dependências e bibliotecas do projeto
```


---

## 4. Como Executar o Projeto Localmente

Siga as instruções abaixo para configurar o ambiente virtual, instalar as dependências e executar a aplicação em sua máquina.

### Pré-requisitos
* **Python 3.10+** instalado.
* Gerenciador de pacotes **pip** atualizado.
* Google Chrome instalado (necessário para a execução do Selenium WebDriver).
* Chave de API gratuita do OpenRouter (https://openrouter.ai) para ativar as respostas generativas completas no Assistente ESG (caso não seja informada, a aplicação opera em modo analítico de contingência usando os dados locais).

### Passo a Passo de Instalação e Execução

1. **Clonar o repositório:**
   ```bash
   git clone [https://github.com/carolinarcpassos/Projeto-de-Bloco-Inteligencia-Artificial-Aplicada.git](https://github.com/carolinarcpassos/Projeto-de-Bloco-Inteligencia-Artificial-Aplicada.git)
   cd Painel_ODS

2. **Criar e ativar o ambiente virtual:**

python -m venv .venv

- No Linux/macOS: 
source .venv/bin/activate

- No Windows (PowerShell): 
.venv\Scripts\Activate.ps1

3. **Instalar as dependências:**

pip install -r requirements.txt

4. **Atualizar a coleta acumulada de notícias PcD (opcional — a base acumulada com 160 manchetes já acompanha o repositório):**

python src/coleta_web.py

5. **Baixar o modelo LLM para o cache local (executar uma vez com internet):**

python src/baixar_modelo.py

6. **Executar o serviço de API REST + LLM Local (FastAPI - Terminal 1):**

uvicorn api.main:app --reload --port 8000

Documentação interativa (Swagger UI): http://localhost:8000/docs

Principais rotas disponíveis:

   GET /: Verifica saúde da API e status de carregamento do modelo LLM.

   GET /colaboradores e POST /colaboradores: Consulta e cadastro de colaboradores PcD.

   POST /processar_texto: Classifica o sentimento e o impacto ESG de manchetes/textos sobre inclusão PcD rodando 100% localmente (local_files_only=True).

   POST /chat_esg e DELETE /chat_esg/{session_id}: Assistente conversacional ESG com memória de sessão via OpenRouter e grounding automático nos dados internos e raspados.

7. **Executar a aplicação Streamlit (Painel Multipáginas):**

streamlit run home.py
Acesse no navegador: http://localhost:8501

Na página 💬 Assistente ESG, insira sua OpenRouter API Key na barra lateral e interaja com o chat para obter análises contextualizadas sobre retenção, acessibilidade e notícias PcD.

---

## 5. Evidências do Painel e Resposta Real do Assistente ESG

Painel de Indicadores (Base Simulada — 120 registros via API/JSON)

Monitoramento de Notícias Reais Acumuladas (160 manchetes via Web Scraping + BERT Local)

Assistente Conversacional ESG (OpenRouter) com Resposta Real sobre os Dados


---

## 6. Declaração de Uso de Ferramentas de Inteligência Artificial

Em conformidade com as diretrizes acadêmicas do projeto sobre o uso transparente de IA Generativa, declara-se a utilização das seguintes ferramentas como apoio ao desenvolvimento e estudos:

1. **Gemini 2.5 Flash / Gemini 2.0 (Google AI):**
   * **Aplicação:** Assistente de código e arquitetura.
   * **Finalidade:** Suporte na estruturação do ambiente multipáginas (pages/), desenvolvimento de endpoints REST com FastAPI e Pydantic (Response Models e exceções HTTP), integração local de modelo HuggingFace (transformers / torch), automação de raspagem dinâmica com Selenium (coleta_dinamica.py), refatoração do layout da barra lateral, geração da nuvem de palavras (WordCloud) implementação da memória conversacional e Prompt Engineering no assistente ESG, além da padronização dos artefatos TSDP e commits semânticos.

2. **OpenRouter (openrouter/free):**
   * **Aplicação:** Infraestrutura de inferência LLM integrada à aplicação na TP5.
   * **Finalidade:** Infraestrutura de inferência LLM integrada à aplicação (POST /chat_esg e pages/4_💬_Assistente_ESG.py), sintetizando os 120 registros simulados de RH e as 160 manchetes reais raspadas com memória conversacional por sessão e restrição via System Prompt aos ODS 8 e 10.

3. **HuggingFace Transformers (`nlptown/bert-base-multilingual-uncased-sentiment`):**
   * **Aplicação:** Modelo de NLP/LLM embarcado localmente na aplicação na TP4 (`api/main.py` — rota `POST /processar_texto`).
   * **Finalidade:** Execução offline (`local_files_only=True`) de modelo BERT multilíngue para classificação de sentimento e impacto ESG das manchetes reais coletadas sobre inclusão PcD.

4. **NotebookLM (Google):**
   * **Aplicação:** Ambiente de estudo e síntese de conhecimento.
   * **Finalidade:** Análise, organização de notas e fixação dos conceitos teóricos contidos nas ementas, materiais da disciplina e documentações técnicas do projeto.