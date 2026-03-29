from langchain.tools import tool
from langchain_core.tools import Tool
from app.models.database import SessionLocal, Paper
from app.services.vector_store_langchain import vector_store
from app.services.llm_service_langchain import llm_service
from pathlib import Path
from typing import List, Dict, Annotated
import json

@tool
def semantic_search(query: str, top_k: int = 5) -> str:
    """在所有论文笔记中进行语义检索，找到与查询最相关的笔记段落。
    
    Args:
        query: 用户的查询文本，描述想要查找的内容
        top_k: 返回最相关的结果数量，默认5
    
    Returns:
        检索结果的JSON字符串
    """
    results = vector_store.search(query, top_k)
    return json.dumps(results, ensure_ascii=False)

@tool
def read_note(paper_id: int) -> str:
    """读取指定论文的完整笔记内容。
    
    Args:
        paper_id: 论文的ID
    
    Returns:
        论文标题和笔记内容
    """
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

@tool
def get_paper_metadata(paper_id: int) -> str:
    """获取指定论文的元数据信息（标题、作者、年份、摘要等）。
    
    Args:
        paper_id: 论文的ID
    
    Returns:
        论文元数据的JSON字符串
    """
    db = SessionLocal()
    try:
        paper = db.query(Paper).filter(Paper.id == paper_id).first()
        if not paper:
            return json.dumps({"error": f"未找到论文ID {paper_id}"}, ensure_ascii=False)
        
        metadata = {
            "id": paper.id,
            "title": paper.title,
            "authors": paper.authors,
            "year": paper.year,
            "summary": paper.summary,
            "created_at": str(paper.created_at)
        }
        return json.dumps(metadata, ensure_ascii=False)
    finally:
        db.close()

@tool
def list_all_papers() -> str:
    """列出所有已导入的论文列表。
    
    Returns:
        所有论文的列表（JSON字符串）
    """
    db = SessionLocal()
    try:
        papers = db.query(Paper).all()
        papers_list = [{
            "id": p.id,
            "title": p.title,
            "authors": p.authors,
            "year": p.year
        } for p in papers]
        return json.dumps(papers_list, ensure_ascii=False)
    finally:
        db.close()

@tool
def quick_read_new_paper(paper_id: int) -> str:
    """新论文速读助手：自动分析新上传的论文，并找出与已有论文的关联。
    
    Args:
        paper_id: 新论文的ID
    
    Returns:
        包含论文分析和关联推荐的报告
    """
    db = SessionLocal()
    try:
        paper = db.query(Paper).filter(Paper.id == paper_id).first()
        if not paper:
            return f"未找到论文ID {paper_id}"
        
        # 1. 提取论文的关键信息
        paper_info = {
            "id": paper.id,
            "title": paper.title,
            "authors": paper.authors,
            "year": paper.year,
            "summary": paper.summary
        }
        
        # 2. 从摘要中提取关键概念
        extract_prompt = f"""请从以下论文摘要中提取关键概念、方法和结论：

论文标题: {paper.title}
作者: {paper.authors or '未知'}
年份: {paper.year or '未知'}

摘要:
{paper.summary}

请提取：
1. 核心研究问题
2. 主要方法/技术
3. 关键概念
4. 主要结论

格式：每项一行，简洁明了"""
        
        messages = [
            {"role": "system", "content": "你是一个学术论文分析专家，擅长快速提取论文的核心内容。"},
            {"role": "user", "content": extract_prompt}
        ]
        
        key_concepts = llm_service.chat(messages)
        
        # 3. 使用关键概念检索相关笔记
        search_results = vector_store.search(key_concepts, top_k=5)
        
        # 4. 获取相关论文的详细信息
        related_paper_ids = set()
        for result in search_results:
            related_paper_ids.add(result['paper_id'])
        
        related_papers_info = []
        for pid in related_paper_ids:
            related_paper = db.query(Paper).filter(Paper.id == pid).first()
            if related_paper:
                related_papers_info.append({
                    "id": related_paper.id,
                    "title": related_paper.title,
                    "authors": related_paper.authors,
                    "year": related_paper.year
                })
        
        # 5. 生成关联分析报告
        analysis_prompt = f"""请分析以下新论文与已有论文的关联：

新论文:
标题: {paper.title}
作者: {paper.authors or '未知'}
年份: {paper.year or '未知'}
摘要: {paper.summary}

论文的关键内容:
{key_concepts}

相关的已有论文:
"""
        
        for rp in related_papers_info:
            analysis_prompt += f"\n- [{rp['id']}] {rp['title']} ({rp['authors']}, {rp['year']})"
        
        analysis_prompt += """

请生成一份速读报告，包括：
1. 这篇新论文的核心贡献
2. 与已有论文的关联点（哪些概念、方法相关）
3. 与已有论文的区别或创新点
4. 推荐阅读顺序（如果这篇论文与多篇已有论文相关）
5. 对你的研究的启示"""
        
        messages = [
            {"role": "system", "content": "你是一个学术论文分析专家，擅长快速理解新论文并找出其与已有知识的关联。"},
            {"role": "user", "content": analysis_prompt}
        ]
        
        analysis_report = llm_service.chat(messages)
        
        return f"""
【新论文速读报告】

论文信息:
- 标题: {paper.title}
- 作者: {paper.authors or '未知'}
- 年份: {paper.year or '未知'}

关键内容提取:
{key_concepts}

关联分析:
{analysis_report}

相关论文列表:
{json.dumps(related_papers_info, ensure_ascii=False, indent=2)}
"""
        
    finally:
        db.close()

@tool
def compare_papers(paper_ids: List[int], comparison_aspect: str = None) -> str:
    """对比分析多篇论文，从研究方法、创新点、实验结果等多个维度进行综合对比。
    
    Args:
        paper_ids: 要对比的论文ID列表，至少需要2篇论文
        comparison_aspect: 对比的重点方面，例如'研究方法'、'实验结果'等，如果不指定则进行全面对比
    
    Returns:
        对比分析结果
    """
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
        return response
        
    finally:
        db.close()

all_tools = [
    semantic_search,
    read_note,
    get_paper_metadata,
    list_all_papers,
    compare_papers,
    quick_read_new_paper
]
