# tianrui-progress.md

## 2026-04-20 初始化

### 已完成
- 项目骨架搭建：frontend (Next.js 15 + JS) + backend (FastAPI)
- 后端核心模块：
  - `git_loader.py`: URL 校验、大小预检、浅克隆、临时目录管理
  - `tree_builder.py`: .gitignore 过滤 + 深度限制的目录树构建
  - `dep_parser.py`: 支持 package.json/requirements.txt/go.mod/Cargo.toml 等 10 种依赖文件
  - `key_files.py`: 入口文件 + 配置文件 + README 内容提取
  - `analyzer.py`: 静态分析编排
- LLM Provider 抽象层：BaseLLMProvider + OpenAI/Claude/DeepSeek + BYOK 工厂
- 三阶段 Prompt：架构分析 + 反问生成 + STAR 法则简历生成
- FastAPI 路由：POST /tasks + GET /tasks/{id}/stream (SSE) + POST /tasks/{id}/answer
- SQLite 缓存层：commit SHA 为主键
- 前端骨架：首页 RepoInput + 分析页 SSE 消费 + QuestionFlow + ResumePreview
- Zustand Store：taskStore + settingsStore (localStorage 持久化)
- SSE 客户端工具：fetch ReadableStream 实现（支持自定义 headers）
- UI：TailwindCSS 暗色主题、动画、ErrorBoundary、响应式
- 文档：README + ARCHITECTURE.md (ADR)

### 架构关键决策
- SSE 而非 WebSocket（单向推送足够）
- Provider 策略模式（新增 Provider 零改动）
- commit SHA 缓存（阶段1 缓存，阶段2 不缓存）
- API Key 不落盘（只浏览器存储 + 请求透传）

### 待办
- 端到端集成测试
- 部署配置（Vercel + Railway）
- 多简历模板切换
- PDF 导出
