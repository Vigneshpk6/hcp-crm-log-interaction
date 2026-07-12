import React, { useState, useRef, useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { sendMessage } from "../redux/interactionsSlice";

export default function ChatInterface() {
  const dispatch = useDispatch();
  const selectedHcpId = useSelector((s) => s.interactions.selectedHcpId);
  const chatMessages = useSelector((s) => s.interactions.chatMessages);
  const chatStatus = useSelector((s) => s.interactions.chatStatus);

  const [input, setInput] = useState("");
  const scrollRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [chatMessages, chatStatus]);

  const handleSend = (e) => {
    e.preventDefault();
    if (!input.trim()) return;
    dispatch(sendMessage({ message: input, hcpId: selectedHcpId, threadId: "demo-thread" }));
    setInput("");
  };

  return (
    <div className="card chat-window">
      <div className="chat-messages" ref={scrollRef}>
        {chatMessages.length === 0 && (
          <div className="chat-empty">
            Try: "Just visited Dr. Sharma, discussed the new cardio drug and she wants
            samples sent, follow up in 2 weeks."
          </div>
        )}
        {chatMessages.map((m, idx) => (
          <div key={idx} className={`chat-bubble ${m.role}`}>
            {m.role === "agent" && m.tools && m.tools.length > 0 && (
              <div className="tool-tag">{m.tools.join(", ")}</div>
            )}
            <div>{m.text}</div>
          </div>
        ))}
        {chatStatus === "loading" && (
          <div className="chat-bubble agent">Thinking...</div>
        )}
      </div>

      <form className="chat-input-row" onSubmit={handleSend}>
        <input
          type="text"
          placeholder="Describe the interaction, or ask about a doctor's history..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={!selectedHcpId}
        />
        <button className="primary-btn" type="submit" disabled={!selectedHcpId || chatStatus === "loading"}>
          Send
        </button>
      </form>
    </div>
  );
}
