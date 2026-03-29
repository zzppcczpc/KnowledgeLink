from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.database import get_db, Paper
from app.models.schemas import PaperCreate, PaperResponse
from app.services.pdf_parser import pdf_parser
from app.services.llm_service_langchain import llm_service
from app.services.vector_store_langchain import vector_store
from app.config import settings
from typing import List
import shutil
from pathlib import Path

router = APIRouter(prefix="/api/papers", tags=["papers"])

@router.post("/upload", response_model=PaperResponse)
async def upload_paper(
    file: UploadFile = File(...),
    title: str = None,
    authors: str = None,
    year: int = None,
    db: Session = Depends(get_db)
):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="只支持PDF文件")
    
    pdf_filename = f"{file.filename}"
    pdf_path = settings.PAPERS_DIR / pdf_filename
    
    with open(pdf_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # 提取 PDF 元数据
        pdf_metadata = pdf_parser.extract_metadata(str(pdf_path))
        
        # 优先使用用户输入，其次使用 PDF 元数据，最后使用文件名
        if not title:
            # 尝试从 PDF 元数据获取标题
            extracted_title = pdf_metadata.get("title", "").strip()
            if extracted_title:
                title = extracted_title
            else:
                # 使用文件名（去掉 .pdf 后缀）
                title = file.filename.replace(".pdf", "").replace("_", " ").replace("-", " ")
        
        if not authors:
            # 尝试从 PDF 元数据获取作者
            extracted_author = pdf_metadata.get("author", "").strip()
            if extracted_author:
                authors = extracted_author
        
        # 提取 PDF 文本并生成摘要
        pdf_text = pdf_parser.extract_text(str(pdf_path))
        summary = llm_service.generate_summary(pdf_text)
        
        # 创建论文记录
        paper = Paper(
            title=title,
            authors=authors,
            year=year,
            pdf_path=str(pdf_path),
            summary=summary
        )
        db.add(paper)
        db.commit()
        db.refresh(paper)
        
        return paper
    except Exception as e:
        pdf_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"处理PDF失败: {str(e)}")

@router.get("/", response_model=List[PaperResponse])
def list_papers(db: Session = Depends(get_db)):
    papers = db.query(Paper).order_by(Paper.created_at.desc()).all()
    return papers

@router.get("/{paper_id}", response_model=PaperResponse)
def get_paper(paper_id: int, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="论文不存在")
    return paper

@router.put("/{paper_id}", response_model=PaperResponse)
def update_paper(
    paper_id: int,
    title: str = None,
    authors: str = None,
    year: int = None,
    db: Session = Depends(get_db)
):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="论文不存在")
    
    # 更新提供的字段
    if title is not None:
        paper.title = title
    if authors is not None:
        paper.authors = authors
    if year is not None:
        paper.year = year
    
    db.commit()
    db.refresh(paper)
    
    return paper

@router.delete("/{paper_id}")
def delete_paper(paper_id: int, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="论文不存在")
    
    try:
        # 1. 删除 PDF 文件
        if paper.pdf_path:
            Path(paper.pdf_path).unlink(missing_ok=True)
        
        # 2. 删除笔记文件
        if paper.note_path:
            Path(paper.note_path).unlink(missing_ok=True)
        
        # 3. 删除向量索引
        try:
            vector_store.delete_paper_notes(paper.id)
        except Exception as e:
            print(f"Warning: 删除向量索引失败: {str(e)}")
        
        # 4. 删除数据库记录
        db.delete(paper)
        db.commit()
        
        return {
            "message": "论文删除成功",
            "deleted_items": {
                "pdf": paper.pdf_path,
                "note": paper.note_path,
                "vector_index": True,
                "database_record": True
            }
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除失败: {str(e)}")
