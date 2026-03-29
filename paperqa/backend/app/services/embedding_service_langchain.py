from langchain_openai import OpenAIEmbeddings
from app.config import settings
from typing import List

class EmbeddingService:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(
            model=settings.EMBEDDING_MODEL,
            api_key=settings.API_KEY,
            base_url=settings.BASE_URL
        )
    
    def get_embedding(self, text: str) -> List[float]:
        return self.embeddings.embed_query(text)
    
    def get_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        return self.embeddings.embed_documents(texts)

embedding_service = EmbeddingService()
