import { useState, useEffect } from 'react';
import { useDarkMode } from './hooks/useDarkMode';
import { useQueues } from './hooks/useQueues';
import { getReadiness } from './api/client';
import { Header } from './components/Header';
import { QueueCard } from './components/QueueCard';

function App() {
  const { dark, toggle } = useDarkMode();
  const [intervalMs, setIntervalMs] = useState(5000);
  const [paused, setPaused] = useState(false);
  const [backendStatus, setBackendStatus] = useState('unknown');

  const { data, rateHistory, error, loading, stale, lastFetchedAt } = useQueues(intervalMs, paused);

  useEffect(() => {
    const controller = new AbortController();
    getReadiness(controller.signal)
      .then(r => setBackendStatus(r.status))
      .catch(() => setBackendStatus('unreachable'));
    const id = setInterval(() => {
      getReadiness()
        .then(r => setBackendStatus(r.status))
        .catch(() => setBackendStatus('unreachable'));
    }, 15000);
    return () => { clearInterval(id); controller.abort(); };
  }, []);

  return (
    <div className="min-h-screen bg-gray-100 dark:bg-gray-900 transition-colors">
      <Header
        dark={dark}
        onDarkToggle={toggle}
        intervalMs={intervalMs}
        onIntervalChange={setIntervalMs}
        paused={paused}
        onPauseToggle={() => setPaused(p => !p)}
        lastFetchedAt={lastFetchedAt}
        stale={stale}
        backendStatus={backendStatus}
      />

      <main className="max-w-7xl mx-auto px-4 py-6">
        {loading && !data && (
          <p className="text-center text-gray-500 dark:text-gray-400">Loading queues…</p>
        )}

        {error && (
          <div className="mb-4 p-3 rounded-lg bg-red-50 dark:bg-red-950 text-red-700 dark:text-red-300 text-sm">
            {error}
          </div>
        )}

        {data && data.queues.length === 0 && (
          <p className="text-center text-gray-500 dark:text-gray-400">No queues found</p>
        )}

        <div className="grid gap-4">
          {data?.queues.map(q => (
            <QueueCard
              key={q.name}
              queue={q}
              rateHistory={rateHistory[q.name]}
            />
          ))}
        </div>
      </main>
    </div>
  );
}

export default App;
