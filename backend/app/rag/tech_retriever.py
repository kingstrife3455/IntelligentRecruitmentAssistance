from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from app.core.config import settings
from app.core.db import get_chroma_client

def get_tech_retriever(k: int = 3):
    client = get_chroma_client()
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small", api_key=settings.OPENAI_API_KEY)
    
    vectorstore = Chroma(
        client=client,
        collection_name="tech_knowledge",
        embedding_function=embeddings,
    )
    
    return vectorstore.as_retriever(search_kwargs={"k": k})
