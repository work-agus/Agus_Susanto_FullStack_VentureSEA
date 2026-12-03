import { useState } from "react";
import { PendingAction, chatWithAssistant, confirmAssistantAction } from "./api";

type Message = { role: "user" | "assistant"; text: string };

function renderInline(text: string) {
  // Safe inline formatting for **bold** and `code` (no dangerouslySetInnerHTML)
  const parts = text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g);
  return parts.map((part, idx) => {
    if (part.startsWith("**") && part.endsWith("**")) {
      return <strong key={idx}>{part.slice(2, -2)}</strong>;
    }
    if (part.startsWith("`") && part.endsWith("`")) {
      return <code key={idx}>{part.slice(1, -1)}</code>;
    }
    return part;
  });
}

function FormattedText({ text }: { text: string }) {
  const lines = text.split("\n");
  return (
    <div className="msg-body">
      {lines.map((line, i) => {
        const trimmed = line.trim();
        if (!trimmed) return <div key={i} className="msg-gap" />;
        const bullet = trimmed.match(/^[-*]\s+(.*)/);
        if (bullet) {
          return (
            <div key={i} className="msg-bullet">
              • {renderInline(bullet[1])}
            </div>
          );
        }
        return <div key={i}>{renderInline(line)}</div>;
      })}
    </div>
  );
}

function formatAction(action: PendingAction): string {
  if (action.tool === "add_note") {
    return `Add note to ticket #${action.arguments.ticket_id}: "${action.arguments.text}"`;
  }
  return `Close ticket #${action.arguments.ticket_id} (reason: "${action.arguments.reason}")`;
}

export function Assistant({ onChange }: { onChange: () => void }) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [pending, setPending] = useState<PendingAction[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function send(e: React.FormEvent) {
    e.preventDefault();
    const text = input.trim();
    if (!text || loading) return;

    setInput("");
    setError("");
    setMessages((prev) => [...prev, { role: "user", text }]);
    setLoading(true);
    try {
      const res = await chatWithAssistant(text, conversationId);
      setConversationId(res.conversation_id);
      setMessages((prev) => [...prev, { role: "assistant", text: res.reply }]);
      if (res.pending_actions.length > 0) {
        setPending((prev) => [...prev, ...res.pending_actions]);
      }
    } catch (err: any) {
      setError(err.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  async function handleConfirm(action: PendingAction, approve: boolean) {
    setError("");
    setLoading(true);
    try {
      const res = await confirmAssistantAction(action.id, approve);
      setPending((prev) => prev.filter((a) => a.id !== action.id));
      setMessages((prev) => [...prev, { role: "assistant", text: res.message }]);
      if (approve) onChange();
    } catch (err: any) {
      setError(err.message || "Could not process confirmation.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="assistant">
      <h3>Assistant</h3>
      <div className="chat-log">
        {messages.length === 0 && (
          <p className="meta">Ask about your team's tickets, or request a note or close.</p>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`msg msg-${m.role}`}>
            <strong>{m.role === "user" ? "You" : "Assistant"}:</strong>
            <FormattedText text={m.text} />
          </div>
        ))}
        {loading && <p className="meta">Thinking...</p>}
      </div>

      {pending.map((action) => (
        <div key={action.id} className="confirm-box">
          <p>
            <strong>Confirm action:</strong> {formatAction(action)}
          </p>
          <div className="confirm-actions">
            <button disabled={loading} onClick={() => handleConfirm(action, true)}>
              Confirm
            </button>
            <button disabled={loading} onClick={() => handleConfirm(action, false)}>
              Cancel
            </button>
          </div>
        </div>
      ))}

      {error && <p className="error">{error}</p>}

      <form className="chat-form" onSubmit={send}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask the assistant..."
          disabled={loading}
        />
        <button disabled={loading || !input.trim()}>Send</button>
      </form>
    </section>
  );
}
