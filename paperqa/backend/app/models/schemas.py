from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class PaperBase(BaseModel):
    title: str
    authors: Optional[str] = None
    year: Optional[int] = None

class PaperCreate(PaperBase):
    pass

class PaperResponse(PaperBase):
    id: int
    pdf_path: Optional[str] = None
    note_path: Optional[str] = None
    summary: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatResponse(BaseModel):
    session_id: str
    response: str
    sources: Optional[List[dict]] = None

class SearchRequest(BaseModel):
    query: str
    top_k: int = 5

class SearchResult(BaseModel):
    paper_id: int
    paper_title: str
    content: str
    score: float

class NoteGenerateRequest(BaseModel):
    paper_id: int

class NoteGenerateResponse(BaseModel):
    paper_id: int
    note_draft: str
