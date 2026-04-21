/**
 * SSE 客户端工具：消费 EventSource 流并分发事件。
 * 支持自定义 headers（因为 EventSource 原生不支持 headers，改用 fetch + ReadableStream）。
 */
export function createSSEStream(url, { headers = {}, onEvent, onError, onDone }) {
  const controller = new AbortController();

  (async () => {
    try {
      const res = await fetch(url, {
        headers: {
          Accept: "text/event-stream",
          ...headers,
        },
        signal: controller.signal,
      });

      if (!res.ok) {
        const text = await res.text();
        throw new Error(`SSE 连接失败: ${res.status} ${text}`);
      }

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop() || "";

        let currentEvent = "message";
        let currentData = "";

        for (const line of lines) {
          if (line.startsWith("event: ")) {
            currentEvent = line.slice(7).trim();
          } else if (line.startsWith("data: ")) {
            currentData = line.slice(6);
            try {
              const parsed = JSON.parse(currentData);
              onEvent?.(currentEvent, parsed);

              if (currentEvent === "done") {
                onDone?.(parsed);
              }
              if (currentEvent === "error") {
                onError?.(new Error(parsed.message || "SSE error"));
              }
            } catch {
              onEvent?.(currentEvent, currentData);
            }
            currentData = "";
          }
        }
      }

      onDone?.({});
    } catch (err) {
      if (err.name !== "AbortError") {
        onError?.(err);
      }
    }
  })();

  return {
    abort: () => controller.abort(),
  };
}
