import { useConsumers } from '../hooks/useConsumers';

interface Props {
  queueName: string;
}

export function ConsumerList({ queueName }: Props) {
  const { consumers, loading, error } = useConsumers(queueName);

  if (loading) {
    return <p className="text-sm text-gray-500 dark:text-gray-400">Loading consumers…</p>;
  }

  if (error) {
    return <p className="text-sm text-red-500">Error: {error}</p>;
  }

  if (consumers.length === 0) {
    return <p className="text-sm text-gray-500 dark:text-gray-400">No consumers attached</p>;
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="text-left text-xs text-gray-500 dark:text-gray-400 border-b border-gray-200 dark:border-gray-700">
            <th className="pb-2 font-medium">Consumer Tag</th>
            <th className="pb-2 font-medium">Host</th>
            <th className="pb-2 font-medium">Port</th>
            <th className="pb-2 font-medium">Prefetch</th>
            <th className="pb-2 font-medium">Ack</th>
          </tr>
        </thead>
        <tbody>
          {consumers.map(c => (
            <tr key={c.consumerTag} className="border-b border-gray-100 dark:border-gray-700/50">
              <td className="py-1.5 font-mono text-xs text-gray-700 dark:text-gray-300 truncate max-w-48">
                {c.consumerTag}
              </td>
              <td className="py-1.5 text-gray-600 dark:text-gray-400">{c.peerHost}</td>
              <td className="py-1.5 text-gray-600 dark:text-gray-400">{c.peerPort}</td>
              <td className="py-1.5 text-gray-600 dark:text-gray-400">{c.prefetchCount}</td>
              <td className="py-1.5">
                <span className={c.ackRequired
                  ? 'text-green-600 dark:text-green-400'
                  : 'text-gray-400 dark:text-gray-500'
                }>
                  {c.ackRequired ? '✓' : '✗'}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
