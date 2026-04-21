const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

export async function createTask(repoUrl, llmConfig = {}) {
  const headers = {
    "Content-Type": "application/json",
  };
  if (llmConfig.provider) headers["X-LLM-Provider"] = llmConfig.provider;
  if (llmConfig.apiKey) headers["X-LLM-Api-Key"] = llmConfig.apiKey;
  if (llmConfig.baseUrl) headers["X-LLM-Base-Url"] = llmConfig.baseUrl;
  if (llmConfig.model) headers["X-LLM-Model"] = llmConfig.model;

  const res = await fetch(`${API_BASE}/tasks`, {
    method: "POST",
    headers,
    body: JSON.stringify({ repo_url: repoUrl }),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || err.error || "创建任务失败");
  }
  return res.json();
}

export async function submitAnswers(taskId, answers, llmConfig = {}) {
  const res = await fetch(`${API_BASE}/tasks/${taskId}/answer`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      answers,
      llm_config: {
        provider: llmConfig.provider || "openai",
        api_key: llmConfig.apiKey || "",
        base_url: llmConfig.baseUrl || null,
        model: llmConfig.model || null,
      },
    }),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || err.error || "提交答案失败");
  }
  return res.json();
}

export function getStreamUrl(taskId, phase = "1") {
  return `${API_BASE}/tasks/${taskId}/stream?phase=${phase}`;
}
