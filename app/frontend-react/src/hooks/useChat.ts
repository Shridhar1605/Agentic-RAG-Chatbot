import { useState, useCallback, useEffect, useRef } from 'react';
import { v4 as uuidv4 } from 'uuid';
import type { Message, StreamState } from '../types/chat';
import { streamChat, fetchHistory, clearHistory } from '../services/chatApi';

// ---------------------------------------------------------------------------
// Session ID — persisted in localStorage so page refreshes keep history
// ---------------------------------------------------------------------------
function getOrCreateSessionId(): string {
  const key = 'rag_session_id';
  const existing = localStorage.getItem(key);
  if (existing) return existing;
  const id = uuidv4();
  localStorage.setItem(key, id);
  return id;
}

const MESSAGES_KEY = 'rag_messages';

function loadPersistedMessages(): Message[] {
  try {
    const raw = localStorage.getItem(MESSAGES_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw) as Message[];
    // Revive timestamp strings back to Date objects
    return parsed.map((m) => ({ ...m, isStreaming: false, timestamp: new Date(m.timestamp) }));
  } catch {
    return [];
  }
}

function persistMessages(messages: Message[]): void {
  try {
    const toSave = messages.map((m) => ({ ...m, isStreaming: false }));
    localStorage.setItem(MESSAGES_KEY, JSON.stringify(toSave));
  } catch {
    // Quota errors — silently ignore
  }
}

// ---------------------------------------------------------------------------
// useChat hook
// ---------------------------------------------------------------------------
export function useChat() {
  const sessionId = useRef<string>(getOrCreateSessionId());

  // Initialise from localStorage immediately — no loading flash
  const [messages, setMessages] = useState<Message[]>(loadPersistedMessages);
  const [streamState, setStreamState] = useState<StreamState>('idle');
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Mutable guard so sendMessage never runs concurrently. Using a ref instead
  // of streamState avoids stale-closure issues inside the callback.
  const isStreamingRef = useRef(false);

  // ---- Sync with backend history on first mount ---------------------------
  // If localStorage is empty (first visit or cleared), pull from the backend.
  useEffect(() => {
    const local = loadPersistedMessages();
    if (local.length > 0) return; // Already have local data — skip backend call

    fetchHistory(sessionId.current).then((history) => {
      if (!history.length) return;
      const rehydrated: Message[] = history.flatMap((entry) => [
        {
          id: uuidv4(),
          role: 'user' as const,
          content: entry.query,
          isStreaming: false,
          timestamp: new Date(),
        },
        {
          id: uuidv4(),
          role: 'assistant' as const,
          content: entry.answer,
          isStreaming: false,
          timestamp: new Date(),
        },
      ]);
      setMessages(rehydrated);
      persistMessages(rehydrated);
    });
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // ---- Send a message and stream the response ----------------------------
  const sendMessage = useCallback(async (text: string) => {
    if (!text.trim() || isStreamingRef.current) return;

    isStreamingRef.current = true;
    setErrorMsg(null);

    // 1. Add user message immediately
    const userMsg: Message = {
      id: uuidv4(),
      role: 'user',
      content: text.trim(),
      isStreaming: false,
      timestamp: new Date(),
    };

    // 2. Add placeholder assistant message
    const assistantId = uuidv4();
    const assistantMsg: Message = {
      id: assistantId,
      role: 'assistant',
      content: '',
      isStreaming: true,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMsg, assistantMsg]);
    setStreamState('thinking');

    // ---- Token accumulation buffer ----------------------------------------
    // Accumulate ALL tokens in a plain mutable variable. React's functional
    // setState always uses the latest state, but when multiple onToken calls
    // fire synchronously inside a single read() chunk they all capture the
    // same stale `m.content` — tokens drop. Buffering outside React and then
    // writing the full accumulated string avoids this entirely.
    let accumulated = '';
    let firstToken = true;
    let flushPending = false;

    const flushTokens = () => {
      flushPending = false;
      const snapshot = accumulated; // capture before next async tick
      setMessages((prev) =>
        prev.map((m) =>
          m.id === assistantId ? { ...m, content: snapshot, isStreaming: true } : m,
        ),
      );
    };

    await streamChat(
      text.trim(),
      sessionId.current,

      // onToken — buffer & schedule one DOM update per microtask batch
      (token: string) => {
        if (firstToken) {
          setStreamState('streaming');
          firstToken = false;
        }
        accumulated += token;
        if (!flushPending) {
          flushPending = true;
          // Flush after the current synchronous burst so we never drop tokens
          queueMicrotask(flushTokens);
        }
      },

      // onDone — write final accumulated content and mark complete
      () => {
        const finalContent = accumulated;
        setMessages((prev) => {
          const updated = prev.map((m) =>
            m.id === assistantId
              ? { ...m, content: finalContent, isStreaming: false }
              : m,
          );
          // Persist right away so a refresh shows the answer immediately
          persistMessages(updated);
          return updated;
        });
        isStreamingRef.current = false;
        setStreamState('idle');
      },

      // onError
      (err: string) => {
        setMessages((prev) =>
          prev.map((m) =>
            m.id === assistantId
              ? { ...m, content: `⚠️ ${err}`, isStreaming: false }
              : m,
          ),
        );
        setErrorMsg(err);
        isStreamingRef.current = false;
        setStreamState('error');
        setTimeout(() => setStreamState('idle'), 3000);
      },
    );
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // ---- Clear conversation -----------------------------------------------
  const clearConversation = useCallback(async () => {
    await clearHistory(sessionId.current);
    setMessages([]);
    localStorage.removeItem(MESSAGES_KEY);
    isStreamingRef.current = false;
    setStreamState('idle');
    setErrorMsg(null);
  }, []);

  return {
    messages,
    streamState,
    errorMsg,
    sendMessage,
    clearConversation,
    sessionId: sessionId.current,
  };
}
