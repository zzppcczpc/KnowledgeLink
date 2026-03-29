from app.services.llm_service import llm_service
from app.services.vector_store import vector_store
from app.services.pdf_parser import pdf_parser
from typing import List

class NoteGenerator:
    def generate_from_pdf(self, pdf_path: str, paper_title: str) -> str:
        pdf_text = pdf_parser.extract_text(pdf_path)
        
        related_results = vector_store.search(paper_title, top_k=3)
        related_notes = [result['content'] for result in related_results]
        
        note_draft = llm_service.generate_note_draft(pdf_text, related_notes)
        
        return note_draft
    
    def generate_summary(self, pdf_path: str) -> str:
        pdf_text = pdf_parser.extract_text(pdf_path)
        return llm_service.generate_summary(pdf_text)

note_generator = NoteGenerator()
