import { useEffect, useRef, useState } from "react";
import type { Skeleton } from "../App";

type Props = {
  skeleton: Skeleton | null;
  topic: string;
};

function stripMarkdownSymbols(input: string): string {
  return input
    .replace(/```[\s\S]*?```/g, (block) => block.replace(/```/g, ""))
    .replace(/`([^`]+)`/g, "$1")
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .replace(/\*([^*]+)\*/g, "$1")
    .replace(/__([^_]+)__/g, "$1")
    .replace(/~~([^~]+)~~/g, "$1")
    .replace(/^#{1,6}\s*/gm, "")
    .replace(/^\s*[-*+]\s+/gm, "")
    .replace(/^\s*\d+\.\s+/gm, "")
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, "$1")
    .replace(/^>\s?/gm, "")
    .replace(/\r/g, "");
}

export default function ChatBox({ skeleton, topic }: Props) {
  const [message, setMessage] = useState("");
  const [streamText, setStreamText] = useState("");
  const [risk, setRisk] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const endRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [streamText, risk, loading]);

  async function handleSend(event: React.FormEvent) {
    event.preventDefault();
    if (!skeleton || loading) return;

    setLoading(true);
    setStreamText("");
    setRisk(null);

    try {
      const res = await fetch("http://localhost:8000/api/chat/stream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question: message.trim(),
          topic,
          skeleton,
        }),
      });

      if (!res.ok) {
        const text = await res.text();
        throw new Error(text || `HTTP ${res.status}`);
      }

      if (!res.body) {
        setStreamText("No stream response.");
        return;
      }

      const reader = res.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let buffer = "";
      let hasDataChunk = false;

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });

        const parts = buffer.split(/\r?\n\r?\n/);
        buffer = parts.pop() ?? "";

        for (const part of parts) {
          const lines = part.split(/\r?\n/);
          let eventType = "message";
          let dataPayload = "";
          for (const line of lines) {
            const normalizedLine = line.replace(/\r$/, "");
            if (normalizedLine.startsWith("event:")) {
              eventType = normalizedLine.replace("event:", "").trim();
            }
            if (normalizedLine.startsWith("data:")) {
              dataPayload += normalizedLine.replace("data:", "").trim();
            }
          }

          if (eventType === "meta") {
            try {
              const meta = JSON.parse(dataPayload);
              if (meta?.risk) setRisk(meta.risk);
            } catch {
              setRisk(null);
            }
          } else if (eventType === "data") {
            hasDataChunk = true;
            setStreamText((prev) => stripMarkdownSymbols(prev + dataPayload));
          } else if (eventType === "done") {
            try {
              const donePayload = JSON.parse(dataPayload);
              if (donePayload?.ok === false) {
                setStreamText(stripMarkdownSymbols(donePayload.error ?? "聊天流式接口返回错误"));
              } else if (!hasDataChunk) {
                setStreamText("未收到文本分片，请检查后端日志或 LLM 配置。");
              }
            } catch {
              if (!hasDataChunk) {
                setStreamText("请求已结束，但未收到文本分片。");
              }
            }
            break;
          }
        }
      }
    } catch (error) {
      setStreamText(error instanceof Error ? error.message : String(error));
    } finally {
      setLoading(false);
    }
  }

  function handleKeyDown(event: React.KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      if (message.trim()) {
        handleSend(event as unknown as React.FormEvent);
      }
    }
  }

  return (
    <div className="chat">
      <h2 className="section-title">聊天解读</h2>
      <form onSubmit={handleSend} className="form">
        <label>问题</label>
        <textarea
          rows={4}
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="输入你的问题..."
          disabled={!skeleton}
        />
        <button type="submit" disabled={loading || !skeleton || !message.trim()}>
          {loading ? "生成中..." : "发送"}
        </button>
      </form>

      {!skeleton && <div className="hint">请先在左侧完成排盘</div>}
      {risk && <div className="output">风险等级：{risk}</div>}
      <div className="output chat-stream">
        {streamText || (loading ? "生成中..." : "等待输入...")}
        <div ref={endRef} />
      </div>
    </div>
  );
}
