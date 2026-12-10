import { act, renderHook } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import { useOnlineStatus } from './useOnlineStatus';

function setOnlineStatus(isOnline: boolean) {
  Object.defineProperty(navigator, 'onLine', {
    configurable: true,
    value: isOnline,
  });
}

afterEach(() => {
  setOnlineStatus(true);
});

describe('useOnlineStatus', () => {
  it('returns the initial browser connectivity status', () => {
    setOnlineStatus(false);

    const { result } = renderHook(() => useOnlineStatus());

    expect(result.current).toBe(false);
  });

  it('updates when the browser comes online', () => {
    setOnlineStatus(false);

    const { result } = renderHook(() => useOnlineStatus());

    act(() => {
      window.dispatchEvent(new Event('online'));
    });

    expect(result.current).toBe(true);
  });

  it('updates when the browser goes offline', () => {
    setOnlineStatus(true);

    const { result } = renderHook(() => useOnlineStatus());

    act(() => {
      window.dispatchEvent(new Event('offline'));
    });

    expect(result.current).toBe(false);
  });
});
