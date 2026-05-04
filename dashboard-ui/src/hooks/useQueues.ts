import { useState, useEffect, useRef, useCallback } from 'react';
import type { QueueStatsResponse } from '../types/api';
import { getQueues } from '../api/client';

export interface RateHistory {
  publishRate: number[];
  deliverRate: number[];
}

export interface QueuesState {
  data: QueueStatsResponse | null;
  rateHistory: Record<string, RateHistory>;
  error: string | null;
  loading: boolean;
  stale: boolean;
  lastFetchedAt: Date | null;
}

const MAX_HISTORY = 60;

function appendRate(arr: number[], value: number): number[] {
  const next = [...arr, value];
  return next.length > MAX_HISTORY ? next.slice(next.length - MAX_HISTORY) : next;
}

export function useQueues(intervalMs: number, paused: boolean) {
  const [state, setState] = useState<QueuesState>({
    data: null,
    rateHistory: {},
    error: null,
    loading: true,
    stale: false,
    lastFetchedAt: null,
  });

  const historyRef = useRef<Record<string, RateHistory>>({});

  const fetchData = useCallback(async (signal?: AbortSignal) => {
    try {
      const data = await getQueues(signal);
      const now = new Date();

      // Update rate history
      const history = { ...historyRef.current };
      for (const q of data.queues) {
        const prev = history[q.name] || { publishRate: [], deliverRate: [] };
        history[q.name] = {
          publishRate: appendRate(prev.publishRate, q.publishRate),
          deliverRate: appendRate(prev.deliverRate, q.deliverRate),
        };
      }
      historyRef.current = history;

      setState({
        data,
        rateHistory: history,
        error: null,
        loading: false,
        stale: false,
        lastFetchedAt: now,
      });
    } catch (err: unknown) {
      if (err instanceof DOMException && err.name === 'AbortError') return;
      setState(prev => ({
        ...prev,
        error: err instanceof Error ? err.message : 'Unknown error',
        loading: false,
        stale: true,
      }));
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    fetchData(controller.signal);
    return () => controller.abort();
  }, [fetchData]);

  useEffect(() => {
    if (paused) return;
    const controller = new AbortController();
    const id = setInterval(() => fetchData(controller.signal), intervalMs);
    return () => {
      clearInterval(id);
      controller.abort();
    };
  }, [intervalMs, paused, fetchData]);

  return state;
}
