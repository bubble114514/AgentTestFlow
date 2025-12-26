class ExecutionGenerator:
    """将结构化执行指令转换为可执行代码"""
    
    def __init__(self):
        self.ui_template = """
import pytest
from playwright.sync_api import sync_playwright

@pytest.fixture
    def browser():
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            context = browser.new_context()
            page = context.new_page()
            yield page
            browser.close()

def test_{test_name}(browser):
    page = browser
    {test_steps}
        """
        
        self.api_template = """
import pytest
import requests


def test_{test_name}():
    {test_steps}
        """
    
    def generate_ui_code(self, execution_instructions: dict) -> str:
        """生成UI测试代码（基于Playwright）"""
        test_name = execution_instructions.get("name", "ui_test").lower().replace(" ", "_")
        steps = execution_instructions.get("steps", [])
        
        # 生成测试步骤代码
        test_steps = []
        for i, step in enumerate(steps):
            action = step.get("action", "").lower()
            target = step.get("target", "")
            value = step.get("value", "")
            expected = step.get("expected", "")
            
            if action == "navigate":
                test_steps.append(f"    page.goto('{target}')")
            elif action == "click":
                test_steps.append(f"    page.click('{target}')")
            elif action == "input":
                test_steps.append(f"    page.fill('{target}', '{value}')")
            elif action == "assert":
                if "text" in expected.lower():
                    test_steps.append(f"    page.wait_for_selector('{target}', has_text='{expected}')")
                elif "element" in expected.lower():
                    test_steps.append(f"    page.wait_for_selector('{target}')")
                else:
                    test_steps.append(f"    assert '{expected}' in page.content()")
            elif action == "wait":
                test_steps.append(f"    page.wait_for_timeout({value})")
            
            # 添加截图功能
            test_steps.append(f"    page.screenshot(path='screenshot_step_{i+1}.png')")
        
        test_steps_str = "\n    ".join(test_steps)
        
        return self.ui_template.format(
            test_name=test_name,
            test_steps=test_steps_str
        )
    
    def generate_api_code(self, execution_instructions: dict) -> str:
        """生成API测试代码（基于Requests）"""
        test_name = execution_instructions.get("name", "api_test").lower().replace(" ", "_")
        steps = execution_instructions.get("steps", [])
        
        # 生成测试步骤代码
        test_steps = []
        response_var = "response"
        
        for step in steps:
            action = step.get("action", "").lower()
            target = step.get("target", "")
            value = step.get("value", {})
            expected = step.get("expected", {})
            
            if action == "send":
                method = expected.get("method", "get").lower()
                
                if method == "get":
                    test_steps.append(f"    {response_var} = requests.get('{target}', params={value})")
                elif method == "post":
                    test_steps.append(f"    {response_var} = requests.post('{target}', json={value})")
                elif method == "put":
                    test_steps.append(f"    {response_var} = requests.put('{target}', json={value})")
                elif method == "delete":
                    test_steps.append(f"    {response_var} = requests.delete('{target}')")
            elif action == "assert":
                if isinstance(expected, dict):
                    if "status_code" in expected:
                        test_steps.append(f"    assert {response_var}.status_code == {expected['status_code']}")
                    if "content" in expected:
                        test_steps.append(f"    assert '{expected['content']}' in {response_var}.text")
                    if "json" in expected:
                        for key, val in expected['json'].items():
                            test_steps.append(f"    assert {response_var}.json()['{key}'] == '{val}'")
        
        test_steps_str = "\n    ".join(test_steps)
        
        return self.api_template.format(
            test_name=test_name,
            test_steps=test_steps_str
        )
    
    def generate_execution_code(self, execution_instructions: dict) -> str:
        """根据执行指令类型生成相应的测试代码"""
        test_type = execution_instructions.get("type", "ui").lower()
        
        if test_type == "ui":
            return self.generate_ui_code(execution_instructions)
        elif test_type == "api":
            return self.generate_api_code(execution_instructions)
        else:
            raise ValueError(f"不支持的测试类型: {test_type}")
