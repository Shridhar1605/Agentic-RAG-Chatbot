import React, { useRef } from 'react';
import type { Message, StreamState } from '../types/chat';
import { MessageBubble } from './MessageBubble';
import { TypingIndicator } from './TypingIndicator';
import { useScrollToBottom } from '../hooks/useScrollToBottom';

interface Props {
  messages: Message[];
  streamState: StreamState;
}

export function ChatWindow({ messages, streamState }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);

  // Auto-scroll whenever messages update or new tokens arrive
  useScrollToBottom(containerRef, [messages]);

  const isEmpty = messages.length === 0;

  return (
    <div className="chat-window" ref={containerRef} id="chat-window">
      {isEmpty ? (
        <div className="empty-state">
          <div className="empty-icon">✦</div>
          <h3>Agentic Hybrid RAG</h3>
          <p>
            Upload a PDF in the sidebar, then ask anything about it. The AI will
            rewrite your query, retrieve relevant passages, rerank them, and
            stream an answer with citations.
          </p>
        </div>
      ) : (
        <>
          {messages.map((msg) => (
            <MessageBubble key={msg.id} message={msg} />
          ))}

          {/* Show typing dots while pipeline is running (before first token) */}
          {streamState === 'thinking' && <TypingIndicator />}
        </>
      )}
    </div>
  );
}
