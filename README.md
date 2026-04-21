# RepoResume

> 输入 GitHub 仓库 URL，AI 自动分析代码架构，通过反问补充业务背景，用 STAR 法则生成简历项目描述。

## 技术亮点

- **LLM Provider 策略模式**: 抽象基类 + 工厂模式，支持 OpenAI / Claude / DeepSeek 无缝切换，BYOK 自定义 base_url
- **SSE 流式输出**: FastAPI `StreamingResponse` + 前端 `fetch` ReadableStream，token 级实时渲染
- **智能代码分析**: 浅克隆 + 目录树构建（.gitignore 过滤 + 深度限制）+ 多语言依赖解析 + 入口文件提取
- **两阶段 AI Pipeline**: 阶段1 架构分析 + 结构化反问生成，阶段2 STAR 法则简历输出
- **commit-level 缓存**: SQLite 按 commit SHA 缓存分析结果，避免重复计算
- **安全设计**: API Key 仅浏览器端存储，请求透传不落盘；URL 校验 + 仓库大小预检 + 克隆超时

## 技术栈

| 层 | 技术 |
|---|---|
| 前端 | Next.js 15 (App Router) + JavaScript + TailwindCSS + Zustand |
| 后端 | FastAPI + Python 3.11 + uvicorn |
| LLM | OpenAI / Claude / DeepSeek + BYOK |
| 缓存 | SQLite |
| 流式 | SSE (Server-Sent Events) |

## 快速开始

### 后端

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

打开 http://localhost:3000，输入 GitHub 仓库 URL 开始分析。

## 项目结构

```
resume-generate/
├── frontend/           # Next.js 15 前端
│   ├── app/            # App Router 页面
│   ├── components/     # React 组件
│   ├── lib/            # API 封装 + SSE 工具
│   └── store/          # Zustand 状态管理
├── backend/            # FastAPI 后端
│   ├── app/
│   │   ├── api/        # REST 路由
│   │   ├── core/       # 核心：克隆、分析、Pipeline
│   │   ├── llm/        # Provider 抽象层
│   │   ├── prompts/    # LLM Prompt 模板
│   │   ├── cache/      # SQLite 缓存
│   │   └── models/     # Pydantic Schema
│   └── requirements.txt
└── docs/               # 架构文档
```

## 工作流

1. 用户输入 GitHub URL + 选择 LLM Provider
2. 后端浅克隆仓库，运行静态分析（目录树、依赖、入口文件）
3. LLM 阶段1：分析架构亮点，生成 3-5 个反问
4. 用户回答反问（业务背景、个人贡献、量化数据等）
5. LLM 阶段2：STAR 法则生成 Markdown 格式简历描述
6. 支持复制 / 下载 Markdown

## License

MIT
