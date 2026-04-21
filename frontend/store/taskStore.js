import { create } from "zustand";

export const useTaskStore = create((set, get) => ({
  taskId: null,
  repoUrl: "",
  status: "idle",
  phase: null,
  phaseMessage: "",

  streamTokens: "",
  phase1Result: null,
  resumeMd: "",

  error: null,

  setTask: (taskId, repoUrl) => set({ taskId, repoUrl, status: "pending", error: null }),
  setStatus: (status) => set({ status }),
  setPhase: (phase, message) => set({ phase, phaseMessage: message }),
  appendToken: (token) => set((s) => ({ streamTokens: s.streamTokens + token })),
  clearTokens: () => set({ streamTokens: "" }),
  setPhase1Result: (result) => set({ phase1Result: result, status: "waiting_user" }),
  setResumeMd: (md) => set({ resumeMd: md, status: "done" }),
  setError: (error) => set({ error, status: "error" }),

  reset: () =>
    set({
      taskId: null,
      repoUrl: "",
      status: "idle",
      phase: null,
      phaseMessage: "",
      streamTokens: "",
      phase1Result: null,
      resumeMd: "",
      error: null,
    }),
}));
