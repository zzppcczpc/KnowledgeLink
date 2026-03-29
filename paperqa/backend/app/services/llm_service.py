from openai import OpenAI
from app.config import settings
from typing import List, Dict, Optional, Generator
import json

class LLMService:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.API_KEY,
            base_url=settings.BASE_URL
        )
        self.model = settings.MODEL_NAME
    
    def chat(
        self, 
        messages: List[Dict[str, str]], 
        stream: bool = False,
        tools: Optional[List[Dict]] = None,
        tool_choice: str = "auto"
    ) -> str | Generator:
        kwargs = {
            "model": self.model,
            "messages": messages,
            "stream": stream
        }
        
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = tool_choice
        
        completion = self.client.chat.completions.create(**kwargs)
        
        if stream:
            return self._stream_response(completion)
        else:
            return completion.choices[0].message
    
    def _stream_response(self, completion) -> Generator[str, None, None]:
        for chunk in completion:
            delta = chunk.choices[0].delta
            if hasattr(delta, "content") and delta.content:
                yield delta.content
    
    def generate_summary(self, text: str) -> str:
        messages = [
            {"role": "system", "content": "你是一个学术论文分析助手，擅长提取论文核心要点。"},
            {"role": "user", "content": f"请为以下论文内容生成一个简洁的摘要（200字以内）：\n\n{text[:4000]}"}
        ]
        response = self.chat(messages)
        return response.content
    
    def generate_note_draft(self, paper_text: str, related_notes: List[str] = None) -> str:
        context = ""
        if related_notes:
            context = "\n\n相关历史笔记：\n" + "\n---\n".join(related_notes[:3])
        
        messages = [
            {"role": "system", "content": "你是一个学术笔记生成助手，帮助研究生整理论文阅读笔记。"},
            {"role": "user", "content": f"""请为以下论文生成阅读笔记草稿，包括：
1. 核心观点
2. 主要方法
3. 实验结果
4. 个人思考点

论文内容：
{paper_text[:6000]}
{context}"""}
        ]
        response = self.chat(messages)
        return response.content

llm_service = LLMService()
