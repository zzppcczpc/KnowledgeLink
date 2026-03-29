from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.models.database import get_db, Paper
from app.tools.langchain_tools import compare_papers as compare_papers_tool
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter(prefix="/api/compare", tags=["compare"])

class CompareRequest(BaseModel):
    paper_ids: List[int]
    comparison_aspect: Optional[str] = None

class CompareResponse(BaseModel):
    comparison_result: str
    papers: List[dict]

@router.post("/", response_model=CompareResponse)
def compare_papers_api(request: CompareRequest, db: Session = Depends(get_db)):
    if len(request.paper_ids) < 2:
        raise HTTPException(status_code=400, detail="至少需要2篇论文进行对比")
    
    papers = db.query(Paper).filter(Paper.id.in_(request.paper_ids)).all()
    
    if len(papers) < 2:
        raise HTTPException(status_code=404, detail="部分论文不存在")
    
    try:
        comparison_result = compare_papers_tool.invoke({
            "paper_ids": request.paper_ids,
            "comparison_aspect": request.comparison_aspect
        })
        
        papers_info = [{
            "id": p.id,
            "title": p.title,
            "authors": p.authors,
            "year": p.year
        } for p in papers]
        
        return CompareResponse(
            comparison_result=comparison_result,
            papers=papers_info
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"对比分析失败: {str(e)}")
