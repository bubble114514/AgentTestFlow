# AgentTestFlow - AI驱动自动化测试平台

AgentTestFlow是一个基于双Agent架构+MCP协议+全流程闭环的AI驱动自动化测试解决方案。

## 核心功能

### 🤖 智能决策层
- **双Agent架构**：需求分析Agent和测试用例生成Agent协同工作
- **MCP协议**：灵活的Agent间通信协议，支持消息传递和响应处理
- **LangChain集成**：连接大模型和工具，支持文档加载、向量存储和智能分析

### 🚀 执行引擎层
- **NLP到执行**：将自然语言测试用例转换为结构化执行指令
- **UI自动化**：基于Playwright的界面自动化测试引擎
- **API自动化**：基于Requests的接口自动化测试引擎

### 🛠️ 框架工具层
- **Pytest集成**：灵活的测试用例调度和执行
- **Allure报告**：可视化的测试报告生成

### 💾 数据管理层
- **Django REST Framework**：RESTful API构建和数据管理
- **PostgreSQL**：可靠的数据库存储（支持SQLite开发）

## 快速开始

### 1. 环境准备

#### 安装依赖
```bash
python -m pip install -r requirements.txt
```

#### 配置环境变量
从示例文件复制并配置环境变量：
```bash
cp .env.example .env
```

编辑`.env`文件，配置必要的环境变量：
- `OPENAI_API_KEY`：OpenAI API密钥
- `DB_*`：数据库连接配置（可选）
- 其他配置根据需要调整

### 2. 运行示例

执行示例脚本，体验完整的测试用例生命周期：
```bash
python run_example.py
```

示例将演示：
- 📝 需求分析：从自然语言需求提取测试点
- 📋 测试用例生成：创建结构化测试用例
- ✅ 测试用例验证：确保用例质量
- 💻 执行代码生成：转换为可执行测试代码
- 🚀 测试执行：运行自动化测试
- 📊 报告生成：生成可视化测试报告

### 3. 启动数据管理层

初始化并启动Django服务：
```bash
cd data_management_layer
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

访问API接口：
- 测试用例管理：http://localhost:8000/api/testcases/
- 测试执行管理：http://localhost:8000/api/testexecutions/

## 目录结构

```
AgentTestFlow/
├── core_process/                  # 核心流程管理
│   ├── test_case_lifecycle.py    # 测试用例生命周期管理器
│   └── automated_execution.py    # 自动化执行管理器
├── intelligent_decision_layer/   # 智能决策层
│   ├── agent_engine/             # Agent引擎
│   ├── mcp_protocol/             # MCP协议
│   └── langchain_integration/    # LangChain集成
├── execution_engine_layer/       # 执行引擎层
│   ├── nlp_to_execution/         # 自然语言转执行
│   ├── ui_test_engine/           # UI测试引擎
│   └── api_test_engine/          # API测试引擎
├── framework_tool_layer/         # 框架工具层
│   ├── test_runner/              # 测试运行器
│   └── report_generator/         # 报告生成器
├── data_management_layer/        # 数据管理层
│   ├── test_platform/            # Django项目
│   └── test_management/          # 测试管理应用
├── logs/                         # 日志目录
├── test_results/                 # 测试结果目录
├── .env.example                  # 环境变量示例
├── run_example.py                # 示例运行脚本
└── requirements.txt              # 项目依赖
```

## 核心流程

### 1. 测试用例全生命周期闭环
```
需求输入 → 需求分析 → 测试用例生成 → 用例验证 → 执行代码生成 → 测试执行 → 结果管理
```

### 2. 自动化执行与结果管理
```
测试套件创建 → 执行调度 → 并行执行 → 结果收集 → 报告生成 → 质量分析
```

## 技术栈

| 类别 | 技术 | 用途 |
|------|------|------|
| 智能决策 | LangChain, OpenAI, Ollama | 自然语言处理、智能分析 |
| 执行引擎 | Playwright, Requests | UI/API自动化测试 |
| 测试框架 | Pytest, Allure | 测试执行、报告生成 |
| 数据管理 | Django REST Framework, PostgreSQL | API构建、数据存储 |
| 开发工具 | Python, dotenv | 项目开发、环境配置 |

## 许可证

MIT License
