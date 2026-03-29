import chromadb
from chromadb.config import Settings as ChromaSettings
from app.config import settings
from app.services.embedding_service import embedding_service
from typing import List, Dict
import uuid

class VectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=str(settings.CHROMA_DIR),
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection(
            name="paper_notes",
            metadata={"hnsw:space": "cosine"}
        )
    
    def add_note(self, paper_id: int, paper_title: str, note_content: str):
        chunks = self._chunk_text(note_content)
        
        ids = []
        embeddings = []
        metadatas = []
        documents = []
        
        for idx, chunk in enumerate(chunks):
            chunk_id = f"{paper_id}_{idx}_{uuid.uuid4().hex[:8]}"
            embedding = embedding_service.get_embedding(chunk)
            
            ids.append(chunk_id)
            embeddings.append(embedding)
            metadatas.append({
                "paper_id": paper_id,
                "paper_title": paper_title,
                "chunk_index": idx
            })
            documents.append(chunk)
        
        if ids:
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                metadatas=metadatas,
                documents=documents
            )
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        query_embedding = embedding_service.get_embedding(query)
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        search_results = []
        if results['ids'] and results['ids'][0]:
            for i in range(len(results['ids'][0])):
                search_results.append({
                    "paper_id": results['metadatas'][0][i]['paper_id'],
                    "paper_title": results['metadatas'][0][i]['paper_title'],
                    "content": results['documents'][0][i],
                    "score": 1 - results['distances'][0][i]
                })
        
        return search_results
    
    def delete_paper_notes(self, paper_id: int):
        results = self.collection.get(
            where={"paper_id": paper_id}
        )
        if results['ids']:
            self.collection.delete(ids=results['ids'])
    
    def _chunk_text(self, text: str) -> List[str]:
        lines = text.split('\n')
        chunks = []
        current_chunk = []
        current_length = 0
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            line_length = len(line)
            
            if current_length + line_length > settings.CHUNK_SIZE and current_chunk:
                chunks.append('\n'.join(current_chunk))
                overlap_lines = current_chunk[-2:] if len(current_chunk) >= 2 else current_chunk
                current_chunk = overlap_lines + [line]
                current_length = sum(len(l) for l in current_chunk)
            else:
                current_chunk.append(line)
                current_length += line_length
        
        if current_chunk:
            chunks.append('\n'.join(current_chunk))
        
        return chunks if chunks else [text]

vector_store = VectorStore()
