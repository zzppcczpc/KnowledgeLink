from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.models.database import get_db, Paper
from app.models.schemas import NoteGenerateRequest, NoteGenerateResponse
from app.services.note_generator_langchain import note_generator
from app.services.vector_store_langchain import vector_store
from app.config import settings
from pathlib import Path

class NoteSaveRequest(BaseModel):
    note_content: str

router = APIRouter(prefix="/api/notes", tags=["notes"])

@router.post("/generate", response_model=NoteGenerateResponse)
def generate_note(request: NoteGenerateRequest, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == request.paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="论文不存在")
    
    if not paper.pdf_path or not Path(paper.pdf_path).exists():
        raise HTTPException(status_code=400, detail="PDF文件不存在")
    
    try:
        note_draft = note_generator.generate_from_pdf(paper.pdf_path, paper.title)
        return NoteGenerateResponse(
            paper_id=paper.id,
            note_draft=note_draft
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成笔记失败: {str(e)}")

@router.post("/{paper_id}/save")
def save_note(paper_id: int, request: NoteSaveRequest, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="论文不存在")
    
    note_content = request.note_content
    
    note_filename = f"{paper_id}_{paper.title[:50]}.txt"
    note_path = settings.NOTES_DIR / note_filename
    
    try:
        with open(note_path, 'w', encoding='utf-8') as f:
            f.write(note_content)
        
        paper.note_path = str(note_path)
        db.commit()
        
        vector_store.add_note(paper.id, paper.title, note_content)
        
        return {"message": "笔记保存成功", "note_path": str(note_path)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"保存笔记失败: {str(e)}")

@router.get("/{paper_id}")
def get_note(paper_id: int, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="论文不存在")
    
    if not paper.note_path or not Path(paper.note_path).exists():
        raise HTTPException(status_code=404, detail="笔记不存在")
    
    with open(paper.note_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    return {
        "paper_id": paper.id,
        "paper_title": paper.title,
        "note_content": content
    }

@router.put("/{paper_id}")
def update_note(paper_id: int, request: NoteSaveRequest, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="论文不存在")
    
    if not paper.note_path:
        raise HTTPException(status_code=404, detail="笔记不存在")
    
    note_content = request.note_content
    
    try:
        with open(paper.note_path, 'w', encoding='utf-8') as f:
            f.write(note_content)
        
        vector_store.delete_paper_notes(paper.id)
        vector_store.add_note(paper.id, paper.title, note_content)
        
        return {"message": "笔记更新成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新笔记失败: {str(e)}")

@router.delete("/{paper_id}")
def delete_note(paper_id: int, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="论文不存在")
    
    if not paper.note_path:
        raise HTTPException(status_code=404, detail="笔记不存在")
    
    try:
        # 1. 删除笔记文件
        Path(paper.note_path).unlink(missing_ok=True)
        
        # 2. 删除向量索引
        try:
            vector_store.delete_paper_notes(paper.id)
        except Exception as e:
            print(f"Warning: 删除向量索引失败: {str(e)}")
        
        # 3. 清空数据库中的笔记路径
        paper.note_path = None
        db.commit()
        
        return {
            "message": "笔记删除成功",
            "deleted_items": {
                "note_file": True,
                "vector_index": True
            }
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除笔记失败: {str(e)}")
