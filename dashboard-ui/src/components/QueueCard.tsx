import { useState } from 'react';
import type { QueueInfo } from '../types/api';
import type { RateHistory } from '../hooks/useQueues';
import { Sparkline } from './Sparkline';
import { ConsumerList } from './ConsumerList';

interface Props {
  queue: QueueInfo;
  rateHistory?: RateHistory;
}

function depthColor(total: number): string {
  if (total >= 1000) return 'border-red-500 dark:border-red-400';
  if (total >= 100) return 'border-amber-500 dark:border-amber-400';
  return 'border-green-500 dark:border-green-400';
}

function depthBg(total: number): string {
  if (total >= 1000) return 'bg-red-50 dark:bg-red-950';
  if (total >= 100) return 'bg-amber-50 dark:bg-amber-950';
  return 'bg-green-50 dark:bg-green-950';
}

function stateBadge(state: string) {
  const colors: Record<string, string> = {
    running: 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200',
    idle: 'bg-gray-100 text-gray-600 dark:bg-gray-700 dark:text-gray-300',
    flow: 'bg-amber-100 text-amber-800 dark:bg-amber-900 dark:text-amber-200',
  };
  return (
    <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${colors[state] || colors.idle}`}>
      {state}
    </span>
  );
}

export function QueueCard({ queue, rateHistory }: Props) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className={`rounded-lg border-l-4 ${depthColor(queue.messagesTotal)} bg-white dark:bg-gray-800 shadow-sm overflow-hidden`}>
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full text-left p-4 hover:bg-gray-50 dark:hover:bg-gray-750 transition-colors"
      >
        <div className="flex items-center justify-between mb-2">
          <h3 className="font-semibold text-gray-900 dark:text-gray-100 truncate">
            {queue.name}
          </h3>
          <div className="flex items-center gap-2">
            {stateBadge(queue.state)}
            <span className="text-xs text-gray-500 dark:text-gray-400">
              {expanded ? '▲' : '▼'}
            </span>
          </div>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-sm">
          <div className={`rounded p-2 ${depthBg(queue.messagesTotal)}`}>
            <div className="text-xs text-gray-500 dark:text-gray-400">Depth</div>
            <div className="font-mono font-bold text-gray-900 dark:text-gray-100">
              {queue.messagesTotal.toLocaleString()}
            </div>
            <div className="text-xs text-gray-400 dark:text-gray-500">
              {queue.messagesReady} ready / {queue.messagesUnacknowledged} unack
            </div>
          </div>

          <div className="rounded p-2 bg-gray-50 dark:bg-gray-750">
            <div className="text-xs text-gray-500 dark:text-gray-400">Publish</div>
            <div className="font-mono text-gray-900 dark:text-gray-100">
              {queue.publishRate.toFixed(1)}/s
            </div>
            {rateHistory && (
              <Sparkline data={rateHistory.publishRate} color="#3b82f6" />
            )}
          </div>

          <div className="rounded p-2 bg-gray-50 dark:bg-gray-750">
            <div className="text-xs text-gray-500 dark:text-gray-400">Deliver</div>
            <div className="font-mono text-gray-900 dark:text-gray-100">
              {queue.deliverRate.toFixed(1)}/s
            </div>
            {rateHistory && (
              <Sparkline data={rateHistory.deliverRate} color="#10b981" />
            )}
          </div>

          <div className="rounded p-2 bg-gray-50 dark:bg-gray-750">
            <div className="text-xs text-gray-500 dark:text-gray-400">Consumers</div>
            <div className="font-mono text-gray-900 dark:text-gray-100">
              {queue.consumerCount}
            </div>
          </div>
        </div>
      </button>

      {expanded && (
        <div className="border-t border-gray-200 dark:border-gray-700 p-4">
          <ConsumerList queueName={queue.name} />
        </div>
      )}
    </div>
  );
}
