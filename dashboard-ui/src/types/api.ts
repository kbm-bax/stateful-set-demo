export interface QueueInfo {
  name: string;
  messagesReady: number;
  messagesUnacknowledged: number;
  messagesTotal: number;
  publishRate: number;
  deliverRate: number;
  consumerCount: number;
  state: string;
}

export interface QueueStatsResponse {
  fetchedAt: string;
  queues: QueueInfo[];
}

export interface ConsumerInfo {
  consumerTag: string;
  peerHost: string;
  peerPort: number;
  prefetchCount: number;
  ackRequired: boolean;
}

export interface ConsumerListResponse {
  queue: string;
  consumers: ConsumerInfo[];
}

export interface HealthResult {
  status: string;
  reason?: string;
}
