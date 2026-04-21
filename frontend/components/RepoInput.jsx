"use client";

import { FolderGit, ArrowRight } from "lucide-react";
import { useState } from "react";

export default function RepoInput({ onSubmit, loading }) {
  const [url, setUrl] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (url.trim()) onSubmit(url.trim());
  };

  return (
    <form onSubmit={handleSubmit} className="w-full">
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
          disabled={loading || !url.trim()}
          className="mr-2 px-6 py-2.5 bg-blue-600 hover:bg-blue-500 disabled:bg-gray-700 disabled:text-gray-500 text-white rounded-lg font-medium transition-colors flex items-center gap-2"
        >
          {loading ? (
            <span className="inline-block w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
          ) : (
            <>
              分析 <ArrowRight size={16} />
            </>
          )}
        </button>
      </div>
    </form>
  );
}
