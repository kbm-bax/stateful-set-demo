interface Props {
  intervalMs: number;
  onIntervalChange: (ms: number) => void;
  paused: boolean;
  onPauseToggle: () => void;
  lastFetchedAt: Date | null;
  stale: boolean;
}

const INTERVALS = [
  { label: '1s', value: 1000 },
  { label: '5s', value: 5000 },
  { label: '10s', value: 10000 },
  { label: '30s', value: 30000 },
  { label: '60s', value: 60000 },
];

function timeAgo(date: Date): string {
  const seconds = Math.floor((Date.now() - date.getTime()) / 1000);
  if (seconds < 5) return 'just now';
  if (seconds < 60) return `${seconds}s ago`;
  return `${Math.floor(seconds / 60)}m ago`;
}

export function RefreshControl({ intervalMs, onIntervalChange, paused, onPauseToggle, lastFetchedAt, stale }: Props) {
  return (
    <div className="flex items-center gap-3 text-sm">
      {stale && (
        <span className="text-amber-500 dark:text-amber-400 font-medium">⚠ stale</span>
      )}
      {lastFetchedAt && (
        <span className="text-gray-500 dark:text-gray-400">
          {timeAgo(lastFetchedAt)}
        </span>
      )}
      <select
        value={intervalMs}
        onChange={e => onIntervalChange(Number(e.target.value))}
        className="rounded border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-700 dark:text-gray-200 px-2 py-1"
      >
        {INTERVALS.map(i => (
          <option key={i.value} value={i.value}>{i.label}</option>
        ))}
      </select>
      <button
        onClick={onPauseToggle}
        className="px-3 py-1 rounded border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-700 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-600 transition-colors"
      >
        {paused ? '▶ Resume' : '⏸ Pause'}
      </button>
    </div>
  );
}
