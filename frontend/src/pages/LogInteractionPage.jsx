import React from 'react';
import InteractionForm from '../components/InteractionForm/InteractionForm';
import AIAssistant from '../components/AIAssistant/AIAssistant';
import styles from './LogInteractionPage.module.css';

const LogInteractionPage = () => {
  return (
    <div className={styles.pageWrapper}>
      <div className={styles.splitLayout}>
        {/* Left Panel — Interaction Form */}
        <div className={styles.leftPanel}>
          <InteractionForm />
        </div>

        {/* Divider */}
        <div className={styles.divider} />

        {/* Right Panel — AI Assistant */}
        <div className={styles.rightPanel}>
          <AIAssistant />
        </div>
      </div>
    </div>
  );
};

export default LogInteractionPage;
