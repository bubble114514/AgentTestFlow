import json
import os
from dotenv import load_dotenv

load_dotenv()

from intelligent_decision_layer.agent_engine.dashscope_llm import DashScopeLLM

class TestCaseAgent:
    def __init__(self):
        self.llm = DashScopeLLM(
            model_name=os.getenv("MODEL", "blade"),
            temperature=0.2
        )
        
    def generate_testcases(self, requirement_analysis):
        """根据需求分析结果生成测试用例"""
        from langchain_core.messages import HumanMessage, SystemMessage
        
        system_prompt = """你是一位专业的测试用例设计专家，擅长根据需求分析结果生成高质量的测试用例。请直接输出JSON格式，不要包含其他说明文字。

JSON格式要求：
{
    "testcases": [
        {
            "name": "用例名称",
            "precondition": "前置条件",
            "steps": ["步骤1", "步骤2"],
            "expected": "预期结果",
            "priority": "P1",
            "type": "功能"
        }
    ],
    "total_count": 用例总数,
    "quality_score": 质量评分(1-10)
}"""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"请根据以下需求分析结果生成测试用例：\n\n{requirement_analysis}")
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
                    "testcases": [],
                    "total_count": 0,
                    "quality_score": 0,
                    "raw_output": output[:1000]
                }, ensure_ascii=False, indent=2)
        except Exception as e:
            return json.dumps({
                "error": str(e),
                "testcases": [],
                "total_count": 0,
                "quality_score": 0
            }, ensure_ascii=False, indent=2)
        
    def validate_testcases(self, testcases):
        """验证测试用例质量"""
        from langchain_core.messages import HumanMessage, SystemMessage
        
        system_prompt = """你是一位测试用例质量评审专家。请对测试用例进行质量评估，直接输出JSON格式。

JSON格式要求：
{
    "score": 质量评分(1-10),
    "completeness": 完整性评分(1-10),
    "accuracy": 准确性评分(1-10),
    "coverage": 覆盖度评分(1-10),
    "suggestions": ["优化建议1", "优化建议2"],
    "issues": ["发现的问题"]
}"""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"请对以下测试用例进行质量评估：\n\n{testcases}")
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
                    "score": 0,
                    "completeness": 0,
                    "accuracy": 0,
                    "coverage": 0,
                    "suggestions": [],
                    "issues": [],
                    "raw_output": output[:500]
                }, ensure_ascii=False, indent=2)
        except Exception as e:
            return json.dumps({
                "error": str(e),
                "score": 0
            }, ensure_ascii=False, indent=2)
