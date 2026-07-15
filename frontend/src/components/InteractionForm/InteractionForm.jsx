import React from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { setInteractionField } from '../../store/interactionSlice';
import styles from './InteractionForm.module.css';

const INTERACTION_TYPES = ['Meeting', 'Call', 'Email', 'Conference', 'Virtual Meeting'];
const SENTIMENT_OPTIONS = ['Positive', 'Neutral', 'Negative'];
const SENTIMENT_EMOJI = { Positive: '😊', Neutral: '😐', Negative: '😟' };

const InteractionForm = () => {
  const dispatch = useDispatch();
  const form = useSelector((state) => state.interaction);

  const handleChange = (field) => (e) => {
    dispatch(setInteractionField({ field, value: e.target.value }));
  };

  return (
    <div className={styles.formContainer}>
      <h1 className={styles.title}>Log HCP Interaction</h1>

      {/* Interaction Details */}
      <section className={styles.section}>
        <h2 className={styles.sectionTitle}>Interaction Details</h2>

        <div className={styles.row}>
          {/* HCP Name */}
          <div className={styles.fieldGroup}>
            <label className={styles.label}>HCP Name</label>
            <input
              type="text"
              className={styles.input}
              placeholder="Search or select HCP..."
              value={form.hcp_name || ''}
              onChange={handleChange('hcp_name')}
              readOnly
              aria-label="HCP Name (controlled by AI)"
            />
          </div>

          {/* Interaction Type */}
          <div className={styles.fieldGroup}>
            <label className={styles.label}>Interaction Type</label>
            <select
              className={styles.select}
              value={form.interaction_type || 'Meeting'}
              onChange={() => {}}
              aria-label="Interaction Type (controlled by AI)"
            >
              {INTERACTION_TYPES.map((t) => (
                <option key={t} value={t}>{t}</option>
              ))}
            </select>
          </div>
        </div>

        <div className={styles.row}>
          {/* Date */}
          <div className={styles.fieldGroup}>
            <label className={styles.label}>Date</label>
            <input
              type="date"
              className={styles.input}
              value={form.date || ''}
              onChange={handleChange('date')}
              readOnly
              aria-label="Date (controlled by AI)"
            />
          </div>

          {/* Time */}
          <div className={styles.fieldGroup}>
            <label className={styles.label}>Time</label>
            <input
              type="time"
              className={styles.input}
              value={form.time || ''}
              onChange={handleChange('time')}
              readOnly
              aria-label="Time (controlled by AI)"
            />
          </div>
        </div>

        {/* Attendees */}
        <div className={styles.fieldGroupFull}>
          <label className={styles.label}>Attendees</label>
          <input
            type="text"
            className={styles.input}
            placeholder="Enter names or search..."
            value={form.attendees || ''}
            onChange={handleChange('attendees')}
            readOnly
            aria-label="Attendees (controlled by AI)"
          />
        </div>

        {/* Topics Discussed */}
        <div className={styles.fieldGroupFull}>
          <label className={styles.label}>Topics Discussed</label>
          <textarea
            className={styles.textarea}
            placeholder="Enter key discussion points..."
            value={form.topics_discussed || ''}
            onChange={handleChange('topics_discussed')}
            readOnly
            rows={4}
            aria-label="Topics Discussed (controlled by AI)"
          />
          <button className={styles.voiceNoteBtn} disabled>
            🎙 Summarize from Voice Note (Requires Consent)
          </button>
        </div>
      </section>

      {/* Materials Shared / Samples Distributed */}
      <section className={styles.section}>
        <h2 className={styles.sectionTitle}>Materials Shared / Samples Distributed</h2>

        <div className={styles.materialsBlock}>
          <div className={styles.materialsHeader}>
            <span className={styles.subLabel}>Materials Shared</span>
            <button className={styles.searchAddBtn} disabled>🔍 Search/Add</button>
          </div>
          {form.materials_shared && form.materials_shared.length > 0 ? (
            <ul className={styles.itemList}>
              {form.materials_shared.map((m, i) => (
                <li key={i} className={styles.itemChip}>{m}</li>
              ))}
            </ul>
          ) : (
            <p className={styles.emptyText}>No materials added.</p>
          )}
        </div>

        <div className={styles.materialsBlock}>
          <div className={styles.materialsHeader}>
            <span className={styles.subLabel}>Samples Distributed</span>
            <button className={styles.addSampleBtn} disabled>+ Add Sample</button>
          </div>
          {form.samples_distributed && form.samples_distributed.length > 0 ? (
            <ul className={styles.itemList}>
              {form.samples_distributed.map((s, i) => (
                <li key={i} className={styles.itemChip}>{s}</li>
              ))}
            </ul>
          ) : (
            <p className={styles.emptyText}>No samples added.</p>
          )}
        </div>
      </section>

        {/* Sentiment */}
      <section className={styles.section}>
        <h2 className={styles.sectionTitle}>Observed/Inferred HCP Sentiment</h2>
        <div className={styles.sentimentGroup}>
          {SENTIMENT_OPTIONS.map((s) => (
            <label key={s} className={styles.sentimentLabel}>
              <input
                type="radio"
                name="sentiment"
                value={s}
                checked={String(form.sentiment || 'Neutral').toLowerCase() === s.toLowerCase()}
                onChange={() => {}}
                readOnly
                aria-label={`Sentiment: ${s}`}
              />
              <span className={styles.sentimentText}>
                {SENTIMENT_EMOJI[s]} {s}
              </span>
            </label>
          ))}
        </div>
      </section>

      {/* Outcomes */}
      <section className={styles.section}>
        <h2 className={styles.sectionTitle}>Outcomes</h2>
        <textarea
          className={styles.textarea}
          placeholder="Key outcomes or agreements..."
          value={form.outcomes || ''}
          onChange={handleChange('outcomes')}
          readOnly
          rows={3}
          aria-label="Outcomes (controlled by AI)"
        />
      </section>

      {/* Follow-up Actions */}
      <section className={styles.section}>
        <h2 className={styles.sectionTitle}>Follow-up Actions</h2>
        <textarea
          className={styles.textarea}
          placeholder="Enter next steps or tasks..."
          value={form.follow_up_actions || ''}
          onChange={handleChange('follow_up_actions')}
          readOnly
          rows={3}
          aria-label="Follow-up Actions (controlled by AI)"
        />

        {/* AI Suggested Follow-ups */}
        {form.ai_suggested_followups && form.ai_suggested_followups.length > 0 && (
          <div className={styles.aiSuggestions}>
            <p className={styles.aiSuggestionsTitle}>✨ AI Suggested Follow-ups:</p>
            <ul>
              {form.ai_suggested_followups.map((s, i) => (
                <li key={i} className={styles.suggestionItem}>→ {s}</li>
              ))}
            </ul>
          </div>
        )}
      </section>

      {/* AI Control Notice */}
      <div className={styles.aiNotice}>
        🤖 This form is controlled exclusively by the AI assistant. Use the chat panel on the right to log and edit interactions.
      </div>
    </div>
  );
};

export default InteractionForm;
