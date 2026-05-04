import { useState, useEffect } from 'react';
import type { ConsumerInfo } from '../types/api';
import { getConsumers } from '../api/client';

export function useConsumers(queueName: string | null) {
  const [consumers, setConsumers] = useState<ConsumerInfo[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!queueName) {
      setConsumers([]);
      return;
    }
    const controller = new AbortController();
    setLoading(true);
    getConsumers(queueName, controller.signal)
      .then(res => {
        setConsumers(res.consumers);
        setError(null);
      })
      .catch(err => {
        if (err instanceof DOMException && err.name === 'AbortError') return;
        setError(err instanceof Error ? err.message : 'Unknown error');
      })
      .finally(() => setLoading(false));
    return () => controller.abort();
  }, [queueName]);

  return { consumers, loading, error };
}
