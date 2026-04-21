# 架构决策记录 (ADR)

## ADR-001: 前后端分离 + SSE 流式通信

**决策**: 前端 Next.js + 后端 FastAPI，通过 SSE 实现流式输出。

**背景**: 需要让用户看到 AI 实时生成的过程，而非等待完整响应。

**备选方案**:
- WebSocket：双向通信，但这里只需要服务端推送，SSE 更轻量
- HTTP 长轮询：延迟高，不适合 token 级流式
- Next.js API Routes：Python 生态的 LLM 库更丰富，且分离后可独立部署

**后果**: 前端需自行实现 SSE 消费（EventSource 不支持自定义 headers，改用 fetch ReadableStream）。

---

## ADR-002: LLM Provider 策略模式

**决策**: 抽象基类 `BaseLLMProvider` + 工厂 `create_provider()`，运行时动态选择 Provider。

**背景**: 用户可能使用不同的 LLM 服务商，且需要支持 BYOK（自带 Key + 自定义 base_url）。

**实现**:
- `BaseLLMProvider` 定义 `stream_chat` 和 `chat` 接口
- `OpenAIProvider` 实现 OpenAI 兼容接口（同时被 DeepSeek 复用）
- `ClaudeProvider` 实现 Anthropic Messages API
- `factory.py` 根据 `LLMConfig.provider` 字段动态创建实例
- BYOK 模式复用 `OpenAIProvider` + 用户自定义 base_url

**后果**: 新增 Provider 只需新建子类 + 注册到工厂，零改动现有代码。

---

## ADR-003: commit SHA 级缓存

**决策**: SQLite 以 commit SHA 为主键缓存静态分析 + LLM 阶段1 结果。

**背景**: 同一版本代码的分析结果不变，重复分析浪费时间和 Token 费用。

**范围**: 阶段1（架构分析 + 反问）缓存，阶段2（简历生成）不缓存（因人而异）。

**后果**: 首次分析约 30-60s，命中缓存后阶段1 直接跳过，体验显著提升。

---

## ADR-004: API Key 安全设计

**决策**: Key 只存浏览器 localStorage，请求时通过 HTTP Header 透传，后端不持久化。

**背景**: 降低泄露风险。即使服务端被攻破，也拿不到用户的 Key。

**后果**: 用户换浏览器需重新输入 Key。这是可接受的 trade-off。

---

## ADR-005: 两阶段 AI Pipeline

**决策**: 拆为两个 LLM 调用（架构分析 + 简历生成），中间插入用户交互。

**背景**: 纯靠代码分析无法得知用户量、个人贡献等关键信息，这些信息对简历至关重要。

**备选方案**:
- 一次性生成：省一次 LLM 调用，但简历质量差
- 多轮对话：更灵活，但 UX 复杂度高

**后果**: 用户需额外填写 3-5 个问题，但简历质量显著提升。
