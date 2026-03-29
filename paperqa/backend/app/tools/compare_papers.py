from app.models.database import SessionLocal, Paper
from app.services.llm_service import llm_service
from pathlib import Path
from typing import List, Dict

def compare_papers_tool(paper_ids: List[int], comparison_aspect: str = None) -> str:
    db = SessionLocal()
    try:
        papers = db.query(Paper).filter(Paper.id.in_(paper_ids)).all()
        
        if len(papers) < 2:
            return "需要至少2篇论文才能进行对比分析"
        
        papers_info = []
        for paper in papers:
            info = {
                "id": paper.id,
                "title": paper.title,
                "authors": paper.authors,
                "year": paper.year,
                "summary": paper.summary
            }
            
            if paper.note_path and Path(paper.note_path).exists():
                with open(paper.note_path, 'r', encoding='utf-8') as f:
                    info["note_content"] = f.read()
            else:
                info["note_content"] = "暂无笔记"
            
            papers_info.append(info)
        
        comparison_prompt = f"""请对比分析以下 {len(papers_info)} 篇论文：

"""
        for i, paper in enumerate(papers_info, 1):
            comparison_prompt += f"""
论文 {i}:
标题: {paper['title']}
作者: {paper['authors'] or '未知'}
年份: {paper['year'] or '未知'}
摘要: {paper['summary'] or '无'}

笔记内容:
{paper['note_content'][:2000]}

---
"""
        
        if comparison_aspect:
            comparison_prompt += f"\n请重点对比: {comparison_aspect}"
        else:
            comparison_prompt += "\n请从以下方面进行对比：\n1. 研究方法\n2. 核心创新点\n3. 实验结果\n4. 优缺点\n5. 相互关系（是否有引用、改进、对比等）"
        
        messages = [
            {"role": "system", "content": "你是一个学术论文对比分析专家，擅长从多个维度对比分析论文。"},
            {"role": "user", "content": comparison_prompt}
        ]
        
        response = llm_service.chat(messages)
        return response.content
        
    finally:
        db.close()

COMPARE_PAPERS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "compare_papers",
        "description": "对比分析多篇论文，从研究方法、创新点、实验结果等多个维度进行综合对比",
        "parameters": {
            "type": "object",
            "properties": {
                "paper_ids": {
                    "type": "array",
                    "items": {"type": "integer"},
                    "description": "要对比的论文ID列表，至少需要2篇论文"
                },
                "comparison_aspect": {
                    "type": "string",
                    "description": "对比的重点方面，例如'研究方法'、'实验结果'等，如果不指定则进行全面对比"
                }
            },
            "required": ["paper_ids"]
        }
    }
}
