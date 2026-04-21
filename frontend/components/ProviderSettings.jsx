"use client";

import { useSettingsStore } from "@/store/settingsStore";
import { Settings2 } from "lucide-react";

const PROVIDERS = [
  { id: "openai", label: "OpenAI", defaultModel: "gpt-4o-mini" },
  { id: "deepseek", label: "DeepSeek", defaultModel: "deepseek-chat" },
  { id: "claude", label: "Claude", defaultModel: "claude-sonnet-4-20250514" },
  { id: "byok", label: "自定义 (BYOK)", defaultModel: "" },
];

export default function ProviderSettings() {
  const { provider, apiKey, baseUrl, model, setProvider, setApiKey, setBaseUrl, setModel } =
    useSettingsStore();

  const currentProvider = PROVIDERS.find((p) => p.id === provider) || PROVIDERS[0];

  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 space-y-4">
      <div className="flex items-center gap-2 text-sm font-medium text-gray-300">
        <Settings2 size={16} />
        LLM 配置
      </div>

      <div className="grid grid-cols-2 gap-3">
        {PROVIDERS.map((p) => (
          <button
            key={p.id}
            onClick={() => {
              setProvider(p.id);
              if (p.defaultModel && !model) setModel(p.defaultModel);
            }}
            className={`px-3 py-2 rounded-lg text-sm transition-colors border ${
              provider === p.id
                ? "bg-blue-500/10 border-blue-500/50 text-blue-400"
                : "bg-gray-800/50 border-gray-700/50 text-gray-400 hover:border-gray-600"
            }`}
          >
            {p.label}
          </button>
        ))}
      </div>

      <div className="space-y-3">
        <div>
          <label className="block text-xs text-gray-500 mb-1">API Key</label>
          <input
            type="password"
            value={apiKey}
            onChange={(e) => setApiKey(e.target.value)}
            placeholder={`输入 ${currentProvider.label} API Key`}
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-600 outline-none focus:border-blue-500/50"
          />
        </div>

        {provider === "byok" && (
          <div>
            <label className="block text-xs text-gray-500 mb-1">Base URL</label>
            <input
              type="url"
              value={baseUrl}
              onChange={(e) => setBaseUrl(e.target.value)}
              placeholder="https://your-api.com/v1"
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-600 outline-none focus:border-blue-500/50"
            />
          </div>
        )}

        <div>
          <label className="block text-xs text-gray-500 mb-1">模型名称 (可选)</label>
          <input
            type="text"
            value={model}
            onChange={(e) => setModel(e.target.value)}
            placeholder={currentProvider.defaultModel || "模型名称"}
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-600 outline-none focus:border-blue-500/50"
          />
        </div>
      </div>

      <p className="text-xs text-gray-600">
        API Key 仅存储在浏览器本地，不会发送到我们的服务器。每次请求直接透传到 LLM 服务商。
      </p>
    </div>
  );
}
