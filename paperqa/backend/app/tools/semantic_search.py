from app.services.vector_store import vector_store
from typing import List, Dict

def semantic_search_tool(query: str, top_k: int = 5) -> List[Dict]:
    results = vector_store.search(query, top_k)
    return results

SEMANTIC_SEARCH_SCHEMA = {
    "type": "function",
    "function": {
        "name": "semantic_search",
        "description": "在所有论文笔记中进行语义检索，找到与查询最相关的笔记段落",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "用户的查询文本，描述想要查找的内容"
                },
                "top_k": {
                    "type": "integer",
                    "description": "返回最相关的结果数量，默认5",
                    "default": 5
                }
            },
            "required": ["query"]
        }
    }
}
