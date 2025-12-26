import os
import json
import logging
from typing import Dict, List, Any

class AllureReporter:
    def __init__(self, allure_results_dir: str = "allure-results", allure_report_dir: str = "allure-report"):
        self.allure_results_dir = allure_results_dir
        self.allure_report_dir = allure_report_dir
        self.logger = logging.getLogger(__name__)
        
    def create_test_result(self, test_name: str, status: str, steps: List[Dict[str, any]] = None, attachments: List[Dict[str, any]] = None) -> str:
        """创建Allure测试结果文件
        
        Args:
            test_name: 测试用例名称
            status: 测试状态 (passed, failed, skipped)
            steps: 测试步骤列表
            attachments: 附件列表
            
        Returns:
            生成的结果文件路径
        """
        # 确保结果目录存在
        os.makedirs(self.allure_results_dir, exist_ok=True)
        
        # 创建测试结果数据
        result = {
            "name": test_name,
            "status": status,
            "start": int(os.time() * 1000),
            "stop": int(os.time() * 1000),
            "steps": steps or [],
            "attachments": attachments or []
        }
        
        # 生成文件名
        file_name = f"{test_name.lower().replace(' ', '_')}_{os.getpid()}_{int(os.time())}.json"
        file_path = os.path.join(self.allure_results_dir, file_name)
        
        # 写入结果文件
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        self.logger.info(f"Allure测试结果文件已生成: {file_path}")
        return file_path
        
    def add_attachment(self, test_result_path: str, name: str, source: str, attachment_type: str) -> bool:
        """向测试结果添加附件
        
        Args:
            test_result_path: 测试结果文件路径
            name: 附件名称
            source: 附件源文件路径
            attachment_type: 附件类型 (text/plain, image/png, application/json)
            
        Returns:
            是否成功添加
        """
        try:
            if not os.path.exists(test_result_path):
                self.logger.error(f"测试结果文件不存在: {test_result_path}")
                return False
            
            # 读取现有结果
            with open(test_result_path, "r", encoding="utf-8") as f:
                result = json.load(f)
            
            # 添加附件
            attachment = {
                "name": name,
                "source": source,
                "type": attachment_type
            }
            
            if "attachments" not in result:
                result["attachments"] = []
            
            result["attachments"].append(attachment)
            
            # 保存更新后的结果
            with open(test_result_path, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"附件已添加到测试结果: {test_result_path}")
            return True
        except Exception as e:
            self.logger.error(f"添加附件时出错: {str(e)}")
            return False
            
    def generate_report(self, clean: bool = True) -> Dict[str, any]:
        """生成Allure报告
        
        Args:
            clean: 是否清理旧报告
            
        Returns:
            包含报告生成结果的字典
        """
        from framework_tool_layer.test_runner.pytest_runner import PytestRunner
        
        runner = PytestRunner()
        
        if clean and os.path.exists(self.allure_report_dir):
            import shutil
            shutil.rmtree(self.allure_report_dir)
        
        result = runner.generate_allure_report(self.allure_results_dir, self.allure_report_dir)
        return result
        
    def clear_results(self) -> bool:
        """清理Allure结果目录
        
        Returns:
            是否清理成功
        """
        try:
            if os.path.exists(self.allure_results_dir):
                import shutil
                shutil.rmtree(self.allure_results_dir)
                os.makedirs(self.allure_results_dir)
            
            self.logger.info(f"Allure结果目录已清理: {self.allure_results_dir}")
            return True
        except Exception as e:
            self.logger.error(f"清理Allure结果目录时出错: {str(e)}")
            return False
