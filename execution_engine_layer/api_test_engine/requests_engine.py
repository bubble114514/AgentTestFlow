import requests
import logging
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("RequestsEngine")

class RequestsEngine:
    """基于Requests的API测试引擎"""
    
    def __init__(self):
        self.session = requests.Session()
        self.base_url = ""
        self.headers = {}
        self.cookies = {}
        
    def set_base_url(self, base_url: str):
        """设置API基础URL"""
        self.base_url = base_url.rstrip('/')
        logger.info(f"Base URL set to: {self.base_url}")
    
    def set_headers(self, headers: dict):
        """设置请求头"""
        self.headers.update(headers)
        self.session.headers.update(headers)
        logger.info(f"Headers updated: {self.headers}")
    
    def set_cookies(self, cookies: dict):
        """设置cookies"""
        self.cookies.update(cookies)
        self.session.cookies.update(cookies)
        logger.info(f"Cookies updated: {self.cookies}")
    
    def clear_session(self):
        """清除会话数据"""
        self.session.close()
        self.session = requests.Session()
        self.headers = {}
        self.cookies = {}
        logger.info("Session cleared")
    
    def execute_request(self, method: str, url: str, **kwargs) -> requests.Response:
        """执行API请求"""
        try:
            # 如果是相对路径，添加基础URL
            if not url.startswith('http') and self.base_url:
                full_url = f"{self.base_url}/{url.lstrip('/')}"
            else:
                full_url = url
            
            logger.info(f"Executing {method.upper()} request to: {full_url}")
            
            # 执行请求
            response = self.session.request(method, full_url, **kwargs)
            
            logger.info(f"Response received: {response.status_code} - {response.reason}")
            logger.debug(f"Response body: {response.text[:500]}...")
            
            return response
            
        except Exception as e:
            logger.error(f"Error executing request: {str(e)}")
            raise
    
    def execute_step(self, step: dict) -> dict:
        """执行单个API测试步骤"""
        try:
            action = step.get("action", "").lower()
            target = step.get("target", "")
            value = step.get("value", {})
            expected = step.get("expected", {})
            
            logger.info(f"Executing API step: {action} -> {target}")
            
            if action == "send":
                method = expected.get("method", "get").lower()
                params = value.get("params", {})
                data = value.get("data", {})
                json_data = value.get("json", {})
                headers = value.get("headers", {})
                
                # 执行请求
                response = self.execute_request(
                    method=method,
                    url=target,
                    params=params,
                    data=data,
                    json=json_data or (data if isinstance(data, dict) else None),
                    headers=headers
                )
                
                return {
                    "status": "passed",
                    "response": {
                        "status_code": response.status_code,
                        "headers": dict(response.headers),
                        "body": response.text,
                        "json": response.json() if response.headers.get("Content-Type", "").startswith("application/json") else None
                    }
                }
            
            elif action == "assert":
                # 断言步骤需要在send步骤之后，这里假设之前的响应已经存储
                # 实际实现中可能需要维护上下文
                pass
                
            elif action == "set_header":
                self.set_headers(value)
                return {"status": "passed"}
            
            elif action == "set_cookie":
                self.set_cookies(value)
                return {"status": "passed"}
            
            elif action == "set_base_url":
                self.set_base_url(target)
                return {"status": "passed"}
            
            elif action == "clear_session":
                self.clear_session()
                return {"status": "passed"}
            
            else:
                logger.warning(f"Unknown API action: {action}")
                return {"status": "failed", "error": f"Unknown action: {action}"}
                
        except Exception as e:
            logger.error(f"Error executing API step: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    def execute_testcase(self, testcase: dict) -> dict:
        """执行完整的API测试用例"""
        result = {
            "test_name": testcase.get("name", "unnamed_api_test"),
            "status": "passed",
            "steps": [],
            "responses": [],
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
                    exec_result = self.execute_step(step)
                    
                    if exec_result.get("status") == "passed":
                        if "response" in exec_result:
                            step_result["response"] = exec_result["response"]
                            result["responses"].append(exec_result["response"])
                    else:
                        step_result["status"] = "failed"
                        step_result["error"] = exec_result.get("error")
                        result["status"] = "failed"
                        result["error"] = exec_result.get("error")
                        
                except Exception as e:
                    step_result["status"] = "failed"
                    step_result["error"] = str(e)
                    result["status"] = "failed"
                    result["error"] = str(e)
                
                result["steps"].append(step_result)
                
                # 如果步骤失败且不是最后一步，是否继续执行可以通过配置控制
                if result["status"] == "failed":
                    break
            
        except Exception as e:
            result["status"] = "failed"
            result["error"] = str(e)
        
        return result
    
    def validate_response(self, response: requests.Response, expected: dict) -> bool:
        """验证API响应"""
        try:
            all_passed = True
            validation_results = {}
            
            # 验证状态码
            if "status_code" in expected:
                status_passed = response.status_code == expected["status_code"]
                validation_results["status_code"] = status_passed
                all_passed = all_passed and status_passed
                if not status_passed:
                    logger.error(f"Status code validation failed: expected {expected['status_code']}, got {response.status_code}")
            
            # 验证响应头
            if "headers" in expected:
                for header_name, expected_value in expected["headers"].items():
                    actual_value = response.headers.get(header_name, "")
                    header_passed = expected_value in actual_value
                    validation_results[f"header_{header_name}"] = header_passed
                    all_passed = all_passed and header_passed
                    if not header_passed:
                        logger.error(f"Header validation failed: {header_name} - expected '{expected_value}', got '{actual_value}'")
            
            # 验证JSON响应体
            if "json" in expected and response.headers.get("Content-Type", "").startswith("application/json"):
                response_json = response.json()
                for key_path, expected_value in expected["json"].items():
                    # 支持简单的点表示法，如 "data.user.name"
                    keys = key_path.split(".")
                    actual_value = response_json
                    
                    try:
                        for key in keys:
                            actual_value = actual_value[key]
                        
                        json_passed = actual_value == expected_value
                        validation_results[f"json_{key_path}"] = json_passed
                        all_passed = all_passed and json_passed
                        
                        if not json_passed:
                            logger.error(f"JSON validation failed: {key_path} - expected '{expected_value}', got '{actual_value}'")
                            
                    except (KeyError, TypeError) as e:
                        validation_results[f"json_{key_path}"] = False
                        all_passed = False
                        logger.error(f"JSON path not found: {key_path} - {str(e)}")
            
            # 验证响应文本
            if "text" in expected:
                text_passed = expected["text"] in response.text
                validation_results["text"] = text_passed
                all_passed = all_passed and text_passed
                if not text_passed:
                    logger.error(f"Text validation failed: expected '{expected['text']}' not found in response")
            
            logger.info(f"Response validation results: {validation_results}")
            return all_passed
            
        except Exception as e:
            logger.error(f"Error validating response: {str(e)}")
            return False
