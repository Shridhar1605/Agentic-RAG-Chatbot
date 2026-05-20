import type { HistoryEntry } from '../types/chat';

const BASE = ''; // Vite proxy forwards /chat and /upload to :8000

// ---------------------------------------------------------------------------
// Stream chat — calls onToken for each chunk, onDone when finished
// ---------------------------------------------------------------------------
export async function streamChat(
  message: string,
  sessionId: string,
  onToken: (token: string) => void,
  onDone: () => void,
  onError: (err: string) => void,
): Promise<void> {
  let response: Response;
  try {
    response = await fetch(`${BASE}/chat/stream`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, session_id: sessionId }),
    });
  } catch (e) {
    onError('Cannot reach the backend. Is FastAPI running on port 8000?');
    return;
  }

  if (!response.ok || !response.body) {
    onError(`Backend error ${response.status}`);
    return;
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';
  let isDone = false;

  while (!isDone) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });

    // SSE frames are separated by \n\n (or \r\n\r\n — normalise first)
    const normalised = buffer.replace(/\r\n/g, '\n');
    const frames = normalised.split('\n\n');
    // Keep the last (potentially incomplete) frame in the buffer
    buffer = frames.pop() ?? '';

    for (const frame of frames) {
      if (!frame.trim()) continue;

      // Extract all data: lines in this frame (multi-line data support)
      const dataLines = frame
        .split('\n')
        .filter((l) => l.startsWith('data:'))
        .map((l) => l.slice(5).trim());

      for (const raw of dataLines) {
        if (!raw) continue;
        try {
          const parsed = JSON.parse(raw);
          if (parsed.done) {
            isDone = true;
            break;
          }
          if (parsed.error) {
            onError(parsed.error);
            isDone = true;
            break;
          }
          if (typeof parsed.token === 'string') {
            onToken(parsed.token);
          }
        } catch {
          // ignore malformed frames
        }
      }
    }
  }

  onDone();
}

// ---------------------------------------------------------------------------
// Fetch history for a session
// ---------------------------------------------------------------------------
export async function fetchHistory(sessionId: string): Promise<HistoryEntry[]> {
  try {
    const res = await fetch(`${BASE}/chat/history?session_id=${sessionId}`);
    if (!res.ok) return [];
    const data = await res.json();
    return (data.history ?? []) as HistoryEntry[];
  } catch {
    return [];
  }
}

// ---------------------------------------------------------------------------
// Clear session memory on backend
// ---------------------------------------------------------------------------
export async function clearHistory(sessionId: string): Promise<void> {
  await fetch(`${BASE}/chat/clear`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId }),
  });
}

// ---------------------------------------------------------------------------
// Upload a PDF
// ---------------------------------------------------------------------------
export async function uploadPdf(
  file: File,
  onProgress?: (status: 'uploading' | 'done' | 'error', msg?: string) => void,
): Promise<{ success: boolean; filename?: string; error?: string }> {
  onProgress?.('uploading');
  const form = new FormData();
  form.append('file', file);
  try {
    const res = await fetch(`${BASE}/upload`, { method: 'POST', body: form });
    if (!res.ok) {
      const err = `Upload failed (${res.status})`;
      onProgress?.('error', err);
      return { success: false, error: err };
    }
    const data = await res.json();
    onProgress?.('done');
    return { success: true, filename: data.filename };
  } catch (e) {
    const err = 'Upload failed — backend unreachable';
    onProgress?.('error', err);
    return { success: false, error: err };
  }
}
