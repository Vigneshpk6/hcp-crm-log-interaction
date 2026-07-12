import React, { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { loadInteractions } from "../redux/interactionsSlice";

export default function InteractionHistory() {
  const dispatch = useDispatch();
  const selectedHcpId = useSelector((s) => s.interactions.selectedHcpId);
  const interactions = useSelector((s) => s.interactions.interactions);
  const lastSubmitStatus = useSelector((s) => s.interactions.lastSubmitStatus);
  const chatStatus = useSelector((s) => s.interactions.chatStatus);

  useEffect(() => {
    if (selectedHcpId) {
      dispatch(loadInteractions(selectedHcpId));
    }
    // Refresh whenever a new interaction is logged via form or chat
  }, [selectedHcpId, lastSubmitStatus, chatStatus, dispatch]);

  return (
    <div className="history-list">
      <h3>Interaction history</h3>
      {interactions.length === 0 && (
        <div className="chat-empty">No interactions logged yet for this HCP.</div>
      )}
      {interactions.map((i) => (
        <div key={i.id} className="history-item">
          <div className="meta">
            <span>{i.interaction_type}</span>
            <span>{new Date(i.created_at).toLocaleDateString()}</span>
          </div>
          <div>{i.summary || i.raw_notes}</div>
          {i.sentiment && (
            <div style={{ marginTop: 6 }}>
              Sentiment: <span className={`sentiment-tag ${i.sentiment}`}>{i.sentiment}</span>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
