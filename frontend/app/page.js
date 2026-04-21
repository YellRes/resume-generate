"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { createTask } from "@/lib/api";
import { useTaskStore } from "@/store/taskStore";
import { useSettingsStore } from "@/store/settingsStore";
import ProviderSettings from "@/components/ProviderSettings";
import { FolderGit, Settings, ArrowRight, Sparkles } from "lucide-react";

export default function HomePage() {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const router = useRouter();
  const { setTask } = useTaskStore();
  const { showSettings, toggleSettings, getLLMConfig } = useSettingsStore();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    const trimmed = url.trim();
    if (!trimmed) {
      setError("请输入 GitHub 仓库 URL");
      return;
    }

    const config = getLLMConfig();
    if (!config.apiKey) {
      setError("请先在设置中配置 API Key");
      toggleSettings();
      return;
    }

    setLoading(true);
    try {
      const task = await createTask(trimmed, config);
      setTask(task.task_id, trimmed);
      router.push(`/analyze/${task.task_id}`);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="flex-1 flex flex-col items-center justify-center px-4">
      <div className="w-full max-w-2xl space-y-8">
        <div className="text-center space-y-4">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-400 text-sm">
            <Sparkles size={14} />
            <span>AI 驱动</span>
          </div>
          <h1 className="text-4xl sm:text-5xl font-bold tracking-tight">
            Repo<span className="text-blue-500">Resume</span>
          </h1>
          <p className="text-lg text-gray-400 max-w-md mx-auto">
            输入 GitHub 仓库 URL，AI 分析代码架构，用 STAR 法则生成简历项目描述
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="relative group">
            <div className="absolute inset-0 bg-gradient-to-r from-blue-500/20 to-purple-500/20 rounded-xl blur-xl opacity-0 group-focus-within:opacity-100 transition-opacity" />
            <div className="relative flex items-center bg-gray-900 border border-gray-800 rounded-xl focus-within:border-blue-500/50 transition-colors">
              <FolderGit className="ml-4 text-gray-500" size={20} />
              <input
                type="url"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="https://github.com/owner/repo"
                className="flex-1 bg-transparent px-4 py-4 text-white placeholder-gray-500 outline-none"
                disabled={loading}
              />
              <button
                type="submit"
                disabled={loading}
                className="mr-2 px-6 py-2.5 bg-blue-600 hover:bg-blue-500 disabled:bg-gray-700 disabled:text-gray-500 text-white rounded-lg font-medium transition-colors flex items-center gap-2"
              >
                {loading ? (
                  <span className="inline-block w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                ) : (
                  <>
                    分析
                    <ArrowRight size={16} />
                  </>
                )}
              </button>
            </div>
          </div>

          {error && (
            <div className="px-4 py-3 bg-red-500/10 border border-red-500/20 rounded-lg text-red-400 text-sm">
              {error}
            </div>
          )}
        </form>

        <div className="flex justify-center">
          <button
            onClick={toggleSettings}
            className="flex items-center gap-2 text-sm text-gray-500 hover:text-gray-300 transition-colors"
          >
            <Settings size={14} />
            {showSettings ? "收起设置" : "LLM 设置"}
          </button>
        </div>

        {showSettings && <ProviderSettings />}

        <div className="grid grid-cols-3 gap-4 pt-8">
          {[
            { step: "1", title: "输入 URL", desc: "粘贴 GitHub 仓库链接" },
            { step: "2", title: "AI 分析", desc: "自动解析架构并提问" },
            { step: "3", title: "生成简历", desc: "STAR 法则输出 Markdown" },
          ].map((item) => (
            <div
              key={item.step}
              className="text-center p-4 rounded-xl bg-gray-900/50 border border-gray-800/50"
            >
              <div className="inline-flex items-center justify-center w-8 h-8 rounded-full bg-blue-500/10 text-blue-400 text-sm font-bold mb-3">
                {item.step}
              </div>
              <h3 className="font-medium text-sm mb-1">{item.title}</h3>
              <p className="text-xs text-gray-500">{item.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </main>
  );
}
