from pathlib import Path
from app.models.database import SessionLocal, Paper

def read_note_tool(paper_id: int) -> str:
    db = SessionLocal()
    try:
        paper = db.query(Paper).filter(Paper.id == paper_id).first()
        if not paper or not paper.note_path:
            return f"未找到论文ID {paper_id} 的笔记"
        
        note_path = Path(paper.note_path)
        if not note_path.exists():
            return f"笔记文件不存在: {paper.note_path}"
        
        with open(note_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return f"论文标题: {paper.title}\n\n笔记内容:\n{content}"
    finally:
        db.close()

READ_NOTE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "read_note",
        "description": "读取指定论文的完整笔记内容",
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
