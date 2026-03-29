from app.models.database import SessionLocal, Paper
from typing import Dict, List

def get_paper_metadata_tool(paper_id: int) -> Dict:
    db = SessionLocal()
    try:
        paper = db.query(Paper).filter(Paper.id == paper_id).first()
        if not paper:
            return {"error": f"未找到论文ID {paper_id}"}
        
        return {
            "id": paper.id,
            "title": paper.title,
            "authors": paper.authors,
            "year": paper.year,
            "summary": paper.summary,
            "created_at": str(paper.created_at)
        }
    finally:
        db.close()

def list_all_papers_tool() -> List[Dict]:
    db = SessionLocal()
    try:
        papers = db.query(Paper).all()
        return [{
            "id": p.id,
            "title": p.title,
            "authors": p.authors,
            "year": p.year
        } for p in papers]
    finally:
        db.close()

GET_PAPER_METADATA_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_paper_metadata",
        "description": "获取指定论文的元数据信息（标题、作者、年份、摘要等）",
        "parameters": {
            "type": "object",
            "properties": {
                "paper_id": {
                    "type": "integer",
                    "description": "论文的ID"
                }
            },
            "required": ["paper_id"]
        }
    }
}

LIST_PAPERS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_all_papers",
        "description": "列出所有已导入的论文列表",
        "parameters": {
            "type": "object",
            "properties": {}
        }
    }
}
