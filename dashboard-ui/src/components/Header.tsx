import { DarkModeToggle } from './DarkModeToggle';
import { RefreshControl } from './RefreshControl';
import { StatusBadge } from './StatusBadge';

interface Props {
  dark: boolean;
  onDarkToggle: () => void;
  intervalMs: number;
  onIntervalChange: (ms: number) => void;
  paused: boolean;
  onPauseToggle: () => void;
  lastFetchedAt: Date | null;
  stale: boolean;
  backendStatus: string;
}

export function Header({
  dark, onDarkToggle,
  intervalMs, onIntervalChange,
  paused, onPauseToggle,
  lastFetchedAt, stale,
  backendStatus,
}: Props) {
  return (
    <header className="bg-white dark:bg-gray-800 shadow-sm border-b border-gray-200 dark:border-gray-700">
      <div className="max-w-7xl mx-auto px-4 py-3 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <h1 className="text-xl font-bold text-gray-900 dark:text-gray-100">
            Queue Health Dashboard
          </h1>
          <StatusBadge status={backendStatus} />
        </div>
        <div className="flex items-center gap-3">
          <RefreshControl
            intervalMs={intervalMs}
            onIntervalChange={onIntervalChange}
            paused={paused}
            onPauseToggle={onPauseToggle}
            lastFetchedAt={lastFetchedAt}
            stale={stale}
          />
          <DarkModeToggle dark={dark} onToggle={onDarkToggle} />
        </div>
      </div>
    </header>
  );
}
