# 🚀 Classificador de Reclamações Multi-Agente (AWS Bedrock + LangGraph + pgvector)

Aplicação web e backend orquestrado por IA para classificação automática, triagem de urgência e análise de reclamações de clientes em tempo real.

---

## 🛠️ Tecnologias Utilizadas

- **Python 3.10+** & **FastAPI**
- **AWS Bedrock:** Processamento LLM (*Anthropic Claude 3*) e Geração de Embeddings (*Amazon Titan*).
- **LangGraph:** Orquestração da cadeia multi-agentes e controle do estado da aplicação.
- **PostgreSQL + pgvector (Docker):** Banco de dados vetorial local para busca semântica (RAG) do catálogo de categorias.
- **Frontend Web (Single Page App):** Interface HTML/CSS/JS em sistema de **Tabs (Abas)** com formulário, dashboard de métricas e apresentação interativa da arquitetura.

---

## 💻 Estrutura da Interface Web (Sistema de Abas)

A aplicação web conta com navegação via **Tabs (Abas)** para organizar a experiência do usuário e a apresentação do projeto:

- **Aba 1: Atendimento & Reclamações**
  - **Campo de Entrada:** Formulário com campo de texto livre (`textarea`) para envio da reclamação pelo cliente.
  - **Lista / Dashboard:** Exibição dinâmica em cards/tabela das reclamações já processadas, destacando *Badges* coloridos por **Nível de Gravidade** (`BAIXO`, `MEDIO`, `ALTO`, `CRITICO`) e tags de **Urgência**.

- **Aba 2: Apresentação da Arquitetura**
  - **Diagrama de Fluxo:** Representação visual estilizada da solução do desafio.
  - **Explicação Passo a Passo:** Detalhamento do papel do **AWS Bedrock**, do **LangGraph** e do **pgvector** na pipeline.

---

## 🐳 Inicialização do Banco Vetorial (pgvector via Docker)

Para rodar o PostgreSQL localmente já configurado com a extensão `pgvector`, execute o comando abaixo no seu terminal:

```bash
docker run -d \
  --name pgvector-local \
  -e POSTGRES_DB=meu_banco \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -p 5432:5432 \
  pgvector/pgvector:pg16