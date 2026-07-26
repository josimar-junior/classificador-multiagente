import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_aws import BedrockEmbeddings
from langchain_postgres.vectorstores import PGVector

CONNECTION_STRING = "postgresql+psycopg2://postgres:postgres@localhost:5432/challenge"
COLLECTION_NAME = "categorias_atendimento"

embeddings = BedrockEmbeddings(
    model_id="amazon.titan-embed-text-v1"
)

def carregar_e_vetorizar():
    caminho_arquivo = "categorias_atendimento.md"
    
    if not os.path.exists(caminho_arquivo):
        print(f"❌ Erro: O arquivo {caminho_arquivo} não foi encontrado!")
        return

    print(f"📖 Lendo arquivo {caminho_arquivo}...")
    loader = TextLoader(caminho_arquivo, encoding="utf-8")
    documentos = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,
        chunk_overlap=50,
        separators=["\n---\n", "\n\n", "\n", " "]
    )
    chunks = text_splitter.split_documents(documentos)

    print("🧠 Gerando embeddings no Bedrock e salvando no pgvector...")
    PGVector.from_documents(
        embedding=embeddings,
        documents=chunks,
        collection_name=COLLECTION_NAME,
        connection=CONNECTION_STRING,
        pre_delete_collection=True
    )
    print("✅ RAG carregado no pgvector com sucesso!")

if __name__ == "__main__":
    carregar_e_vetorizar()