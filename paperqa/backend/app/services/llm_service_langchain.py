from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from app.config import settings
from typing import List, Dict

class LLMService:
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.MODEL_NAME,
            api_key=settings.API_KEY,
            base_url=settings.BASE_URL,
            temperature=0.7
        )
    
    def chat(self, messages: List[Dict[str, str]]) -> str:
        lc_messages = []
        for msg in messages:
            if msg["role"] == "system":
                lc_messages.append(SystemMessage(content=msg["content"]))
            elif msg["role"] == "user":
                lc_messages.append(HumanMessage(content=msg["content"]))
        
        response = self.llm.invoke(lc_messages)
        return response.content
    
    def generate_summary(self, text: str) -> str:
        prompt = ChatPromptTemplate.from_messages([
            ("system", "你是一个学术论文分析助手，擅长提取论文核心要点。"),
            ("user", "请为以下论文内容生成一个简洁的摘要（200字以内）：\n\n{text}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"text": text[:4000]})
        return response.content
    
    def generate_note_draft(self, paper_text: str, related_notes: List[str] = None) -> str:
        context = ""
        if related_notes:
            context = "\n\n相关历史笔记：\n" + "\n---\n".join(related_notes[:3])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "你是一个学术笔记生成助手，帮助研究生整理论文阅读笔记。"),
            ("user", """请为以下论文生成阅读笔记草稿，包括：
1. 核心观点
2. 主要方法
3. 实验结果
4. 个人思考点

论文内容：
{paper_text}
{context}""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "paper_text": paper_text[:6000],
            "context": context
        })
        return response.content

llm_service = LLMService()
