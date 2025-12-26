import os
from dashscope import Generation
from typing import Optional, List, Any


class DashScopeLLM:
    def __init__(
        self,
        model_name: str = None,
        temperature: float = 0.3,
        max_tokens: int = 4096
    ):
        self.model_name = model_name or os.getenv("MODEL", "blade")
        self.temperature = temperature
        self.max_tokens = max_tokens
    
    def invoke(self, messages: List[Any]) -> str:
        if not messages:
            return ""
        
        last_content = ""
        for msg in reversed(messages):
            if hasattr(msg, 'content'):
                last_content = msg.content
                break
            elif isinstance(msg, dict) and 'content' in msg:
                last_content = msg['content']
                break
            elif isinstance(msg, str):
                last_content = msg
                break
        
        response = Generation.call(
            model=self.model_name,
            messages=[
                {"role": "user", "content": last_content}
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens
        )
        
        if response.status_code == 200:
            return response.output.text
        else:
            raise Exception(f"DashScope API error: {response.message}")
    
    def __call__(self, prompt: str) -> str:
        return self.invoke([{"role": "user", "content": prompt}])
