import React, { useState, useEffect } from "react";
import { sendChat } from "../api/apiClient.js";

export default function ChatWindow({ session }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");

  useEffect(() => {
    if (session.summary) {
      setMessages([{ role: "system", content: session.summary }]);
    } else {
      setMessages([]);
    }
  }, [session]);

  async function handleSend() {
    if (!input.trim()) return;
    const userMsg = { role: "user", content: input };
    setMessages((prev) => [...prev, userMsg]);
    const messageToSend = input;
    setInput("");
    try {
      const res = await sendChat(session.id, messageToSend);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: res.reply },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "Error: Could not get response" },
      ]);
    }
  }

  return (
    <div className="flex flex-col h-full border rounded shadow">
      <div className="flex-1 overflow-auto p-4 bg-slate-50">
        {messages.map((m, i) => {
          // Normalize content: ensure it's always a string
          let displayContent;
          if (typeof m.content === "string") {
            displayContent = m.content;
          } else if (m.content && typeof m.content.text === "string") {
            displayContent = m.content.text; // use text field if available
          } else {
            displayContent = JSON.stringify(m.content, null, 2); // fallback
          }

          return (
            <div
              key={i}
              className={`mb-3 ${m.role === "user" ? "text-right" : ""}`}
            >
              <div
                className={`inline-block p-2 rounded ${
                  m.role === "user"
                    ? "bg-blue-500 text-white"
                    : "bg-white border"
                }`}
              >
                {displayContent}
              </div>
            </div>
          );
        })}
      </div>
      <div className="p-4 border-t flex gap-2">
        <input
          className="flex-1 border p-2 rounded"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleSend()}
        />
        <button
          className="bg-green-600 text-white px-4 rounded"
          onClick={handleSend}
        >
          Send
        </button>
      </div>
    </div>
  );
}
