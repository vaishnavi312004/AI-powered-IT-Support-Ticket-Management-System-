import { useState } from "react";

import api from "../api/client";

export default function ChatbotPanel({ ticketId }) {
  const [question, setQuestion] = useState("What is the current status?");
  const [answer, setAnswer] = useState("");

  const ask = async () => {
    const { data } = await api.post("/chatbot/ticket", { ticket_id: ticketId, question });
    setAnswer(data.answer);
  };

  return (
    <div className="chatbot-panel">
      <h4>Ticket Insight Bot</h4>
      <input value={question} onChange={(e) => setQuestion(e.target.value)} />
      <button onClick={ask}>Ask</button>
      {answer && <p>{answer}</p>}
    </div>
  );
}
