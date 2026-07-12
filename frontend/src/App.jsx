import React from "react";
import LogInteractionScreen from "./components/LogInteractionScreen";

export default function App() {
  return (
    <div className="app-shell">
      <div className="app-header">
        <div>
          <div className="eyebrow">AI-First CRM · HCP Module</div>
          <h1>Log Interaction</h1>
        </div>
      </div>
      <LogInteractionScreen />
    </div>
  );
}
