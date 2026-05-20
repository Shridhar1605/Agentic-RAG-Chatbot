import { useEffect, useRef } from 'react';

/**
 * Scrolls `ref` element to the bottom whenever `deps` change.
 * Uses smooth scrolling during streaming, instant on mount/history load.
 */
export function useScrollToBottom(
  ref: React.RefObject<HTMLElement | null>,
  deps: unknown[],
  behavior: ScrollBehavior = 'smooth',
) {
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    el.scrollTo({ top: el.scrollHeight, behavior });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);
}
