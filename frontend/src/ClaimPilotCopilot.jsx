import React, { useEffect, useRef, useState } from "react";
import {
  Bot,
  MessageCircle,
  Send,
  X,
  Sparkles,
  Trash2,
} from "lucide-react";

import { apiFetch } from "./lib/api";
import "./ClaimPilotCopilot.css";

const suggestions = [
  "Summarise my recent claims",
  "Explain my high-risk indicators",
  "What does human review mean?",
  "How can I improve claim completeness?",
];

export default function ClaimPilotCopilot() {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Hello! I'm ClaimPilot Copilot. I can help explain your claim records, risk indicators, and platform features. What would you like to understand?",
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const endRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading, open]);

  useEffect(() => {
    if (open) {
      inputRef.current?.focus();
    }
  }, [open]);

  async function sendMessage(value = input) {
    const question = value.trim();

    if (!question || loading) return;

    const previousMessages = messages.filter(
      (item) =>
        item.role === "user" || item.role === "assistant"
    );

    setInput("");
    setError("");
    setMessages((current) => [
      ...current,
      { role: "user", content: question },
    ]);
    setLoading(true);

    try {
      const result = await apiFetch("/api/copilot/chat", {
        method: "POST",
        body: JSON.stringify({
          message: question,
          history: previousMessages.slice(-10),
        }),
      });

      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: result.answer || "No response was returned.",
        },
      ]);
    } catch (err) {
      setError(err.message || "Unable to contact Copilot.");
    } finally {
      setLoading(false);
    }
  }

  function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      sendMessage();
    }
  }

  function clearChat() {
    setMessages([
      {
        role: "assistant",
        content:
          "Chat cleared. I'm ready to help with your ClaimPilot questions.",
      },
    ]);
    setError("");
  }

  return (
    <div className="cp-copilot-root">
      {open ? (
        <section
          className="cp-copilot-window"
          aria-label="ClaimPilot Copilot chat"
        >
          <header className="cp-copilot-header">
            <div className="cp-copilot-brand">
              <div className="cp-copilot-brand-icon">
                <Bot size={21} />
              </div>
              <div>
                <strong>ClaimPilot Copilot</strong>
                <span>
                  <i className="cp-copilot-online-dot" />
                  AI assistant · Groq
                </span>
              </div>
            </div>

            <div className="cp-copilot-header-actions">
              <button
                type="button"
                title="Clear conversation"
                aria-label="Clear conversation"
                onClick={clearChat}
              >
                <Trash2 size={17} />
              </button>
              <button
                type="button"
                title="Close Copilot"
                aria-label="Close Copilot"
                onClick={() => setOpen(false)}
              >
                <X size={19} />
              </button>
            </div>
          </header>

          <div className="cp-copilot-intro">
            <span className="cp-copilot-intro-icon">
              <Sparkles size={15} />
            </span>
            <span>
              Ask about your claims, risk indicators, and ClaimPilot.
            </span>
          </div>

          <div className="cp-copilot-messages">
            {messages.map((message, index) => (
              <div
                className={`cp-copilot-message-row ${
                  message.role === "user" ? "is-user" : "is-assistant"
                }`}
                key={`${index}-${message.role}`}
              >
                {message.role === "assistant" && (
                  <span className="cp-copilot-avatar">
                    <Bot size={15} />
                  </span>
                )}

                <div className="cp-copilot-bubble">
                  {message.content}
                </div>
              </div>
            ))}

            {loading && (
              <div className="cp-copilot-message-row is-assistant">
                <span className="cp-copilot-avatar">
                  <Bot size={15} />
                </span>
                <div className="cp-copilot-bubble cp-copilot-typing">
                  <span />
                  <span />
                  <span />
                </div>
              </div>
            )}

            {error && (
              <div className="cp-copilot-error" role="alert">
                {error}
                <button
                  type="button"
                  onClick={() => setError("")}
                  aria-label="Dismiss error"
                >
                  Dismiss
                </button>
              </div>
            )}

            <div ref={endRef} />
          </div>

          {messages.length <= 1 && (
            <div className="cp-copilot-suggestions">
              <span>TRY ASKING</span>
              {suggestions.map((suggestion) => (
                <button
                  type="button"
                  key={suggestion}
                  disabled={loading}
                  onClick={() => sendMessage(suggestion)}
                >
                  {suggestion}
                </button>
              ))}
            </div>
          )}

          <form
            className="cp-copilot-composer"
            onSubmit={(event) => {
              event.preventDefault();
              sendMessage();
            }}
          >
            <textarea
              ref={inputRef}
              value={input}
              onChange={(event) => setInput(event.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask ClaimPilot anything..."
              rows={1}
              maxLength={4000}
              disabled={loading}
            />
            <button
              type="submit"
              disabled={loading || !input.trim()}
              aria-label="Send message"
            >
              <Send size={17} />
            </button>
          </form>

          <footer className="cp-copilot-disclaimer">
            AI responses are advisory. Claim decisions require authorised
            human review.
          </footer>
        </section>
      ) : (
        <button
          type="button"
          className="cp-copilot-launcher"
          onClick={() => setOpen(true)}
          aria-label="Open ClaimPilot Copilot"
        >
          <MessageCircle size={23} />
          <span>Ask Copilot</span>
          <i />
        </button>
      )}
    </div>
  );
}
