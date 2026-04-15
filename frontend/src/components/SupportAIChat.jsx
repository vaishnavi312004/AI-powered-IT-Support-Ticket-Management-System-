import { useState } from "react";
import api from "../api/client";

export default function SupportAIChat() {
  const [messages, setMessages] = useState([
    {
      role: "bot",
      text: "Hi 👋 I’m Support AI. How can I help you today?"
    }
  ]);

  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const userText = input;
    setInput("");

    // Add user message
    setMessages(prev => [
      ...prev,
      { role: "user", text: userText }
    ]);

    setLoading(true);

    try {
      const res = await api.post("/chat", {
        message: userText
      });

      setMessages(prev => [
        ...prev,
        { role: "bot", text: res.data.reply }
      ]);
    } catch (err) {
      setMessages(prev => [
        ...prev,
        {
          role: "bot",
          text: "⚠️ Sorry, something went wrong. Please try again."
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="support-ai-body">
      {/* Messages */}
      <div className="support-ai-messages">
        {messages.map((m, index) => (
          <div key={index} className={`msg ${m.role}`}>
            {m.text}
          </div>
        ))}

        {loading && (
          <div className="msg bot">Typing…</div>
        )}
      </div>

      {/* Input */}
      <div className="support-ai-input">
        <input
          type="text"
          placeholder="Ask me anything about your issue…"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === "Enter" && sendMessage()}
        />
        <button onClick={sendMessage}>➤</button>
      </div>
    </div>
  );
}