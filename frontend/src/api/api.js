import axios from "axios";

const API_BASE_URL = process.env.REACT_APP_API_URL || "http://localhost:8000";

const client = axios.create({
  baseURL: API_BASE_URL,
  headers: { "Content-Type": "application/json" },
});

export const fetchHCPs = () => client.get("/hcps").then((r) => r.data);

export const createHCP = (payload) => client.post("/hcps", payload).then((r) => r.data);

export const fetchInteractions = (hcpId) =>
  client.get("/interactions", { params: hcpId ? { hcp_id: hcpId } : {} }).then((r) => r.data);

export const createInteraction = (payload) =>
  client.post("/interactions", payload).then((r) => r.data);

export const updateInteraction = (id, payload) =>
  client.patch(`/interactions/${id}`, payload).then((r) => r.data);

export const sendChatMessage = (message, hcpId, threadId) =>
  client
    .post("/chat", { message, hcp_id: hcpId, thread_id: threadId })
    .then((r) => r.data);

export const resetChat = (threadId) =>
  client.post("/chat/reset", null, { params: { thread_id: threadId } }).then((r) => r.data);

export default client;
