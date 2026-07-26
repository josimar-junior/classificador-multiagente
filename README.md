# 🚀 Classificador de Reclamações Multi-Agente (AWS Bedrock + LangGraph + pgvector)

Aplicação web e backend orquestrado por IA para triagem automática de reclamações, classificação de nível de gravidade, verificação de urgência e busca semântica (RAG) utilizando o catálogo oficial da empresa.

---

## 🏗️ Arquitetura da Solução

O fluxo de processamento funciona em 3 camadas principais:

```
+-----------------------------------------------------------------------------------+
|                                 FRONTEND (Single Page App)                        |
|                                                                                   |
|  [ Aba 1: Atendimento ]                      [ Aba 2: Arquitetura ]               |
|  - Formulário de Reclamação                  - Diagrama de Fluxo Visual           |
|  - Dashboard / Histórico (Badges)            - Explicação Detalhada do Pipeline   |
+------------------------------------------+----------------------------------------+
                                           | HTTP / POST /api/reclamacao
                                           v
+-----------------------------------------------------------------------------------+
|                                 BACKEND (FastAPI + LangGraph)                     |
|                                                                                   |
|                   +-----------------------------------------------+               |
|                   |           LangGraph Workflow State            |               |
|                   +-----------------------+-----------------------+               |
|                                           |                                       |
|                                           v                                       |
|                       +---------------------------------------+                   |
|                       |  Nó 1: Agente RAG (Busca Semântica)   |                   |
|                       +-------------------+-------------------+                   |
|                                           |                                       |
|                                           v                                       |
|                       +---------------------------------------+                   |
|                       |  Nó 2: Agente Classificador (LLM)     |                   |
|                       +-------------------+-------------------+                   |
+-------------------------------------------|---------------------------------------+
                                            |
                    +-----------------------+-----------------------+
                    |                                               |
                    v                                               v
+---------------------------------------+       +---------------------------------------+
|        BASE VETORIAL (pgvector)       |       |           AWS BEDROCK (LLM)           |
|                                       |       |                                       |
|  - PostgreSQL em Container Docker     |       |  - Amazon Titan (Embeddings)          |
|  - Tabela: categorias_atendimento     |       |  - Anthropic Claude 4.5 / Sonnet      |
|  - Ingestão via Titan Embeddings      |       |  - Output Estruturado (Pydantic)      |
+---------------------------------------+       +---------------------------------------+
```

---

## 🛠️ Tecnologias Utilizadas

- **Python 3.10+** & **FastAPI**
- **AWS Bedrock:** Models **Amazon Titan Text Embeddings** e **Anthropic Claude 4.5**.
- **LangGraph:** Orquestração determinística do estado da aplicação e da cadeia multi-agente.
- **PostgreSQL + pgvector (Docker):** Banco de dados vetorial para busca semântica RAG.
- **HTML / CSS / JS Vanilla:** Interface em abas (Tabs) responsiva.

---

## 📁 Estrutura do Projeto

```text
challenge-ia/
├── static/
│   └── index.html               # Frontend Web com Sistema de Abas e Diagrama
├── carregar_embeddings.py        # Script de carga inicial do RAG no pgvector
├── categorias_atendimento.md    # Catálogo de regras de atendimento em Markdown
├── docker-compose.yml           # Configuração do banco pgvector no Docker
├── main.py                      # Servidor FastAPI e Grafo do LangGraph
├── requirements.txt             # Dependências do Python
└── .gitignore                   # Arquivos ignorados no Versionamento Git
```

---

## 🚀 Passo a Passo para Execução

### 1. Clonar o Repositório e Entrar na Pasta

```bash
git clone <URL_DO_SEU_REPOSITORIO>
cd challenge-ia
```

### 2. Subir o PostgreSQL com pgvector no Docker

Garante que o Docker está em execução e rode:

```bash
docker compose up -d
```
*(Isso subirá o contêiner `pgvector-local` com o banco `challenge` na porta `5432`).*

---

### 3. Criar e Ativar o Ambiente Virtual (`venv`)

- **macOS / Linux:**
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

- **Windows (PowerShell):**
  ```powershell
  python -m venv venv
  .\venv\Scripts\Activate.ps1
  ```

---

### 4. Instalar as Dependências

Com o `(venv)` ativo no terminal:

```bash
pip install -r requirements.txt
```

---

### 5. Configurar Credenciais da AWS

Assegure-se de que seu ambiente possui permissão no AWS Bedrock (via AWS CLI ou variáveis de ambiente):

```bash
aws configure
```

---

### 6. Executar a Carga Inicial do RAG (Ingestão de Embeddings)

Popule o banco vetorial com o catálogo de regras:

```bash
python carregar_embeddings.py
```
*Saída esperada:* `✅ RAG carregado no pgvector com sucesso!`

---

### 7. Iniciar a Aplicação FastAPI

```bash
uvicorn main:app --reload
```

---

## 🌐 Acessando a Aplicação Web

Abra o seu navegador e acesse:

- **Interface da Aplicação:** [http://localhost:8000](http://localhost:8000)
- **Documentação Swagger (API):** [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 📊 Navegação pelas Abas

1. **Aba "Atendimento & Dashboard":** Envie uma reclamação e veja em tempo real a classificação, o nível de gravidade (`BAIXO`, `MEDIO`, `ALTO`, `CRITICO`), a tag de `URGENTE` e o resumo gerado pela IA.
2. **Aba "Apresentação da Arquitetura":** Visualize o diagrama ASCII interativo e o fluxo passo a passo de como o RAG e o LangGraph operam na solução.
