import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  id: null,
  hcp_name: '',
  interaction_type: 'Meeting',
  date: new Date().toISOString().split('T')[0],
  time: new Date().toTimeString().slice(0, 5),
  attendees: '',
  topics_discussed: '',
  materials_shared: [],
  samples_distributed: [],
  sentiment: 'Neutral',
  outcomes: '',
  follow_up_actions: '',
  ai_suggested_followups: [],
  isLoading: false,
  error: null,
};

const interactionSlice = createSlice({
  name: 'interaction',
  initialState,
  reducers: {
    setInteractionField: (state, action) => {
      const { field, value } = action.payload;
      state[field] = value;
    },
    setInteractionData: (state, action) => {
      const data = action.payload;
      Object.keys(data).forEach((key) => {
        if (key in state && data[key] !== null && data[key] !== undefined) {
          state[key] = data[key];
        }
      });
    },
    setInteractionId: (state, action) => {
      state.id = action.payload;
    },
    resetInteraction: () => initialState,
    setLoading: (state, action) => {
      state.isLoading = action.payload;
    },
    setError: (state, action) => {
      state.error = action.payload;
    },
  },
});

export const {
  setInteractionField,
  setInteractionData,
  setInteractionId,
  resetInteraction,
  setLoading,
  setError,
} = interactionSlice.actions;

export default interactionSlice.reducer;
