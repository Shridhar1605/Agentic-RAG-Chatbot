import React from 'react';

export function TypingIndicator() {
  return (
    <div className="message-row" style={{ alignItems: 'flex-start' }}>
      {/* AI avatar */}
      <div className="avatar ai" aria-hidden="true">✦</div>
      <div className="typing-indicator" aria-label="AI is thinking">
        <span />
        <span />
        <span />
      </div>
    </div>
  );
}
