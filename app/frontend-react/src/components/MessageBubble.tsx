import React from 'react';
import type { Message } from '../types/chat';

interface Props {
  message: Message;
}

function formatTime(date: Date): string {
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

export function MessageBubble({ message }: Props) {
  const isUser = message.role === 'user';

  return (
    <div className={`message-row ${isUser ? 'user' : ''}`}>
      {/* Avatar */}
      <div className={`avatar ${isUser ? 'user' : 'ai'}`} aria-hidden="true">
        {isUser ? 'U' : '✦'}
      </div>

      {/* Bubble */}
      <div>
        <div className={`bubble ${isUser ? 'user' : 'ai'}`}>
          {/* Render content with preserved whitespace and line breaks */}
          <span style={{ whiteSpace: 'pre-wrap' }}>{message.content}</span>

          {/* Blinking cursor while streaming */}
          {message.isStreaming && (
            <span className="streaming-cursor" aria-hidden="true" />
          )}
        </div>

        {/* Timestamp shown only once streaming is done */}
        {!message.isStreaming && (
          <div className="bubble-meta">{formatTime(message.timestamp)}</div>
        )}
      </div>
    </div>
  );
}
