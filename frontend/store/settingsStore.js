import { create } from "zustand";

const STORAGE_KEY = "reporesume_settings";

function loadFromStorage() {
  if (typeof window === "undefined") return {};
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}

function saveToStorage(state) {
  if (typeof window === "undefined") return;
  try {
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify({
        provider: state.provider,
        apiKey: state.apiKey,
        baseUrl: state.baseUrl,
        model: state.model,
      })
    );
  } catch {}
}

export const useSettingsStore = create((set, get) => {
  const saved = loadFromStorage();
  return {
    provider: saved.provider || "deepseek",
    apiKey: saved.apiKey || "",
    baseUrl: saved.baseUrl || "",
    model: saved.model || "",
    showSettings: false,

    setProvider: (provider) => {
      set({ provider });
      saveToStorage({ ...get(), provider });
    },
    setApiKey: (apiKey) => {
      set({ apiKey });
      saveToStorage({ ...get(), apiKey });
    },
    setBaseUrl: (baseUrl) => {
      set({ baseUrl });
      saveToStorage({ ...get(), baseUrl });
    },
    setModel: (model) => {
      set({ model });
      saveToStorage({ ...get(), model });
    },
    toggleSettings: () => set((s) => ({ showSettings: !s.showSettings })),

    getLLMConfig: () => {
      const s = get();
      return {
        provider: s.provider,
        apiKey: s.apiKey,
        baseUrl: s.baseUrl || undefined,
        model: s.model || undefined,
      };
    },
  };
});
