"""
阶段2 Prompt: 根据分析结果 + 用户回答，用 STAR 法则生成简历项目描述。
"""


def build_phase2_prompt(analysis: dict, phase1_result: dict, answers: dict) -> str:
    summary = phase1_result.get("summary", "")
    highlights = phase1_result.get("tech_highlights", [])
    highlights_str = "\n".join(f"- {h}" for h in highlights)

    questions = phase1_result.get("questions", [])
    qa_str = ""
    for q in questions:
        qid = q["id"]
        answer = answers.get(qid, "（用户未回答）")
        qa_str += f"Q: {q['question']}\nA: {answer}\n\n"

    deps = analysis.get("dependencies", {})
    tech_summary = deps.get("tech_summary", "")

    tree_text = analysis.get("tree_text", "")[:2000]

    return f"""你是一位资深技术招聘专家。请根据以下信息，用 **STAR 法则** 为用户生成简历中的项目描述。

## 项目架构总结
{summary}

## 技术亮点
{highlights_str}

## 技术栈
{tech_summary}

## 目录结构概要
```
{tree_text}
```

## 用户补充信息（Q&A）
{qa_str}

## 输出要求

请生成以下 Markdown 格式的简历内容：

### 1. 项目名称 + 一句话描述
简洁有力，突出项目的商业价值或技术价值。

### 2. 技术栈标签
列出核心技术栈（不超过 8 个），格式如 `React` `Node.js` `Redis` 等。

### 3. 项目描述（STAR 法则）
用 3-5 个 bullet point 描述项目，每个 bullet 遵循：
- **S (Situation)**: 背景/场景（1句）
- **T (Task)**: 你的任务/目标（1句）
- **A (Action)**: 你做了什么（具体技术手段，2-3句）
- **R (Result)**: 成果/量化数据（1句）

每个 bullet 合并为一段流畅的描述，不要显式标注 STAR。

### 4. 核心亮点（可选）
如果有特别突出的技术成就，单独列 1-2 条。

## 格式示例

```markdown
## 项目名称 | 一句话描述

**技术栈**: `React` `TypeScript` `Node.js` `PostgreSQL` `Redis` `Docker`

- 负责XXX模块的架构设计与开发，面对YYY场景下的ZZZ问题，采用AAA方案实现BBB，最终CCC指标提升 XX%
- ...
```

## 注意事项
- 如果用户没有提供量化数据，可以用"显著提升"、"大幅减少"等词，但要标注建议用户补充具体数字
- 语言要专业但不浮夸，避免"高性能""高可用"等空泛词汇，用具体技术方案替代
- 保持 bullet point 在 2-4 行之间，不要太长
- 用中文输出"""
