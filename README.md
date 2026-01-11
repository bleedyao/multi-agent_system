# Multi-Agent System with LangGraph

基于 **LangGraph**（LangChain 的状态图扩展）构建的多智能体系统，包含三个角色智能体、两个外部工具（通过 MCP 协议模拟）、记忆持久化、条件路由和动态决策。

## ✅ 功能概览

- **三个角色智能体**：
  - `SummarizerAgent`：总结历史对话，当消息超过5条且无摘要时自动触发
  - `PlannerAgent`：根据总结和最新消息决定下一步行动，判断是否需要调用工具
  - `ResponderAgent`：基于摘要和工具结果生成最终回复给用户

- **两个外部工具**（通过 MCP 风格模拟）：
  - `search_tool`：模拟网络搜索工具
  - `database_query_tool`：模拟数据库查询工具

- **记忆持久化**：使用 JSON 文件（`conversation_memory.json`）存储对话历史和摘要，支持跨会话记忆

- **条件路由 & 动态决策**：
  - 根据消息数量自动决定是否需要总结
  - Planner 智能判断是否需要调用工具
  - 工具调用后自动路由到 Responder

- **多轮对话支持**：每次新消息都加载历史并更新状态

## 📦 安装依赖

```bash
pip install -r requirements.txt
```

## 🔧 配置

程序启动时会交互式提示输入以下环境变量：

- `DEEPSEEK_API_KEY`: DeepSeek API 密钥
- `DEEPSEEK_BASE_URL`: DeepSeek API 基础 URL
- `LANGSMITH_TRACING`: LangSmith 追踪开关（可选）
- `LANGSMITH_ENDPOINT`: LangSmith 端点（可选）
- `LANGSMITH_API_KEY`: LangSmith API 密钥（可选）
- `LANGSMITH_PROJECT`: LangSmith 项目名称（可选）
- `OPENAI_API_KEY`: OpenAI API 密钥（可选，如果使用 OpenAI 模型）

**注意**：当前代码使用 DeepSeek 作为 LLM 提供商，模型为 `deepseek-chat`。

## 🚀 运行

```bash
python main.py
```

## 🔄 工作流程

```
START
  ↓
[should_summarize] → 判断是否需要总结
  ├─ 消息数 > 5 且无摘要 → "summarizer"
  └─ 否则 → "planner"
  ↓
[summarizer] → 总结对话历史
  ↓
[planner] → 分析用户意图，决定下一步
  ├─ 需要工具 → "tools"
  └─ 不需要 → "responder"
  ↓
[tools] → 执行工具调用（search_tool 或 database_query_tool）
  ↓
[responder] → 生成最终回复
  ↓
END
```

**详细流程**：
1. 用户输入消息
2. 系统检查历史长度：如果消息数 > 5 且无摘要，则触发 `SummarizerAgent` 总结历史
3. `PlannerAgent` 分析用户意图，决定是否需要调用工具
4. 如果需要工具，`ToolNode` 自动执行工具调用
5. `ResponderAgent` 基于摘要和工具结果生成自然语言回复
6. 所有状态（消息+摘要）保存到 `conversation_memory.json`
7. 下次启动时自动加载，实现**跨会话记忆**

## 📁 项目结构

```
.
├── __init__.py          # 包初始化
├── state.py             # 状态定义
├── tools.py             # 外部工具（MCP 风格）
├── agents.py            # 智能体节点定义
├── router.py            # 条件路由逻辑
├── memory.py            # 记忆持久化
├── graph_builder.py     # 图构建器
├── main.py              # 主程序
├── requirements.txt     # 依赖列表
├── .env.example         # 环境变量示例
└── README.md            # 项目文档
```

## 🧠 核心组件说明

### 状态（State）
`AgentState`（定义在 `state.py`）定义了整个工作流的状态结构：
- `messages`: 消息列表（支持 LangChain 消息对象和字典格式）
- `summary`: 对话摘要字符串
- `next_agent`: 下一个要执行的智能体（"summarizer" | "planner" | "responder" | "tools" | "end"）
- `tool_calls`: 工具调用列表
- `needs_summary`: 是否需要总结的布尔标志
- `tool_responses`: 工具执行结果列表

