"use client";

import { useState } from "react";
import { MessageCircleQuestion, Send, HelpCircle } from "lucide-react";

export default function QuestionFlow({ questions, onSubmit, loading }) {
  const [answers, setAnswers] = useState({});

  const handleChange = (qId, value) => {
    setAnswers((prev) => ({ ...prev, [qId]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(answers);
  };

  const allAnswered = questions.every((q) => answers[q.id]?.trim());

  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
      <div className="flex items-center gap-2 mb-6">
        <MessageCircleQuestion size={18} className="text-blue-400" />
        <h3 className="text-lg font-medium">补充项目信息</h3>
      </div>
      <p className="text-sm text-gray-400 mb-6">
        回答以下问题可以让 AI 生成更有针对性和说服力的简历描述。不确定的可以跳过。
      </p>

      <form onSubmit={handleSubmit} className="space-y-5">
        {questions.map((q, idx) => (
          <div key={q.id} className="space-y-2">
            <label className="block text-sm font-medium text-gray-200">
              <span className="text-blue-400 mr-2">Q{idx + 1}.</span>
              {q.question}
            </label>
            {q.why && (
              <div className="flex items-start gap-1.5 text-xs text-gray-500">
                <HelpCircle size={12} className="mt-0.5 shrink-0" />
                <span>{q.why}</span>
              </div>
            )}
            <textarea
              value={answers[q.id] || ""}
              onChange={(e) => handleChange(q.id, e.target.value)}
              placeholder="输入你的回答..."
              rows={2}
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-600 outline-none focus:border-blue-500/50 resize-y"
            />
          </div>
        ))}

        <div className="flex items-center justify-between pt-2">
          <p className="text-xs text-gray-600">
            已回答 {Object.values(answers).filter((v) => v?.trim()).length} / {questions.length}
          </p>
          <button
            type="submit"
            disabled={loading}
            className="px-6 py-2.5 bg-blue-600 hover:bg-blue-500 disabled:bg-gray-700 disabled:text-gray-500 text-white rounded-lg font-medium transition-colors flex items-center gap-2 text-sm"
          >
            {loading ? (
              <span className="inline-block w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
            ) : (
              <>
                生成简历
                <Send size={14} />
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
