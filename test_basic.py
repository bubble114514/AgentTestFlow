#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AgentTestFlow系统基本功能测试
测试核心模块的导入和基本功能
"""

import os
import sys
import json

print("=" * 60)
print("🧪 AgentTestFlow 系统基本功能测试")
print("=" * 60)

# 测试1: 检查核心目录结构
def test_directory_structure():
    print("\n1. 检查核心目录结构...")
    
    required_directories = [
        "core_process",
        "intelligent_decision_layer",
        "execution_engine_layer",
        "framework_tool_layer",
        "data_management_layer"
    ]
    
    missing_dirs = []
    for directory in required_directories:
        if not os.path.exists(directory):
            missing_dirs.append(directory)
    
    if missing_dirs:
        print(f"❌ 缺少核心目录: {missing_dirs}")
        return False
    else:
        print(f"✅ 所有核心目录都存在: {required_directories}")
        return True

# 测试2: 检查核心文件
def test_core_files():
    print("\n2. 检查核心文件...")
    
    required_files = [
        "core_process/test_case_lifecycle.py",
        "core_process/automated_execution.py",
        "intelligent_decision_layer/mcp_protocol/protocol.py",
        "intelligent_decision_layer/mcp_protocol/message.py",
        "execution_engine_layer/nlp_to_execution/execution_generator.py",
        "framework_tool_layer/test_runner/pytest_runner.py",
        "data_management_layer/test_management/models.py"
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ 缺少核心文件: {missing_files}")
        return False
    else:
        print(f"✅ 所有核心文件都存在")
        return True

# 测试3: 检查依赖文件
def test_dependency_files():
    print("\n3. 检查依赖文件...")
    
    dependency_files = [
        "requirements.txt",
        ".env.example",
        "run_example.py",
        "README.md"
    ]
    
    missing_files = []
    for file in dependency_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ 缺少依赖文件: {missing_files}")
        return False
    else:
        print(f"✅ 所有依赖文件都存在")
        return True

# 测试4: 检查MCP协议的基本功能
def test_mcp_protocol():
    print("\n4. 测试MCP协议基本功能...")
    
    try:
        sys.path.append(".")
        from intelligent_decision_layer.mcp_protocol.protocol import MCPProtocol
        from intelligent_decision_layer.mcp_protocol.message import MCPMessage
        
        # 初始化MCP协议
        mcp = MCPProtocol()
        print("✅ MCPProtocol类导入成功")
        
        # 测试创建消息
        message = mcp.create_message(
            sender="test_sender",
            receiver="test_receiver",
            action="test_action",
            content={"test": "content"}
        )
        print("✅ 消息创建成功")
        
        # 测试消息JSON序列化
        json_str = message.to_json()
        print("✅ 消息JSON序列化成功")
        
        # 测试消息JSON反序列化
        message_from_json = MCPMessage.from_json(json_str)
        print("✅ 消息JSON反序列化成功")
        
        return True
        
    except ImportError as e:
        print(f"❌ MCP协议导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ MCP协议功能测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

# 运行所有测试
def run_all_tests():
    tests = [
        test_directory_structure,
        test_core_files,
        test_dependency_files,
        test_mcp_protocol
    ]
    
    results = []
    for test in tests:
        result = test()
        results.append(result)
    
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)
    
    passed = sum(results)
    total = len(results)
    
    print(f"✅ 通过测试: {passed}/{total}")
    print(f"❌ 失败测试: {total - passed}/{total}")
    
    if passed == total:
        print("\n🎉 所有基本功能测试通过！")
        return 0
    else:
        print("\n⚠️  部分测试失败，请检查系统配置")
        return 1

if __name__ == "__main__":
    sys.exit(run_all_tests())