### 智能体（Agents）
定义在 `agents.py` 中：
- **SummarizerAgent** (`summarizer_agent`): 使用 LLM 总结对话历史，当消息超过5条且无摘要时触发
- **PlannerAgent** (`planner_agent`): 分析用户意图，使用 `bind_tools` 绑定工具，决定是否需要调用工具
- **ResponderAgent** (`responder_agent`): 基于摘要和工具结果生成最终回复
- **ToolNode**: 使用 LangGraph 的 `ToolNode` 自动执行工具调用

### 路由（Router）
定义在 `router.py` 中：
- `should_summarize`: 判断是否需要先总结（超过5条消息且无摘要时返回 "summarizer"，否则返回 "planner"）
- `route_next`: 根据 state 中的 `next_agent` 字段路由到下一个节点

### 工具（Tools）
定义在 `tools.py` 中，使用 `@tool` 装饰器：
- `search_tool`: 模拟网络搜索工具
- `database_query_tool`: 模拟数据库查询工具

### 记忆（Memory）
定义在 `memory.py` 中：
- `load_memory()`: 从 `conversation_memory.json` 加载对话历史和摘要
- `save_memory()`: 保存对话历史和摘要到 JSON 文件
- 支持跨会话记忆持久化

## 🔍 技术细节

### LLM 配置
- 当前使用 **DeepSeek** 作为 LLM 提供商
- 模型：`deepseek-chat`
- 温度：0（确保输出稳定性）
- 通过环境变量 `DEEPSEEK_API_KEY` 和 `DEEPSEEK_BASE_URL` 配置

### 消息格式
系统支持两种消息格式：
- 字典格式：`{"role": "user|assistant|tool", "content": "..."}`
- LangChain 消息对象：`HumanMessage`, `AIMessage`, `ToolMessage`, `SystemMessage`

### 工具调用机制
- Planner 使用 `llm.bind_tools(tools)` 绑定工具
- 如果 LLM 决定调用工具，返回包含 `tool_calls` 的消息
- `ToolNode` 自动执行工具调用并添加 `ToolMessage` 到消息列表
- Responder 从消息列表中提取工具结果并生成回复

## ✅ 扩展建议

- 使用 **LangGraph Studio** 可视化调试工作流
- 将模拟工具替换为真实服务：
  - 使用 LangChain 的 `TavilySearchResults` 实现真实网络搜索
  - 使用 `SQLDatabaseToolkit` 实现真实数据库查询
- 添加 **用户身份识别** 支持多用户记忆隔离（每个用户独立的记忆文件）
- 使用 **向量数据库**（如 Chroma、Pinecone）存储长期记忆和语义搜索
- 添加错误处理和重试机制
- 支持流式输出（streaming）提升用户体验
- 添加日志记录和监控
- 支持自定义工具注册机制

## 📝 示例对话

```
User: 你好，我想了解一下 Python 编程
Assistant: 你好！我很乐意帮助你了解 Python 编程...

User: Python 有哪些主要应用场景？
[Processing...]
Assistant: Python 的主要应用场景包括...

User: 能帮我搜索一下最新的 Python 版本吗？
[Processing...]
[Tool: search_tool invoked]
Assistant: 根据搜索结果，最新的 Python 版本是...
```

## 🔍 调试

如果遇到问题，可以：
1. 检查环境变量是否正确设置（程序启动时会提示输入）
2. 查看 `conversation_memory.json` 文件了解当前对话状态和历史
3. 使用 LangGraph Studio 可视化工作流和调试
4. 检查 LangSmith 追踪（如果已配置）查看详细的执行流程
5. 查看控制台输出的错误信息

## 📝 代码结构说明

- **main.py**: 主程序入口，实现交互式对话循环，处理用户输入和输出
- **graph_builder.py**: 构建 LangGraph 状态图，定义节点和边的连接关系
- **agents.py**: 定义三个智能体的实现逻辑和工具节点
- **state.py**: 定义 `AgentState` 类型，描述工作流的状态结构
- **router.py**: 实现条件路由逻辑，决定工作流的执行路径
- **tools.py**: 定义外部工具（当前为模拟实现）
- **memory.py**: 实现记忆的加载和保存功能

## 📄 许可证

MIT License
