from app.services.llm_service_langchain import llm_service
from app.services.vector_store_langchain import vector_store
from app.services.pdf_parser import pdf_parser
from typing import List

class NoteGenerator:
    def generate_from_pdf(self, pdf_path: str, paper_title: str) -> str:
        pdf_text = pdf_parser.extract_text(pdf_path)
        
        # 尝试搜索相关笔记，如果失败则使用空列表
        related_notes = []
        try:
            related_results = vector_store.search(paper_title, top_k=3)
            related_notes = [result['content'] for result in related_results]
        except Exception as e:
            # 向量库为空或其他错误，继续使用空列表
            print(f"Warning: 无法搜索相关笔记: {str(e)}")
        
        note_draft = llm_service.generate_note_draft(pdf_text, related_notes)
        
        return note_draft
    
    def generate_summary(self, pdf_path: str) -> str:
        pdf_text = pdf_parser.extract_text(pdf_path)
        return llm_service.generate_summary(pdf_text)

note_generator = NoteGenerator()
