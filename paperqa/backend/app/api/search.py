from fastapi import APIRouter, HTTPException
from app.models.schemas import SearchRequest, SearchResult
from app.services.vector_store_langchain import vector_store
from typing import List

router = APIRouter(prefix="/api/search", tags=["search"])

@router.post("/", response_model=List[SearchResult])
def search_notes(request: SearchRequest):
    try:
        results = vector_store.search(request.query, request.top_k)
        return [SearchResult(**result) for result in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"检索失败: {str(e)}")
