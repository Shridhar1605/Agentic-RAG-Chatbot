export type Role = 'user' | 'assistant';

export interface Message {
  id: string;
  role: Role;
  content: string;
  isStreaming?: boolean;
  timestamp: Date;
}

export interface HistoryEntry {
  query: string;
  answer: string;
}

export type StreamState = 'idle' | 'thinking' | 'streaming' | 'error';
