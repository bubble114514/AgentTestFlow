import json
import os
from dotenv import load_dotenv

load_dotenv()

class NLPProcessor:
    def __init__(self):
        from langchain_dashscope import ChatDashScope
        self.llm = ChatDashScope(
            model_name=os.getenv("MODEL", "blade"),
            temperature=0.3
        )
        
    def parse_testcase(self, natural_language_case: str) -> dict:
        """将自然语言测试用例解析为结构化执行指令"""
        from langchain_core.messages import HumanMessage, SystemMessage
        
        system_prompt = """你是一位专业的测试用例解析专家，擅长将自然语言描述的测试用例转换为结构化的执行指令。请直接输出JSON格式，不要包含任何说明文字。

JSON格式要求：
{
    "test_type": "ui 或 api",
    "steps": [
        {
            "action": "操作类型（navigate/click/input/assert/wait/api等）",
            "target": "操作目标（URL/元素选择器/API路径）",
            "value": "操作值（输入内容/API参数）",
            "expected": "预期结果（状态码/页面元素）"
        }
    ]
}"""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"请将以下自然语言测试用例转换为结构化JSON格式：\n\n{natural_language_case}")
        ]
        
        try:
            response = self.llm.invoke(messages)
            output = response.content if hasattr(response, 'content') else str(response)
            
            if output.strip().startswith('```'):
                output = output.strip()
                if output.startswith('```json'):
                    output = output[7:]
                elif output.startswith('```'):
                    output = output[3:]
                if output.endswith('```'):
                    output = output[:-3]
                output = output.strip()
            
            json_start = output.find("{")
            json_end = output.rfind("}") + 1
            if json_start >= 0 and json_end > json_start:
                json_str = output[json_start:json_end]
                return json.loads(json_str)
            else:
                return json.loads(output)
        except Exception as e:
            return {"error": str(e)}
    
    def extract_actions(self, execution_instructions: dict) -> list:
        """从执行指令中提取动作列表"""
        return execution_instructions.get("steps", [])
