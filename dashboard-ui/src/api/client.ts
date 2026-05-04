import type { QueueStatsResponse, ConsumerListResponse, HealthResult } from '../types/api';

const BASE = '';

async function fetchJson<T>(url: string, signal?: AbortSignal): Promise<T> {
  const res = await fetch(`${BASE}${url}`, { signal });
  if (!res.ok) {
    throw new Error(`${res.status} ${res.statusText}`);
  }
  return res.json();
}

export function getQueues(signal?: AbortSignal) {
  return fetchJson<QueueStatsResponse>('/api/queues', signal);
}

export function getConsumers(queueName: string, signal?: AbortSignal) {
  return fetchJson<ConsumerListResponse>(
    `/api/queues/${encodeURIComponent(queueName)}/consumers`,
    signal
  );
}

export function getReadiness(signal?: AbortSignal) {
  return fetchJson<HealthResult>('/readyz', signal);
}
