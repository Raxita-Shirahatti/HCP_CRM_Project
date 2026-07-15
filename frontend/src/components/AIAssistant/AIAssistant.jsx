import React, { useState, useRef, useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { sendChatMessage, addUserMessage } from '../../store/chatSlice';
import styles from './AIAssistant.module.css';

const TOOL_LABELS = {
  log_interaction: '📋 Logged Interaction',
  edit_interaction: '✏️ Edited Interaction',
  suggest_followup: '💡 Suggested Follow-ups',
  summarize_interaction: '📝 Summarized Notes',
  get_interaction_history: '🔍 Retrieved History',
};

const AIAssistant = () => {
  const dispatch = useDispatch();
  const { messages, isLoading } = useSelector((state) => state.chat);
  const interactionId = useSelector((state) => state.interaction.id);
  const [inputValue, setInputValue] = useState('');
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  const handleSend = () => {
    const trimmed = inputValue.trim();
    if (!trimmed || isLoading) return;

    dispatch(addUserMessage(trimmed));
    dispatch(sendChatMessage({ message: trimmed, interactionId }));
    setInputValue('');
    inputRef.current?.focus();
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className={styles.assistantContainer}>
      {/* Header */}
      <div className={styles.header}>
        <div className={styles.headerIcon}>🤖</div>
        <div>
          <h2 className={styles.headerTitle}>AI Assistant</h2>
          <p className={styles.headerSubtitle}>Log interaction via chat</p>
        </div>
      </div>

      {/* Messages */}
      <div className={styles.messagesContainer} role="log" aria-live="polite">
        {messages.map((msg, index) => (
          <div
            key={index}
            className={`${styles.messageBubble} ${
              msg.role === 'user' ? styles.userBubble : styles.assistantBubble
            } ${msg.isError ? styles.errorBubble : ''}`}
          >
            {msg.tool_used && (
              <div className={styles.toolBadge}>
                {TOOL_LABELS[msg.tool_used] || msg.tool_used}
              </div>
            )}
            <p className={styles.messageText}>{msg.content}</p>
          </div>
        ))}

        {/* Loading indicator */}
        {isLoading && (
          <div className={`${styles.messageBubble} ${styles.assistantBubble}`}>
            <div className={styles.typingIndicator}>
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className={styles.inputArea}>
        <textarea
          ref={inputRef}
          className={styles.input}
          placeholder="Describe Interaction..."
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyDown={handleKeyDown}
          rows={2}
          disabled={isLoading}
          aria-label="Chat input"
        />
        <button
          className={styles.sendBtn}
          onClick={handleSend}
          disabled={isLoading || !inputValue.trim()}
          aria-label="Log interaction"
        >
          <span className={styles.sendBtnIcon}>▲</span>
          <span className={styles.sendBtnText}>Log</span>
        </button>
      </div>
    </div>
  );
};

export default AIAssistant;
