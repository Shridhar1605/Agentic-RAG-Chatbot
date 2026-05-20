import React, { useRef, useCallback, useEffect } from 'react';
import type { StreamState } from '../types/chat';

interface Props {
  onSend: (text: string) => void;
  streamState: StreamState;
}

export function InputBar({ onSend, streamState }: Props) {
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const isDisabled = streamState === 'thinking' || streamState === 'streaming';

  // Auto-resize textarea
  const resize = () => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${Math.min(el.scrollHeight, 160)}px`;
  };

  const submit = useCallback(() => {
    const el = textareaRef.current;
    if (!el || !el.value.trim() || isDisabled) return;
    onSend(el.value);
    el.value = '';
    el.style.height = 'auto';
  }, [onSend, isDisabled]);

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      submit();
    }
  };

  // Focus input once streaming finishes
  useEffect(() => {
    if (streamState === 'idle') textareaRef.current?.focus();
  }, [streamState]);

  return (
    <div className="input-bar">
      <div className="input-row">
        <textarea
          ref={textareaRef}
          id="chat-input"
          rows={1}
          placeholder={isDisabled ? 'Waiting for response…' : 'Ask a question… (Enter to send, Shift+Enter for newline)'}
          onInput={resize}
          onKeyDown={handleKeyDown}
          disabled={isDisabled}
          aria-label="Chat input"
          autoFocus
        />

        <button
          className="send-btn"
          onClick={submit}
          disabled={isDisabled}
          aria-label="Send message"
          id="send-btn"
        >
          {isDisabled ? (
            /* Loading spinner */
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"
              style={{ animation: 'spin 1s linear infinite' }}>
              <path d="M21 12a9 9 0 1 1-6.219-8.56" />
            </svg>
          ) : (
            /* Send arrow */
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
              <line x1="22" y1="2" x2="11" y2="13" />
              <polygon points="22 2 15 22 11 13 2 9 22 2" />
            </svg>
          )}
        </button>
      </div>

      <p className="input-hint">
        {isDisabled
          ? streamState === 'thinking'
            ? '⚙️ Running retrieval pipeline…'
            : '⚡ Streaming response…'
          : 'Powered by Gemini · Hybrid RAG · Cross-encoder reranking'}
      </p>
    </div>
  );
}
