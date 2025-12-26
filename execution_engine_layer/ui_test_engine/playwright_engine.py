from playwright.sync_api import sync_playwright
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PlaywrightEngine")

class PlaywrightEngine:
    """基于Playwright的UI测试引擎"""
    
    def __init__(self, browser_type: str = "chromium", headless: bool = False):
        self.browser_type = browser_type
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        
    def __enter__(self):
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()
    
    def start(self):
        """启动Playwright和浏览器"""
        logger.info(f"Starting Playwright with {self.browser_type} browser (headless: {self.headless})")
        self.playwright = sync_playwright().start()
        
        browser_cls = getattr(self.playwright, self.browser_type)
        self.browser = browser_cls.launch(headless=self.headless)
        self.context = self.browser.new_context()
        self.page = self.context.new_page()
        
        logger.info("Playwright engine started successfully")
    
    def stop(self):
        """停止Playwright和浏览器"""
        if self.browser:
            logger.info("Closing browser")
            self.browser.close()
        if self.playwright:
            logger.info("Stopping Playwright")
            self.playwright.stop()
        
    def execute_step(self, step: dict) -> bool:
        """执行单个测试步骤"""
        try:
            action = step.get("action", "").lower()
            target = step.get("target", "")
            value = step.get("value", "")
            expected = step.get("expected", "")
            
            logger.info(f"Executing step: {action} -> {target} (value: {value}, expected: {expected})")
            
            if action == "navigate":
                self.page.goto(target, wait_until="load")
            elif action == "click":
                self.page.click(target, timeout=30000)
            elif action == "input":
                self.page.fill(target, value)
            elif action == "clear":
                self.page.fill(target, "")
            elif action == "select":
                self.page.select_option(target, value)
            elif action == "wait":
                if isinstance(value, int):
                    time.sleep(value / 1000)
                else:
                    self.page.wait_for_timeout(int(value))
            elif action == "assert":
                if "text" in expected.lower():
                    self.page.wait_for_selector(target, has_text=expected, timeout=30000)
                elif "element" in expected.lower():
                    self.page.wait_for_selector(target, timeout=30000)
                else:
                    assert expected in self.page.content(), f"Assertion failed: '{expected}' not found in page content"
            elif action == "check":
                self.page.check(target)
            elif action == "uncheck":
                self.page.uncheck(target)
            elif action == "hover":
                self.page.hover(target)
            elif action == "press":
                self.page.press(target, value)
            else:
                logger.warning(f"Unknown action: {action}")
                return False
            
            logger.info(f"Step executed successfully: {action}")
            return True
            
        except Exception as e:
            logger.error(f"Error executing step: {str(e)}")
            raise
    
    def take_screenshot(self, path: str) -> bool:
        """截取当前页面截图"""
        try:
            self.page.screenshot(path=path)
            logger.info(f"Screenshot taken: {path}")
            return True
        except Exception as e:
            logger.error(f"Error taking screenshot: {str(e)}")
            return False
    
    def execute_testcase(self, testcase: dict) -> dict:
        """执行完整的测试用例"""
        result = {
            "test_name": testcase.get("name", "unnamed_test"),
            "status": "passed",
            "steps": [],
            "screenshots": [],
            "error": None
        }
        
        try:
            steps = testcase.get("steps", [])
            
            for i, step in enumerate(steps):
                step_result = {
                    "step_index": i + 1,
                    "action": step.get("action", ""),
                    "status": "passed"
                }
                
                try:
                    # 执行步骤
                    self.execute_step(step)
                    
                    # 截取截图
                    screenshot_path = f"screenshot_{testcase.get('name', 'test')}_step_{i+1}.png"
                    self.take_screenshot(screenshot_path)
                    step_result["screenshot"] = screenshot_path
                    result["screenshots"].append(screenshot_path)
                    
                except Exception as e:
                    step_result["status"] = "failed"
                    step_result["error"] = str(e)
                    result["status"] = "failed"
                    result["error"] = str(e)
                    
                    # 截取失败截图
                    screenshot_path = f"screenshot_{testcase.get('name', 'test')}_failed_{i+1}.png"
                    self.take_screenshot(screenshot_path)
                    step_result["screenshot"] = screenshot_path
                    result["screenshots"].append(screenshot_path)
                    
                    # 停止执行后续步骤
                    result["steps"].append(step_result)
                    break
                
                result["steps"].append(step_result)
            
        except Exception as e:
            result["status"] = "failed"
            result["error"] = str(e)
        
        return result
