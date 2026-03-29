from app.services.llm_service import llm_service
from app.tools.semantic_search import semantic_search_tool, SEMANTIC_SEARCH_SCHEMA
from app.tools.note_reader import read_note_tool, READ_NOTE_SCHEMA
from app.tools.paper_metadata import get_paper_metadata_tool, list_all_papers_tool, GET_PAPER_METADATA_SCHEMA, LIST_PAPERS_SCHEMA
from app.tools.compare_papers import compare_papers_tool, COMPARE_PAPERS_SCHEMA
from typing import List, Dict
import json

class AgentService:
    def __init__(self):
        self.tools = [
            SEMANTIC_SEARCH_SCHEMA,
            READ_NOTE_SCHEMA,
            GET_PAPER_METADATA_SCHEMA,
            LIST_PAPERS_SCHEMA,
            COMPARE_PAPERS_SCHEMA
        ]
        
        self.tool_functions = {
            "semantic_search": semantic_search_tool,
            "read_note": read_note_tool,
            "get_paper_metadata": get_paper_metadata_tool,
            "list_all_papers": list_all_papers_tool,
            "compare_papers": compare_papers_tool
        }
    
    def chat(self, messages: List[Dict[str, str]], max_iterations: int = 5) -> Dict:
        iteration = 0
        sources = []
        
        while iteration < max_iterations:
            response = llm_service.chat(
                messages=messages,
                tools=self.tools,
                tool_choice="auto"
            )
            
            if not hasattr(response, 'tool_calls') or not response.tool_calls:
                return {
                    "response": response.content,
                    "sources": sources
                }
            
            messages.append({
                "role": "assistant",
                "content": response.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    } for tc in response.tool_calls
                ]
            })
            
            for tool_call in response.tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)
                
                if function_name in self.tool_functions:
                    function_result = self.tool_functions[function_name](**function_args)
                    
                    if function_name == "semantic_search" and isinstance(function_result, list):
                        sources.extend(function_result)
                    
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(function_result, ensure_ascii=False)
                    })
            
            iteration += 1
        
        final_response = llm_service.chat(messages=messages)
        return {
            "response": final_response.content,
            "sources": sources
        }

agent_service = AgentService()
