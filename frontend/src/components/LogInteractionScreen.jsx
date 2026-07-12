import React, { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { loadHCPs, setSelectedHcp, setMode } from "../redux/interactionsSlice";
import StructuredForm from "./StructuredForm";
import ChatInterface from "./ChatInterface";
import InteractionHistory from "./InteractionHistory";

export default function LogInteractionScreen() {
  const dispatch = useDispatch();
  const hcps = useSelector((s) => s.interactions.hcps);
  const selectedHcpId = useSelector((s) => s.interactions.selectedHcpId);
  const mode = useSelector((s) => s.interactions.mode);

  useEffect(() => {
    dispatch(loadHCPs());
  }, [dispatch]);

  return (
    <div>
      <div className="hcp-select-row">
        <label htmlFor="hcp-select">Healthcare professional</label>
        <select
          id="hcp-select"
          value={selectedHcpId || ""}
          onChange={(e) => dispatch(setSelectedHcp(Number(e.target.value)))}
        >
          {hcps.length === 0 && <option value="">No HCPs found — seed the database</option>}
          {hcps.map((h) => (
            <option key={h.id} value={h.id}>
              {h.name} — {h.specialty}
            </option>
          ))}
        </select>
      </div>

      <div className="mode-toggle">
        <button className={mode === "form" ? "active" : ""} onClick={() => dispatch(setMode("form"))}>
          Structured form
        </button>
        <button className={mode === "chat" ? "active" : ""} onClick={() => dispatch(setMode("chat"))}>
          Chat
        </button>
      </div>

      {mode === "form" ? <StructuredForm /> : <ChatInterface />}

      <InteractionHistory />
    </div>
  );
}
