"""
阶段1 Prompt: 根据静态分析结果，让 LLM 总结架构亮点并生成反问。
"""
import json


def build_phase1_prompt(analysis: dict) -> str:
    tree_text = analysis.get("tree_text", "（无目录树）")
    deps = analysis.get("dependencies", {})
    key_files = analysis.get("key_files", {})

    dep_summary = deps.get("tech_summary", "")
    dep_list = deps.get("dependencies", {})
    dep_str = ", ".join(list(dep_list.keys())[:30]) if dep_list else "无"

    readme_content = ""
    if key_files.get("readme"):
        readme_content = key_files["readme"]["content"][:3000]

    entry_files_str = ""
    for ef in key_files.get("entry_files", [])[:5]:
        entry_files_str += f"\n--- {ef['path']} ({ef.get('language', 'unknown')}) ---\n"
        entry_files_str += ef["content"][:2000] + "\n"

    config_files_str = ""
    for cf in key_files.get("config_files", [])[:5]:
        config_files_str += f"\n--- {cf['path']} ---\n"
        config_files_str += cf["content"][:1500] + "\n"

    return f"""请分析以下 GitHub 开源项目的代码结构，完成两个任务:

## 任务 1: 架构分析
从技术角度总结这个项目的架构特点和技术亮点。关注：
- 使用了哪些技术栈，版本是否较新
- 项目结构是否合理（单体/微服务/monorepo）
- 有哪些值得在简历中突出的工程实践（测试、CI/CD、性能优化、设计模式等）
- 代码质量指标（是否有 lint、类型检查、文档等）

## 任务 2: 生成反问
为了帮用户写出更有说服力的简历，你需要提 3-5 个问题，了解代码中无法看出的信息。

## 项目信息

### 目录结构
```
{tree_text[:5000]}
```

### 技术栈概要
{dep_summary}

### 主要依赖
{dep_str}

### README (节选)
{readme_content[:3000] if readme_content else "（无 README）"}

### 入口文件
{entry_files_str[:5000] if entry_files_str else "（未找到入口文件）"}

### 配置文件
{config_files_str[:3000] if config_files_str else "（未找到配置文件）"}

## 输出格式要求

严格输出以下 JSON 格式，不要有任何额外文字：

```json
{{
  "summary": "项目架构总结（200-500字，中文）",
  "tech_highlights": [
    "亮点1: 具体描述",
    "亮点2: 具体描述",
    "亮点3: 具体描述"
  ],
  "questions": [
    {{
      "id": "q1",
      "question": "问题内容",
      "why": "为什么问这个问题（简短说明）"
    }},
    {{
      "id": "q2",
      "question": "问题内容",
      "why": "为什么问这个问题"
    }},
    {{
      "id": "q3",
      "question": "问题内容",
      "why": "为什么问这个问题"
    }}
  ]
}}
```

注意：
- questions 中至少要有关于"用户量/业务规模"、"个人贡献"、"解决的核心问题"这三个维度的提问
- tech_highlights 至少 3 条，最多 8 条
- 所有内容用中文"""
