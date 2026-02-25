import os
from typing import List
from langchain_community.document_loaders import PyPDFLoader, TextLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from app.core.config import settings
from app.core.db import get_chroma_client

def ingest_documents(source_dir: str, collection_name: str):
    """
    Ingests documents from a directory into a ChromaDB collection.
    """
    print(f"Ingesting from {source_dir} into {collection_name}...")
    
    if not os.path.exists(source_dir):
        print(f"Directory {source_dir} does not exist.")
        return

    # Load documents
    loaders = [
        DirectoryLoader(source_dir, glob="**/*.pdf", loader_cls=PyPDFLoader),
        DirectoryLoader(source_dir, glob="**/*.txt", loader_cls=TextLoader),
    ]
    
    documents = []
    for loader in loaders:
        try:
            documents.extend(loader.load())
        except Exception as e:
            print(f"Error loading documents: {e}")
            
    if not documents:
        print("No documents found.")
        return

    # Split documents
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents(documents)
    
    # Embed and Store
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small", api_key=settings.OPENAI_API_KEY)
    
    # Using persistent client
    client = get_chroma_client()
    collection = client.get_or_create_collection(
        name=collection_name, 
        embedding_function=None # We will handle embeddings via LangChain wrapper if possible, or use standard Chroma
    )
    
    # Alternatively, use LangChain's Chroma wrapper which manages the connection
    vectorstore = Chroma(
        client=client,
        collection_name=collection_name,
        embedding_function=embeddings,
    )
    
    vectorstore.add_documents(documents=splits)
    print(f"Successfully ingested {len(splits)} chunks into {collection_name}.")

if __name__ == "__main__":
    # Ingest HR Guidelines
    ingest_documents(settings.HR_GUIDELINES_DIR, "hr_guidelines")
    
    # Ingest Tech Knowledge
    ingest_documents(settings.TECH_KNOWLEDGE_DIR, "tech_knowledge")
