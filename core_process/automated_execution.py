import json
import logging
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from core_process.test_case_lifecycle import TestCaseLifecycleManager
from framework_tool_layer.test_runner.pytest_runner import PytestRunner
from framework_tool_layer.report_generator.allure_reporter import AllureReporter

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AutomatedExecution")

class AutomatedExecutionManager:
    """自动化执行与结果管理器"""
    
    def __init__(self):
        # 初始化测试用例生命周期管理器
        self.lifecycle_manager = TestCaseLifecycleManager()
        
        # 初始化测试运行器和报告生成器
        self.pytest_runner = PytestRunner()
        self.allure_reporter = AllureReporter()
        
        # 测试执行结果存储
        self.execution_results = []
        
        # 测试报告存储
        self.test_reports = []
    
    def schedule_test_execution(self, test_cases: List[Dict[str, Any]], execution_config: Dict[str, Any]) -> str:
        """调度测试执行"""
        logger.info("开始调度测试执行")
        
        # 生成执行ID
        execution_id = f"exec_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{os.getpid()}"
        
        # 创建执行配置
        config = {
            "execution_id": execution_id,
            "execution_time": datetime.now().isoformat(),
            "test_cases": test_cases,
            "config": execution_config,
            "status": "scheduled"
        }
        
        logger.info(f"测试执行已调度，执行ID: {execution_id}")
        return config
    
    def execute_test_suite(self, execution_config: Dict[str, Any]) -> Dict[str, Any]:
        """执行测试套件"""
        logger.info(f"开始执行测试套件，执行ID: {execution_config['execution_id']}")
        
        # 更新执行状态
        execution_config["status"] = "running"
        execution_config["start_time"] = datetime.now().isoformat()
        
        # 获取测试用例和执行参数
        test_cases = execution_config["test_cases"]
        config_params = execution_config["config"]
        
        # 生成执行代码
        execution_codes = self.lifecycle_manager.generate_execution_code(test_cases)
        
        # 执行测试
        test_output_dir = config_params.get("test_output_dir", f"./test_results/{execution_config['execution_id']}")
        
        # 创建输出目录
        os.makedirs(test_output_dir, exist_ok=True)
        
        execution_result = self.lifecycle_manager.execute_test_cases(execution_codes, test_output_dir)
        
        # 更新执行结果
        execution_config["end_time"] = datetime.now().isoformat()
        execution_config["duration"] = (datetime.fromisoformat(execution_config["end_time"]) - 
                                         datetime.fromisoformat(execution_config["start_time"])).total_seconds()
        
        execution_config["result"] = execution_result
        execution_config["status"] = "completed" if execution_result.get("success") else "failed"
        
        # 保存执行结果
        self.execution_results.append(execution_config)
        
        # 生成测试报告
        if execution_result.get("success"):
            report_url = self.lifecycle_manager.generate_report(
                f"{test_output_dir}/allure-results",
                f"{test_output_dir}/allure-report"
            )
            execution_config["report_url"] = report_url
        
        logger.info(f"测试套件执行完成，执行ID: {execution_config['execution_id']}，状态: {execution_config['status']}")
        return execution_config
    
    def generate_execution_report(self, execution_id: str) -> Dict[str, Any]:
        """生成执行报告"""
        logger.info(f"生成执行报告，执行ID: {execution_id}")
        
        # 查找执行结果
        execution_result = next((result for result in self.execution_results if result["execution_id"] == execution_id), None)
        
        if not execution_result:
            logger.error(f"未找到执行结果，执行ID: {execution_id}")
            return {"error": "未找到执行结果"}
        
        # 构建报告内容
        report = {
            "execution_id": execution_result["execution_id"],
            "execution_time": execution_result["execution_time"],
            "status": execution_result["status"],
            "duration": execution_result["duration"],
            "test_cases_count": len(execution_result["test_cases"]),
            "result": execution_result["result"],
            "report_url": execution_result.get("report_url")
        }
        
        # 保存报告
        self.test_reports.append(report)
        
        logger.info(f"执行报告生成完成，执行ID: {execution_id}")
        return report
    
    def get_execution_history(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """获取执行历史"""
        logger.info(f"获取执行历史，限制: {limit}")
        
        if limit:
            return self.execution_results[-limit:]
        return self.execution_results
    
    def get_test_reports(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """获取测试报告"""
        logger.info(f"获取测试报告，限制: {limit}")
        
        if limit:
            return self.test_reports[-limit:]
        return self.test_reports
    
    def run_automated_execution(self, requirement_content: str, execution_config: Dict[str, Any]) -> Dict[str, Any]:
        """运行自动化执行流程"""
        logger.info("开始运行自动化执行流程")
        
        # 1. 运行完整的测试用例生命周期
        lifecycle_result = self.lifecycle_manager.run_full_lifecycle(requirement_content)
        
        if "error" in lifecycle_result:
            logger.error(f"测试用例生命周期运行失败: {lifecycle_result['error']}")
            return lifecycle_result
        
        # 2. 调度测试执行
        schedule_result = self.schedule_test_execution(
            lifecycle_result["test_cases"],
            execution_config
        )
        
        # 3. 执行测试套件
        execution_result = self.execute_test_suite(schedule_result)
        
        # 4. 生成执行报告
        report = self.generate_execution_report(execution_result["execution_id"])
        
        logger.info("自动化执行流程运行完成")
        return {
            "lifecycle_result": lifecycle_result,
            "execution_result": execution_result,
            "report": report
        }
