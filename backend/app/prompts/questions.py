"""
反问生成 prompt（备用，当阶段1输出格式不正确时的 fallback）。
"""


def build_fallback_questions_prompt(summary: str) -> str:
    return f"""根据以下项目分析总结，生成 3-5 个面向简历撰写的反问。
这些问题应该帮助了解代码中无法看出的信息。

## 项目总结
{summary}

## 输出格式
严格输出 JSON 数组：
```json
[
  {{"id": "q1", "question": "问题内容", "why": "提问原因"}},
  {{"id": "q2", "question": "问题内容", "why": "提问原因"}},
  {{"id": "q3", "question": "问题内容", "why": "提问原因"}}
]
```

必须覆盖：用户量/业务规模、个人贡献范围、核心技术难题。"""
