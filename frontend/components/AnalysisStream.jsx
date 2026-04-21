"use client";

import { useEffect, useRef } from "react";
import { createSSEStream } from "@/lib/sse";
import { useTaskStore } from "@/store/taskStore";
import { useSettingsStore } from "@/store/settingsStore";
import { getStreamUrl } from "@/lib/api";
import { Loader2, CheckCircle, AlertCircle, Zap } from "lucide-react";

const PHASE_LABELS = {
  validating: "校验 URL",
  checking_size: "检查仓库大小",
  cloning: "克隆仓库",
  cache_hit: "命中缓存",
  analyzing: "静态分析",
  llm_phase1: "AI 分析中",
  llm_phase2: "生成简历中",
};

export default function AnalysisStream({ taskId, phase = "1", onPhase1Complete }) {
  const { setPhase, appendToken, setPhase1Result, setResumeMd, setError, status } = useTaskStore();
  const { getLLMConfig } = useSettingsStore();
  const streamRef = useRef(null);
  const startedRef = useRef(false);

  useEffect(() => {
    if (!taskId || startedRef.current) return;
    startedRef.current = true;

    const config = getLLMConfig();
    const url = getStreamUrl(taskId, phase);

    const headers = {};
    if (config.provider) headers["X-LLM-Provider"] = config.provider;
    if (config.apiKey) headers["X-LLM-Api-Key"] = config.apiKey;
    if (config.baseUrl) headers["X-LLM-Base-Url"] = config.baseUrl;
    if (config.model) headers["X-LLM-Model"] = config.model;

    streamRef.current = createSSEStream(url, {
      headers,
      onEvent: (event, data) => {
        switch (event) {
          case "phase":
            setPhase(data.phase, data.message);
            break;
          case "token":
            appendToken(data.token);
            break;
          case "phase1_result":
            setPhase1Result(data);
            onPhase1Complete?.(data);
            break;
          case "done":
            if (data.phase === "2" && data.resume_md) {
              setResumeMd(data.resume_md);
            }
            break;
        }
      },
      onError: (err) => {
        setError(err.message);
      },
      onDone: () => {},
    });

    return () => {
      streamRef.current?.abort();
    };
  }, [taskId, phase]);

  return null;
}

export function PhaseIndicator({ phase, message }) {
  const isActive = !!phase;
  const Icon = phase === "error" ? AlertCircle : isActive ? Loader2 : CheckCircle;

  return (
    <div className="flex items-center gap-3 px-4 py-3 bg-gray-900/50 rounded-lg border border-gray-800/50">
      {isActive && phase !== "done" ? (
        <Loader2 size={16} className="text-blue-400 animate-spin" />
      ) : (
        <Zap size={16} className="text-blue-400" />
      )}
      <span className="text-sm text-gray-300">
        {message || PHASE_LABELS[phase] || "准备中..."}
      </span>
    </div>
  );
}
