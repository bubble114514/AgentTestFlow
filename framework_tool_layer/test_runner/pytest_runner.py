import os
import subprocess
import logging
from typing import List, Dict, Optional

class PytestRunner:
    def __init__(self, working_dir: str = None):
        self.working_dir = working_dir or os.getcwd()
        self.logger = logging.getLogger(__name__)
        
    def run_tests(self, test_files: List[str] = None, test_dir: str = None, allure_dir: str = None, pytest_args: List[str] = None) -> Dict[str, any]:
        """执行测试用例
        
        Args:
            test_files: 要执行的测试文件列表
            test_dir: 要执行的测试目录
            allure_dir: Allure报告输出目录
            pytest_args: 额外的pytest参数
            
        Returns:
            包含执行结果的字典
        """
        cmd = ["python", "-m", "pytest"]
        
        # 添加测试文件或目录
        if test_files:
            cmd.extend(test_files)
        elif test_dir:
            cmd.append(test_dir)
        
        # 添加Allure参数
        if allure_dir:
            cmd.extend([f"--alluredir={allure_dir}"])
        
        # 添加额外参数
        if pytest_args:
            cmd.extend(pytest_args)
        
        self.logger.info(f"执行测试命令: {' '.join(cmd)}")
        
        try:
            result = subprocess.run(
                cmd,
                cwd=self.working_dir,
                capture_output=True,
                text=True,
                check=False
            )
            
            return {
                "success": result.returncode == 0,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "command": ' '.join(cmd)
            }
        except Exception as e:
            self.logger.error(f"执行测试时出错: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "command": ' '.join(cmd)
            }
            
    def generate_allure_report(self, allure_dir: str, report_dir: str = None) -> Dict[str, any]:
        """生成Allure报告
        
        Args:
            allure_dir: 包含测试结果的目录
            report_dir: 生成报告的目录
            
        Returns:
            包含报告生成结果的字典
        """
        cmd = ["allure", "generate"]
        
        if report_dir:
            cmd.extend([allure_dir, "-o", report_dir])
        else:
            cmd.append(allure_dir)
        
        cmd.append("--clean")
        
        self.logger.info(f"生成Allure报告命令: {' '.join(cmd)}")
        
        try:
            result = subprocess.run(
                cmd,
                cwd=self.working_dir,
                capture_output=True,
                text=True,
                check=False
            )
            
            return {
                "success": result.returncode == 0,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "command": ' '.join(cmd)
            }
        except Exception as e:
            self.logger.error(f"生成Allure报告时出错: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "command": ' '.join(cmd)
            }
            
    def open_allure_report(self, report_dir: str) -> Dict[str, any]:
        """打开Allure报告
        
        Args:
            report_dir: 报告目录
            
        Returns:
            包含打开结果的字典
        """
        cmd = ["allure", "open", report_dir]
        
        self.logger.info(f"打开Allure报告命令: {' '.join(cmd)}")
        
        try:
            result = subprocess.run(
                cmd,
                cwd=self.working_dir,
                capture_output=True,
                text=True,
                check=False
            )
            
            return {
                "success": result.returncode == 0,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "command": ' '.join(cmd)
            }
        except Exception as e:
            self.logger.error(f"打开Allure报告时出错: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "command": ' '.join(cmd)
            }
