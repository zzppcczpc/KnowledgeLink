from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from openai import OpenAI
from app.config import settings
from typing import List, Dict


class DashScopeEmbeddings(Embeddings):
    """自定义 Embedding 类，使用阿里云 DashScope API"""
    
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.API_KEY,
            base_url=settings.BASE_URL
        )
        self.model = settings.EMBEDDING_MODEL
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        # 过滤空文本
        texts = [t if t.strip() else "空" for t in texts]
        response = self.client.embeddings.create(
            model=self.model,
            input=texts
        )
        return [item.embedding for item in response.data]
    
    def embed_query(self, text: str) -> List[float]:
        if not text.strip():
            text = "空"
        response = self.client.embeddings.create(
            model=self.model,
            input=text
        )
        return response.data[0].embedding


class VectorStore:
    def __init__(self):
        self.embeddings = DashScopeEmbeddings()
        
        self.vectorstore = Chroma(
            collection_name="paper_notes",
            embedding_function=self.embeddings,
            persist_directory=str(settings.CHROMA_DIR)
        )
    
    def add_note(self, paper_id: int, paper_title: str, note_content: str):
        # 清理和验证输入
        if not note_content or not isinstance(note_content, str):
            raise ValueError("笔记内容必须是非空字符串")
        
        # 清理文本：移除多余空白和特殊字符
        note_content = note_content.strip()
        if not note_content:
            raise ValueError("笔记内容不能为空")
        
        chunks = self._chunk_text(note_content)
        
        # 过滤掉空的 chunks
        chunks = [c.strip() for c in chunks if c.strip()]
        if not chunks:
            raise ValueError("无法从笔记内容生成有效的文本块")
        
        documents = []
        for idx, chunk in enumerate(chunks):
            # 确保每个 chunk 都是有效的非空字符串
            if chunk and len(chunk) > 0:
                doc = Document(
                    page_content=chunk,
                    metadata={
                        "paper_id": paper_id,
                        "paper_title": paper_title,
                        "chunk_index": idx
                    }
                )
                documents.append(doc)
        
        if documents:
            try:
                self.vectorstore.add_documents(documents)
            except Exception as e:
                print(f"向量化错误详情: {str(e)}")
                raise ValueError(f"向量化失败: {str(e)}")
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        results = self.vectorstore.similarity_search_with_score(
            query=query,
            k=top_k
        )
        
        search_results = []
        for doc, score in results:
            search_results.append({
                "paper_id": doc.metadata['paper_id'],
                "paper_title": doc.metadata['paper_title'],
                "content": doc.page_content,
                "score": 1 - score
            })
        
        return search_results
    
    def delete_paper_notes(self, paper_id: int):
        self.vectorstore.delete(
            where={"paper_id": paper_id}
        )
    
    def _chunk_text(self, text: str) -> List[str]:
        """将文本分块，确保每个块都是有效的非空字符串"""
        if not text or not isinstance(text, str):
            return []
        
        text = text.strip()
        if not text:
            return []
        
        # 如果文本较短，直接返回
        if len(text) <= settings.CHUNK_SIZE:
            return [text]
        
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
                chunk_text = '\n'.join(current_chunk).strip()
                if chunk_text:  # 只添加非空的 chunk
                    chunks.append(chunk_text)
                
                overlap_lines = current_chunk[-2:] if len(current_chunk) >= 2 else current_chunk
                current_chunk = overlap_lines + [line]
                current_length = sum(len(l) for l in current_chunk)
            else:
                current_chunk.append(line)
                current_length += line_length
        
        if current_chunk:
            chunk_text = '\n'.join(current_chunk).strip()
            if chunk_text:  # 只添加非空的 chunk
                chunks.append(chunk_text)
        
        # 确保至少返回原始文本
        return chunks if chunks else [text]

vector_store = VectorStore()
