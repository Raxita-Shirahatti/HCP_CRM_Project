import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import axios from 'axios';
import { setInteractionData, setInteractionId } from './interactionSlice';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const sendChatMessage = createAsyncThunk(
  'chat/sendMessage',
  async ({ message, interactionId }, { dispatch, getState, rejectWithValue }) => {
    try {
      // Always get the freshest ID from Redux state
      const currentId = getState().interaction.id || interactionId || null;
      console.log('Sending chat - interactionId:', currentId);

      const response = await axios.post(`${API_BASE}/chat/`, {
        message,
        interaction_id: currentId,
      });

      const { reply, interaction, tool_used, interaction_id } = response.data;
      console.log('Response - interaction_id:', interaction_id, 'interaction:', interaction);

      if (interaction_id) {
        dispatch(setInteractionId(interaction_id));
      }
      // Update form fields — always apply if interaction data returned
      if (interaction) {
        dispatch(setInteractionData(interaction));
      }

      return { reply, tool_used };
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || 'Failed to connect to AI assistant.'
      );
    }
  }
);

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    messages: [
      {
        role: 'assistant',
        content:
          'Log interaction details here (e.g., "Met Dr. Smith, discussed Prodo-X efficacy, positive sentiment, shared brochure") or ask for help.',
      },
    ],
    isLoading: false,
    error: null,
  },
  reducers: {
    addUserMessage: (state, action) => {
      state.messages.push({ role: 'user', content: action.payload });
    },
    clearChat: (state) => {
      state.messages = [
        {
          role: 'assistant',
          content:
            'Log interaction details here (e.g., "Met Dr. Smith, discussed Prodo-X efficacy, positive sentiment, shared brochure") or ask for help.',
        },
      ];
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.isLoading = false;
        state.messages.push({
          role: 'assistant',
          content: action.payload.reply,
          tool_used: action.payload.tool_used,
        });
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload;
        state.messages.push({
          role: 'assistant',
          content: `⚠️ Error: ${action.payload}`,
          isError: true,
        });
      });
  },
});

export const { addUserMessage, clearChat } = chatSlice.actions;
export default chatSlice.reducer;
