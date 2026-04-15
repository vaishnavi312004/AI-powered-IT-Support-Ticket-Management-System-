import { useState } from "react";
import SupportAIChat from "./SupportAIChat"; // ✅ ONLY THIS

export default function ChatbotWidget() {
  const [open, setOpen] = useState(false);

  return (
    <>
      {/* Floating Button */}
      <div className="chatbot-fab" onClick={() => setOpen(true)}>
        💬
      </div>

      {/* Chat Popup */}
      {open && (
        <div className="chatbot-popup">
          <div className="chatbot-header">
            <span>Support AI</span>
            <button onClick={() => setOpen(false)}>✖</button>
          </div>

          {/* ✅ CORRECT BOT */}
          <SupportAIChat />
        </div>
      )}
    </>
  );
}