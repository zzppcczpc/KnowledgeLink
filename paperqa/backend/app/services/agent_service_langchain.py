from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from app.config import settings
from app.tools.langchain_tools import all_tools
from typing import List, Dict

class AgentService:
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.MODEL_NAME,
            api_key=settings.API_KEY,
            base_url=settings.BASE_URL,
            temperature=0.7
        )
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一个学术知识管理助手，帮助研究生管理和检索论文笔记。
你可以使用以下工具来帮助用户：
- semantic_search: 语义检索笔记
- read_note: 读取完整笔记
- get_paper_metadata: 获取论文信息
- list_all_papers: 列出所有论文
- compare_papers: 对比分析多篇论文

请根据用户的问题，智能地选择和组合使用这些工具。"""),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("user", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        
        self.agent = create_openai_tools_agent(
            llm=self.llm,
            tools=all_tools,
            prompt=self.prompt
        )
        
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=all_tools,
            verbose=True,
            max_iterations=5,
            handle_parsing_errors=True
        )
    
    def chat(self, messages: List[Dict[str, str]]) -> Dict:
        chat_history = []
        user_input = ""
        
        for msg in messages:
            if msg["role"] == "user":
                user_input = msg["content"]
            elif msg["role"] == "assistant":
                pass
        
        try:
            result = self.agent_executor.invoke({
                "input": user_input,
                "chat_history": chat_history
            })
            
            return {
                "response": result["output"],
                "sources": []
            }
        except Exception as e:
            return {
                "response": f"处理请求时出错: {str(e)}",
                "sources": []
            }

agent_service = AgentService()
