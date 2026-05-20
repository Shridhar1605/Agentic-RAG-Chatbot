import React, { useState } from 'react';
import { useChat } from './hooks/useChat';
import { ChatWindow } from './components/ChatWindow';
import { InputBar } from './components/InputBar';
import { UploadPanel } from './components/UploadPanel';

export default function App() {
  const { messages, streamState, sendMessage, clearConversation, sessionId } = useChat();
  const [lastUploaded, setLastUploaded] = useState<string | null>(null);

  return (
    <div className="app-shell">
      {/* ── Sidebar ─────────────────────────────────── */}
      <aside className="sidebar">
        {/* Logo */}
        <div className="sidebar-logo">
          <div className="logo-icon" aria-hidden="true">✦</div>
          <div>
            <h1>RAG Chat</h1>
            <span>Agentic Hybrid Search</span>
          </div>
        </div>

        {/* Upload */}
        <UploadPanel onUploadDone={(name) => setLastUploaded(name)} />

        {/* Spacer + footer */}
        <div className="sidebar-footer">
          {lastUploaded && (
            <div className="upload-status success" style={{ fontSize: '11px' }}>
              Active: {lastUploaded}
            </div>
          )}

          <button
            className="btn-clear"
            onClick={clearConversation}
            id="clear-chat-btn"
            disabled={messages.length === 0}
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none"
              stroke="currentColor" strokeWidth="2">
              <polyline points="3 6 5 6 21 6" />
              <path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6" />
              <path d="M10 11v6M14 11v6" />
              <path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2" />
            </svg>
            Clear Chat
          </button>

          <div style={{
            fontSize: '11px',
            color: 'var(--text-muted)',
            padding: '4px 4px',
            lineHeight: 1.6,
          }}>
            Session ID<br />
            <span style={{ fontFamily: 'monospace', fontSize: '10px', wordBreak: 'break-all' }}>
              {sessionId.slice(0, 18)}…
            </span>
          </div>
        </div>
      </aside>

      {/* ── Main chat area ───────────────────────────── */}
      <main className="chat-area">
        {/* Header */}
        <header className="chat-header">
          <h2>Conversation</h2>
          <div className="status-text">
            <span className="status-dot" />
            {streamState === 'idle' && 'Ready'}
            {streamState === 'thinking' && 'Thinking…'}
            {streamState === 'streaming' && 'Streaming…'}
            {streamState === 'error' && 'Error — retrying'}
          </div>
        </header>

        {/* Messages */}
        <ChatWindow messages={messages} streamState={streamState} />

        {/* Input */}
        <InputBar onSend={sendMessage} streamState={streamState} />
      </main>
    </div>
  );
}
