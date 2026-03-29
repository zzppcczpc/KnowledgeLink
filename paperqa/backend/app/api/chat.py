from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.database import get_db, Conversation
from app.models.schemas import ChatRequest, ChatResponse
from app.services.agent_service_langchain import agent_service

router = APIRouter(prefix="/api/chat", tags=["chat"])

@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    history = db.query(Conversation).filter(
        Conversation.session_id == request.session_id
    ).order_by(Conversation.timestamp).all()
    
    messages = [
        {"role": "system", "content": "你是一个学术知识管理助手，帮助研究生管理和检索论文笔记。你可以使用工具来检索笔记、读取完整笔记内容、获取论文信息等。"}
    ]
    
    for conv in history:
        messages.append({"role": conv.role, "content": conv.content})
    
    messages.append({"role": "user", "content": request.message})
    
    try:
        result = agent_service.chat(messages)
        
        user_conv = Conversation(
            session_id=request.session_id,
            role="user",
            content=request.message
        )
        db.add(user_conv)
        
        assistant_conv = Conversation(
            session_id=request.session_id,
            role="assistant",
            content=result["response"]
        )
        db.add(assistant_conv)
        db.commit()
        
        return ChatResponse(
            session_id=request.session_id,
            response=result["response"],
            sources=result.get("sources")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"对话失败: {str(e)}")

@router.get("/history/{session_id}")
def get_chat_history(session_id: str, db: Session = Depends(get_db)):
    history = db.query(Conversation).filter(
        Conversation.session_id == session_id
    ).order_by(Conversation.timestamp).all()
    
    return [{
        "role": conv.role,
        "content": conv.content,
        "timestamp": conv.timestamp
    } for conv in history]

@router.delete("/history/{session_id}")
def clear_chat_history(session_id: str, db: Session = Depends(get_db)):
    db.query(Conversation).filter(
        Conversation.session_id == session_id
    ).delete()
    db.commit()
    return {"message": "对话历史已清除"}
