import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import {
  fetchHCPs,
  fetchInteractions,
  createInteraction,
  sendChatMessage,
} from "../api/api";

export const loadHCPs = createAsyncThunk("interactions/loadHCPs", async () => {
  return await fetchHCPs();
});

export const loadInteractions = createAsyncThunk(
  "interactions/loadInteractions",
  async (hcpId) => {
    return await fetchInteractions(hcpId);
  }
);

export const submitInteraction = createAsyncThunk(
  "interactions/submitInteraction",
  async (payload) => {
    return await createInteraction(payload);
  }
);

export const sendMessage = createAsyncThunk(
  "interactions/sendMessage",
  async ({ message, hcpId, threadId }) => {
    const userEntry = { role: "user", text: message };
    const response = await sendChatMessage(message, hcpId, threadId);
    return { userEntry, agentEntry: { role: "agent", text: response.reply, tools: response.tool_calls } };
  }
);

const initialState = {
  hcps: [],
  selectedHcpId: null,
  interactions: [],
  chatMessages: [],
  mode: "form", // "form" | "chat"
  status: "idle",
  chatStatus: "idle",
  lastSubmitStatus: null,
  error: null,
};

const interactionsSlice = createSlice({
  name: "interactions",
  initialState,
  reducers: {
    setSelectedHcp(state, action) {
      state.selectedHcpId = action.payload;
    },
    setMode(state, action) {
      state.mode = action.payload;
    },
    clearChat(state) {
      state.chatMessages = [];
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(loadHCPs.fulfilled, (state, action) => {
        state.hcps = action.payload;
        if (!state.selectedHcpId && action.payload.length > 0) {
          state.selectedHcpId = action.payload[0].id;
        }
      })
      .addCase(loadInteractions.pending, (state) => {
        state.status = "loading";
      })
      .addCase(loadInteractions.fulfilled, (state, action) => {
        state.status = "succeeded";
        state.interactions = action.payload;
      })
      .addCase(loadInteractions.rejected, (state, action) => {
        state.status = "failed";
        state.error = action.error.message;
      })
      .addCase(submitInteraction.pending, (state) => {
        state.lastSubmitStatus = "pending";
      })
      .addCase(submitInteraction.fulfilled, (state, action) => {
        state.lastSubmitStatus = "succeeded";
        state.interactions.unshift(action.payload);
      })
      .addCase(submitInteraction.rejected, (state, action) => {
        state.lastSubmitStatus = "failed";
        state.error = action.error.message;
      })
      .addCase(sendMessage.pending, (state) => {
        state.chatStatus = "loading";
      })
      .addCase(sendMessage.fulfilled, (state, action) => {
        state.chatStatus = "succeeded";
        state.chatMessages.push(action.payload.userEntry);
        state.chatMessages.push(action.payload.agentEntry);
      })
      .addCase(sendMessage.rejected, (state, action) => {
        state.chatStatus = "failed";
        state.error = action.error.message;
      });
  },
});

export const { setSelectedHcp, setMode, clearChat } = interactionsSlice.actions;
export default interactionsSlice.reducer;
