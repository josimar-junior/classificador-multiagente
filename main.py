import uuid
from typing import List, TypedDict
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from langchain_aws import ChatBedrock, BedrockEmbeddings
from langchain_postgres.vectorstores import PGVector
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, START, END

# --- Modelos de Dados Pydantic ---
class ReclamacaoRequest(BaseModel):
    texto: str

class ResultadoAnalise(BaseModel):
    id: str
    categoria: str = Field(description="Nome ou código da categoria identificada")
    nivel: str = Field(description="BAIXO, MEDIO, ALTO ou CRITICO")
    urgente: bool = Field(description="True se for urgente, False caso contrário")
    resumo: str = Field(description="Resumo conciso da queixa e justificativa")

# --- Banco em Memória para a Lista do Dashboard ---
historico_reclamacoes: List[dict] = []

# --- Conexões Bedrock & pgvector ---
CONNECTION_STRING = "postgresql+psycopg2://postgres:postgres@localhost:5432/challenge"
COLLECTION_NAME = "categorias_atendimento"

llm = ChatBedrock(
    model_id="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
    model_kwargs={"temperature": 0.1}
)

embeddings = BedrockEmbeddings(model_id="amazon.titan-embed-text-v1")

vectorstore = PGVector(
    embeddings=embeddings,
    collection_name=COLLECTION_NAME,
    connection=CONNECTION_STRING
)

# --- Grafo Multi-Agente (LangGraph) ---
class AgentState(TypedDict):
    texto_usuario: str
    contexto_rag: str
    resultado: dict

def agente_rag(state: AgentState) -> dict:
    docs = vectorstore.similarity_search(state["texto_usuario"], k=2)
    contexto = "\n\n".join([doc.page_content for doc in docs])
    return {"contexto_rag": contexto}

def agente_classificador(state: AgentState) -> dict:
    llm_estruturado = llm.with_structured_output(ResultadoAnalise)
    
    prompt = f"""Você é um especialista em triagem de atendimento ao cliente.
Analise a reclamação do usuário com base EXCLUSIVAMENTE no catálogo oficial fornecido.

CATÁLOGO OFICIAL (RAG):
{state['contexto_rag']}

RECLAMAÇÃO DO CLIENTE:
"{state['texto_usuario']}"

Classifique e determine o nível de gravidade e urgência.
"""
    resposta: ResultadoAnalise = llm_estruturado.invoke([HumanMessage(content=prompt)])
    
    resultado_dict = resposta.model_dump()
    resultado_dict["id"] = str(uuid.uuid4())[:8]
    return {"resultado": resultado_dict}

# Construção do Grafo
workflow = StateGraph(AgentState)
workflow.add_node("rag", agente_rag)
workflow.add_node("classificador", agente_classificador)
workflow.add_edge(START, "rag")
workflow.add_edge("rag", "classificador")
workflow.add_edge("classificador", END)
app_langgraph = workflow.compile()

# --- Servidor FastAPI ---
app = FastAPI(title="Classificador de Reclamações")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/reclamacao")
def processar_reclamacao(req: ReclamacaoRequest):
    estado_inicial = {"texto_usuario": req.texto, "contexto_rag": "", "resultado": {}}
    saida = app_langgraph.invoke(estado_inicial)
    resultado = saida["resultado"]
    resultado["texto_original"] = req.texto
    
    historico_reclamacoes.insert(0, resultado)
    return resultado

@app.get("/api/reclamacoes")
def listar_reclamacoes():
    return historico_reclamacoes

# Servir os arquivos estáticos da página web
app.mount("/", StaticFiles(directory="static", html=True), name="static")