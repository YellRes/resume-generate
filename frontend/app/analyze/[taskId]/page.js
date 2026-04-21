"use client";

import { useEffect, useState, useCallback } from "react";
import { useParams, useRouter } from "next/navigation";
import { useTaskStore } from "@/store/taskStore";
import { useSettingsStore } from "@/store/settingsStore";
import AnalysisStream, { PhaseIndicator } from "@/components/AnalysisStream";
import QuestionFlow from "@/components/QuestionFlow";
import ResumePreview from "@/components/ResumePreview";
import { submitAnswers, getStreamUrl } from "@/lib/api";
import { createSSEStream } from "@/lib/sse";
import { ArrowLeft } from "lucide-react";
import Link from "next/link";

export default function AnalyzePage() {
  const params = useParams();
  const taskId = params.taskId;
  const router = useRouter();

  const {
    status, phase, phaseMessage, streamTokens,
    phase1Result, resumeMd, error,
    setPhase, appendToken, setResumeMd, setError,
    clearTokens,
  } = useTaskStore();
  const { getLLMConfig } = useSettingsStore();

  const [phase2Loading, setPhase2Loading] = useState(false);
  const [showPhase1Raw, setShowPhase1Raw] = useState(false);

  const handlePhase1Complete = useCallback((result) => {
    // phase1 done - switch to question UI
  }, []);

  const handleSubmitAnswers = useCallback(async (answers) => {
    setPhase2Loading(true);
    clearTokens();

    const config = getLLMConfig();
    try {
      await submitAnswers(taskId, answers, config);

      const url = getStreamUrl(taskId, "2");
      const headers = {};
      if (config.provider) headers["X-LLM-Provider"] = config.provider;
      if (config.apiKey) headers["X-LLM-Api-Key"] = config.apiKey;
      if (config.baseUrl) headers["X-LLM-Base-Url"] = config.baseUrl;
      if (config.model) headers["X-LLM-Model"] = config.model;

      createSSEStream(url, {
        headers,
        onEvent: (event, data) => {
          if (event === "phase") setPhase(data.phase, data.message);
          if (event === "token") appendToken(data.token);
          if (event === "done" && data.resume_md) setResumeMd(data.resume_md);
        },
        onError: (err) => setError(err.message),
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setPhase2Loading(false);
    }
  }, [taskId]);

  if (!taskId) {
    return (
      <main className="flex-1 flex items-center justify-center">
        <p className="text-gray-500">无效的任务 ID</p>
      </main>
    );
  }

  return (
    <main className="flex-1 flex flex-col max-w-4xl mx-auto w-full px-4 py-8">
      <div className="mb-6">
        <Link href="/" className="inline-flex items-center gap-2 text-sm text-gray-500 hover:text-gray-300 transition-colors">
          <ArrowLeft size={14} />
          返回首页
        </Link>
      </div>

      <div className="space-y-6">
        {/* Phase indicator */}
        {status !== "idle" && status !== "done" && (
          <PhaseIndicator phase={phase} message={phaseMessage} />
        )}

        {/* Error */}
        {error && (
          <div className="px-4 py-3 bg-red-500/10 border border-red-500/20 rounded-lg text-red-400 text-sm">
            {error}
          </div>
        )}

        {/* SSE stream for phase 1 */}
        {status !== "waiting_user" && status !== "done" && status !== "error" && status !== "idle" && (
          <AnalysisStream
            taskId={taskId}
            phase="1"
            onPhase1Complete={handlePhase1Complete}
          />
        )}

        {/* Raw LLM output during phase 1 */}
        {streamTokens && status !== "done" && status !== "waiting_user" && (
          <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
            <h3 className="text-sm font-medium text-gray-400 mb-3">AI 分析输出</h3>
            <pre className="text-sm text-gray-300 whitespace-pre-wrap font-mono leading-relaxed max-h-96 overflow-y-auto">
              {streamTokens}
            </pre>
          </div>
        )}

        {/* Phase 1 result - show analysis and questions */}
        {phase1Result && status === "waiting_user" && (
          <div className="space-y-6">
            <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
              <h3 className="text-lg font-medium mb-3">项目架构分析</h3>
              <p className="text-sm text-gray-300 leading-relaxed mb-4">{phase1Result.summary}</p>

              {phase1Result.tech_highlights?.length > 0 && (
                <div>
                  <h4 className="text-sm font-medium text-gray-400 mb-2">技术亮点</h4>
                  <ul className="space-y-1">
                    {phase1Result.tech_highlights.map((h, i) => (
                      <li key={i} className="text-sm text-gray-300 flex items-start gap-2">
                        <span className="text-blue-400 mt-0.5">*</span>
                        {h}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>

            <QuestionFlow
              questions={phase1Result.questions || []}
              onSubmit={handleSubmitAnswers}
              loading={phase2Loading}
            />
          </div>
        )}

        {/* Phase 2 streaming output */}
        {(status === "llm_phase2" || status === "done") && streamTokens && (
          <ResumePreview content={resumeMd || streamTokens} />
        )}
      </div>
    </main>
  );
}
