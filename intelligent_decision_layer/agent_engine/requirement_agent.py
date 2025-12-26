import json
import os
from dotenv import load_dotenv

load_dotenv()

from intelligent_decision_layer.agent_engine.dashscope_llm import DashScopeLLM

class RequirementAgent:
    def __init__(self):
        self.llm = DashScopeLLM(
            model_name=os.getenv("MODEL", "blade"),
            temperature=0.3
        )
        
    def analyze_requirement(self, requirement_content):
        """分析需求文档，提取测试需求"""
        from langchain_core.messages import HumanMessage, SystemMessage
        
        system_prompt = """你是一位专业的测试需求分析师，擅长从用户需求文档中提取功能点、约束条件、业务规则和非功能性要求。你必须直接输出有效的JSON格式，不要包含任何其他文字、代码块标记或markdown格式。

JSON格式要求：
{
    "features": [{"name": "功能名称", "description": "功能描述", "test_points": ["测试要点1", "测试要点2"]}],
    "constraints": ["约束条件1", "约束条件2"],
    "business_rules": ["业务规则1", "业务规则2"],
    "non_functional": ["非功能性要求1", "非功能性要求2"],
    "quality_score": 8,
    "analysis_summary": "简要分析总结（100字以内）"]
}

注意事项：
- features数组必须包含至少3个功能点
- 每个功能点必须有name、description和test_points字段
- 必须返回纯JSON对象，不要用```json包裹
- 不要返回任何其他文字或说明"""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"请分析以下需求文档：\n\n{requirement_content}")
        ]
        
        try:
            response = self.llm.invoke(messages)
            output = response.content if hasattr(response, 'content') else str(response)
            
            try:
                if output.strip().startswith('```'):
                    output = output.strip()
                    if output.startswith('```json'):
                        output = output[7:]
                    elif output.startswith('```'):
                        output = output[3:]
                    if output.endswith('```'):
                        output = output[:-3]
                    output = output.strip()
                
                parsed = json.loads(output)
                return json.dumps(parsed, ensure_ascii=False, indent=2)
            except json.JSONDecodeError:
                return json.dumps({
                    "features": [],
                    "constraints": [],
                    "business_rules": [],
                    "non_functional": [],
                    "quality_score": 0,
                    "analysis_summary": output[:500]
                }, ensure_ascii=False, indent=2)
                
        except Exception as e:
            return json.dumps({
                "error": str(e),
                "features": [],
                "constraints": [],
                "business_rules": [],
                "non_functional": [],
                "quality_score": 0
            }, ensure_ascii=False, indent=2)
