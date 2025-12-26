import json
import logging
from typing import Dict, Any, List
from intelligent_decision_layer.mcp_protocol.protocol import MCPProtocol
from intelligent_decision_layer.mcp_protocol.message import MCPMessage
from intelligent_decision_layer.agent_engine.requirement_agent import RequirementAgent
from intelligent_decision_layer.agent_engine.testcase_agent import TestCaseAgent
from execution_engine_layer.nlp_to_execution.execution_generator import ExecutionGenerator
from framework_tool_layer.test_runner.pytest_runner import PytestRunner
from framework_tool_layer.report_generator.allure_reporter import AllureReporter

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TestCaseLifecycle")

class TestCaseLifecycleManager:
    """测试用例全生命周期管理器"""
    
    def __init__(self):
        # 初始化MCP协议
        self.mcp_protocol = MCPProtocol()
        
        # 初始化各个Agent
        self.requirement_agent = RequirementAgent()
        self.testcase_agent = TestCaseAgent()
        
        # 初始化执行引擎
        self.execution_generator = ExecutionGenerator()
        
        # 初始化测试运行器和报告生成器
        self.pytest_runner = PytestRunner()
        self.allure_reporter = AllureReporter()
        
        # 注册Agent到MCP协议
        self._register_agents()
    
    def _register_agents(self):
        """注册Agent到MCP协议"""
        # 注册需求分析Agent
        def requirement_agent_handler(message: MCPMessage) -> MCPMessage:
            if message.action == "analyze":
                result = self.requirement_agent.analyze_requirement(message.content)
                return self.mcp_protocol.create_message(
                    sender="requirement_agent",
                    receiver=message.sender,
                    action="analyze_response",
                    content=result,
                    message_type="response"
                )
            return self.mcp_protocol.create_message(
                sender="requirement_agent",
                receiver=message.sender,
                action="error",
                content="不支持的动作",
                message_type="response"
            )
        
        # 注册测试用例生成Agent
        def testcase_agent_handler(message: MCPMessage) -> MCPMessage:
            if message.action == "generate":
                result = self.testcase_agent.generate_testcases(message.content)
                return self.mcp_protocol.create_message(
                    sender="testcase_agent",
                    receiver=message.sender,
                    action="generate_response",
                    content=result,
                    message_type="response"
                )
            elif message.action == "validate":
                result = self.testcase_agent.validate_testcases(message.content)
                return self.mcp_protocol.create_message(
                    sender="testcase_agent",
                    receiver=message.sender,
                    action="validate_response",
                    content=result,
                    message_type="response"
                )
            return self.mcp_protocol.create_message(
                sender="testcase_agent",
                receiver=message.sender,
                action="error",
                content="不支持的动作",
                message_type="response"
            )
        
        # 注册Agent
        self.mcp_protocol.register_agent("requirement_agent", requirement_agent_handler)
        self.mcp_protocol.register_agent("testcase_agent", testcase_agent_handler)
    
    def analyze_requirement(self, requirement_content: str) -> Dict[str, Any]:
        """分析需求文档"""
        logger.info("开始分析需求文档")
        
        # 创建并发送需求分析请求
        message = self.mcp_protocol.create_message(
            sender="core_process",
            receiver="requirement_agent",
            action="analyze",
            content=requirement_content
        )
        
        # 获取响应
        response = self.mcp_protocol.send_message(message)
        
        if response and response.action == "analyze_response":
            logger.info("需求分析完成")
            # 解析JSON响应
            try:
                return json.loads(response.content)
            except json.JSONDecodeError:
                logger.error("需求分析结果格式错误，返回原始内容")
                return {"raw": response.content}
        else:
            logger.error("需求分析失败")
            return {"error": "需求分析失败"}
    
    def generate_test_cases(self, requirement_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """生成测试用例"""
        logger.info("开始生成测试用例")
        
        # 创建并发送测试用例生成请求
        message = self.mcp_protocol.create_message(
            sender="core_process",
            receiver="testcase_agent",
            action="generate",
            content=json.dumps(requirement_analysis)
        )
        
        # 获取响应
        response = self.mcp_protocol.send_message(message)
        
        if response and response.action == "generate_response":
            logger.info("测试用例生成完成")
            # 解析JSON响应
            try:
                return json.loads(response.content)
            except json.JSONDecodeError:
                logger.error("测试用例格式错误，返回原始内容")
                return {"raw": response.content}
        else:
            logger.error("测试用例生成失败")
            return {"error": "测试用例生成失败"}
    
    def validate_test_cases(self, test_cases: List[Dict[str, Any]]) -> Dict[str, Any]:
        """验证测试用例质量"""
        logger.info("开始验证测试用例质量")
        
        # 创建并发送测试用例验证请求
        message = self.mcp_protocol.create_message(
            sender="core_process",
            receiver="testcase_agent",
            action="validate",
            content=json.dumps(test_cases)
        )
        
        # 获取响应
        response = self.mcp_protocol.send_message(message)
        
        if response and response.action == "validate_response":
            logger.info("测试用例验证完成")
            # 解析JSON响应
            try:
                return json.loads(response.content)
            except json.JSONDecodeError:
                logger.error("测试用例验证结果格式错误，返回原始内容")
                return {"raw": response.content}
        else:
            logger.error("测试用例验证失败")
            return {"error": "测试用例验证失败"}
    
    def generate_execution_code(self, test_cases: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """生成可执行测试代码"""
        logger.info("开始生成可执行测试代码")
        
        execution_codes = []
        
        for test_case in test_cases:
            test_type = test_case.get("test_type", "功能").lower()
            
            # 根据测试类型生成不同的执行代码
            if test_type in ["ui", "界面"]:
                # 构建执行指令
                execution_instructions = {
                    "name": test_case.get("name", "ui_test"),
                    "steps": []
                }
                
                # 将测试步骤转换为执行指令
                for step in test_case.get("steps", []):
                    execution_instructions["steps"].append({
                        "action": "click" if "点击" in step else "input" if "输入" in step else "navigate" if "访问" in step else "assert",
                        "target": "" # 需要进一步解析目标元素
                    })
                
                # 生成UI测试代码
                code = self.execution_generator.generate_ui_code(execution_instructions)
                execution_codes.append({
                    "test_case_name": test_case.get("name"),
                    "test_type": "ui",
                    "code": code
                })
            
            elif test_type in ["api", "接口"]:
                # 构建执行指令
                execution_instructions = {
                    "name": test_case.get("name", "api_test"),
                    "steps": []
                }
                
                # 将测试步骤转换为执行指令
                for step in test_case.get("steps", []):
                    execution_instructions["steps"].append({
                        "action": "send",
                        "target": "" # 需要进一步解析API地址
                    })
                
                # 生成API测试代码
                code = self.execution_generator.generate_api_code(execution_instructions)
                execution_codes.append({
                    "test_case_name": test_case.get("name"),
                    "test_type": "api",
                    "code": code
                })
        
        logger.info("可执行测试代码生成完成")
        return execution_codes
    
    def execute_test_cases(self, execution_codes: List[Dict[str, str]], test_output_dir: str = "./test_results") -> Dict[str, Any]:
        """执行测试用例"""
        logger.info("开始执行测试用例")
        
        # 保存测试代码到文件
        test_files = []
        for i, exec_code in enumerate(execution_codes):
            test_file = f"{test_output_dir}/test_{i}_{exec_code['test_case_name'].lower().replace(' ', '_')}.py"
            with open(test_file, "w", encoding="utf-8") as f:
                f.write(exec_code["code"])
            test_files.append(test_file)
        
        # 执行测试
        result = self.pytest_runner.run_tests(
            test_files=test_files,
            allure_dir=f"{test_output_dir}/allure-results"
        )
        
        logger.info("测试用例执行完成")
        return result
    
    def generate_report(self, allure_results_dir: str, report_output_dir: str) -> str:
        """生成测试报告"""
        logger.info("开始生成测试报告")
        
        # 生成Allure报告
        report_url = self.allure_reporter.generate_report(allure_results_dir, report_output_dir)
        
        logger.info("测试报告生成完成")
        return report_url
    
    def run_full_lifecycle(self, requirement_content: str, test_output_dir: str = "./test_results") -> Dict[str, Any]:
        """运行完整的测试用例生命周期"""
        logger.info("开始运行测试用例全生命周期")
        
        # 1. 需求分析
        requirement_analysis = self.analyze_requirement(requirement_content)
        if "error" in requirement_analysis:
            return requirement_analysis
        
        # 2. 生成测试用例
        test_cases = self.generate_test_cases(requirement_analysis)
        if "error" in test_cases:
            return test_cases
        
        # 3. 验证测试用例
        validation_result = self.validate_test_cases(test_cases)
        if "error" in validation_result:
            return validation_result
        
        # 4. 生成执行代码
        execution_codes = self.generate_execution_code(test_cases)
        
        # 5. 执行测试用例
        execution_result = self.execute_test_cases(execution_codes, test_output_dir)
        
        # 6. 生成测试报告
        if execution_result.get("success"):
            report_url = self.generate_report(
                f"{test_output_dir}/allure-results",
                f"{test_output_dir}/allure-report"
            )
        else:
            report_url = None
        
        # 7. 整合结果
        lifecycle_result = {
            "requirement_analysis": requirement_analysis,
            "test_cases": test_cases,
            "validation_result": validation_result,
            "execution_result": execution_result,
            "report_url": report_url
        }
        
        logger.info("测试用例全生命周期运行完成")
        return lifecycle_result
