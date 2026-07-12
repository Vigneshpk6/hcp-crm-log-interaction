import React, { useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { submitInteraction } from "../redux/interactionsSlice";

const TYPES = ["call", "visit", "email"];

export default function StructuredForm() {
  const dispatch = useDispatch();
  const selectedHcpId = useSelector((s) => s.interactions.selectedHcpId);
  const submitStatus = useSelector((s) => s.interactions.lastSubmitStatus);

  const [interactionType, setInteractionType] = useState("visit");
  const [notes, setNotes] = useState("");
  const [products, setProducts] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!selectedHcpId || !notes.trim()) return;

    dispatch(
      submitInteraction({
        hcp_id: selectedHcpId,
        interaction_type: interactionType,
        raw_notes: notes,
        products_discussed: products,
      })
    );
    setNotes("");
    setProducts("");
  };

  return (
    <form className="card panel" onSubmit={handleSubmit}>
      <div className="field-row">
        <div className="field-group">
          <label htmlFor="interaction-type">Interaction type</label>
          <select
            id="interaction-type"
            value={interactionType}
            onChange={(e) => setInteractionType(e.target.value)}
          >
            {TYPES.map((t) => (
              <option key={t} value={t}>
                {t.charAt(0).toUpperCase() + t.slice(1)}
              </option>
            ))}
          </select>
        </div>

        <div className="field-group">
          <label htmlFor="products">Products discussed</label>
          <input
            id="products"
            type="text"
            placeholder="e.g. Cardivan, Glucomet"
            value={products}
            onChange={(e) => setProducts(e.target.value)}
          />
        </div>
      </div>

      <div className="field-group">
        <label htmlFor="notes">Notes</label>
        <textarea
          id="notes"
          placeholder="What happened in this interaction? Mention topics discussed, HCP reactions, and any commitments made."
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
          required
        />
      </div>

      <button className="primary-btn" type="submit" disabled={!selectedHcpId || submitStatus === "pending"}>
        {submitStatus === "pending" ? "Saving..." : "Log interaction"}
      </button>

      {submitStatus === "succeeded" && (
        <div className="status-banner">Interaction logged successfully.</div>
      )}
      {submitStatus === "failed" && (
        <div className="status-banner error">Something went wrong saving this interaction.</div>
      )}
    </form>
  );
}
