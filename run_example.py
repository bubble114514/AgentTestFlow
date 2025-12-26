#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AgentTestFlow系统示例运行脚本
演示完整的测试用例生命周期流程：需求分析 → 测试用例生成 → 执行 → 报告生成
"""

import os
import sys
import json
from dotenv import load_dotenv
from core_process import TestCaseLifecycleManager, AutomatedExecutionManager

# 加载环境变量
load_dotenv()

# 检查必要的环境变量
if not os.getenv("OPENAI_API_KEY"):
    print("⚠️  警告: OPENAI_API_KEY 环境变量未设置")
    print("请从 .env.example 复制到 .env 文件并配置API密钥")

# 示例需求文档
example_requirement = """
用户需求：登录功能测试
1. 用户可以通过用户名和密码登录系统
2. 登录成功后跳转到首页
3. 支持记住用户名功能
4. 提供忘记密码功能入口
5. 登录失败时显示错误提示信息

技术要求：
- 用户名长度：3-20个字符
- 密码长度：6-20个字符
- 密码必须包含至少一个字母和一个数字
- 支持的浏览器：Chrome、Firefox、Safari

接口要求：
- 登录接口：POST /api/v1/auth/login
- 请求参数：username, password, remember_me
- 响应：token, user_info
"""

# 示例执行配置
example_execution_config = {
    "test_output_dir": "./example_test_results",
    "headless": True,  # 是否无头执行浏览器测试
    "timeout": 30,  # 测试超时时间（秒）
    "retry_count": 1,  # 失败重试次数
    "browser": "chromium"  # 浏览器类型
}

def run_lifecycle_example():
    """运行测试用例生命周期示例"""
    print("=" * 60)
    print("🎯 开始测试用例全生命周期演示")
    print("=" * 60)
    
    try:
        # 初始化生命周期管理器
        lifecycle_manager = TestCaseLifecycleManager()
        
        # 1. 需求分析
        print("\n1. 📝 正在分析需求文档...")
        requirement_analysis = lifecycle_manager.analyze_requirement(example_requirement)
        
        if "error" in requirement_analysis:
            print(f"❌ 需求分析失败: {requirement_analysis['error']}")
            return
        
        print("✅ 需求分析完成")
        
        # 2. 生成测试用例
        print("\n2. 📋 正在生成测试用例...")
        test_cases = lifecycle_manager.generate_test_cases(requirement_analysis)
        
        if "error" in test_cases:
            print(f"❌ 测试用例生成失败: {test_cases['error']}")
            return
        
        print("✅ 测试用例生成完成")
        print(f"📊 生成了 {len(test_cases)} 个测试用例")
        
        # 3. 验证测试用例
        print("\n3. ✅ 正在验证测试用例质量...")
        validation_result = lifecycle_manager.validate_test_cases(test_cases)
        
        if "error" in validation_result:
            print(f"❌ 测试用例验证失败: {validation_result['error']}")
            return
        
        print("✅ 测试用例验证完成")
        
        # 4. 生成执行代码
        print("\n4. 💻 正在生成可执行测试代码...")
        execution_codes = lifecycle_manager.generate_execution_code(test_cases)
        
        print("✅ 可执行测试代码生成完成")
        print(f"📁 生成了 {len(execution_codes)} 个测试文件")
        
        # 5. 执行测试用例（可选，会真实运行测试）
        run_tests = input("\n是否执行测试用例？(y/n): ")
        if run_tests.lower() == 'y':
            print("\n5. 🚀 正在执行测试用例...")
            execution_result = lifecycle_manager.execute_test_cases(
                execution_codes, 
                example_execution_config["test_output_dir"]
            )
            
            print(f"✅ 测试用例执行完成，结果: {'成功' if execution_result.get('success') else '失败'}")
            
            # 6. 生成测试报告
            if execution_result.get("success"):
                print("\n6. 📊 正在生成测试报告...")
                report_url = lifecycle_manager.generate_report(
                    f"{example_execution_config['test_output_dir']}/allure-results",
                    f"{example_execution_config['test_output_dir']}/allure-report"
                )
                
                print(f"✅ 测试报告生成完成")
                print(f"📄 报告地址: {report_url}")
        
        print("\n🎉 测试用例全生命周期演示完成！")
        
    except Exception as e:
        print(f"\n❌ 演示过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()

def run_automated_execution_example():
    """运行自动化执行示例"""
    print("\n" + "=" * 60)
    print("🤖 开始自动化执行流程演示")
    print("=" * 60)
    
    try:
        # 初始化自动化执行管理器
        automation_manager = AutomatedExecutionManager()
        
        print("\n🚀 正在运行完整的自动化执行流程...")
        
        # 运行自动化执行流程
        result = automation_manager.run_automated_execution(
            example_requirement,
            example_execution_config
        )
        
        if "error" in result:
            print(f"❌ 自动化执行失败: {result['error']}")
            return
        
        print("\n✅ 自动化执行流程完成！")
        print(f"📋 生成的测试用例数量: {len(result['lifecycle_result']['test_cases'])}")
        print(f"🎯 测试执行状态: {result['execution_result']['status']}")
        
        if 'report_url' in result['execution_result']:
            print(f"📄 测试报告地址: {result['execution_result']['report_url']}")
    
    except Exception as e:
        print(f"\n❌ 自动化执行演示过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()

def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("🧪 AgentTestFlow AI驱动自动化测试平台")
    print("=" * 60)
    print("这是一个基于双Agent架构+MCP协议的AI驱动自动化测试平台")
    print("演示完整的测试用例生命周期流程")
    
    # 检查环境变量
    if not os.getenv("OPENAI_API_KEY"):
        print("\n⚠️  提示: 未设置OPENAI_API_KEY环境变量")
        print("请从.env.example复制到.env文件并配置您的API密钥")
        print("演示将使用模拟数据进行")
    
    # 选择演示模式
    print("\n请选择演示模式:")
    print("1. 🔄 测试用例全生命周期（分步演示）")
    print("2. 🤖 自动化执行流程（完整流程）")
    
    choice = input("\n请输入选择 (1/2): ")
    
    if choice == "1":
        run_lifecycle_example()
    elif choice == "2":
        run_automated_execution_example()
    else:
        print("❌ 无效选择")

if __name__ == "__main__":
    main()
