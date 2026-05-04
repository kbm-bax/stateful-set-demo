using DashboardApi.Models;
using Microsoft.Extensions.Caching.Memory;

namespace DashboardApi.Services;

public class QueueStatsService
{
    private readonly IRabbitMqManagementClient _client;
    private readonly IMemoryCache _cache;
    private readonly TimeSpan _cacheTtl;

    private const string QueuesCacheKey = "queues_stats";

    public QueueStatsService(IRabbitMqManagementClient client, IMemoryCache cache, IConfiguration configuration)
    {
        _client = client;
        _cache = cache;
        var ttlSeconds = configuration.GetValue("Cache:TtlSeconds", 1);
        _cacheTtl = TimeSpan.FromSeconds(ttlSeconds);
    }

    public async Task<QueueStatsResponse> GetAllQueuesAsync(CancellationToken cancellationToken = default)
    {
        if (_cache.TryGetValue(QueuesCacheKey, out QueueStatsResponse? cached) && cached != null)
            return cached;

        var queues = await _client.GetQueuesAsync(cancellationToken);
        var response = new QueueStatsResponse
        {
            FetchedAt = DateTime.UtcNow,
            Queues = queues
        };

        _cache.Set(QueuesCacheKey, response, _cacheTtl);
        return response;
    }

    public async Task<ConsumerListResponse> GetConsumersForQueueAsync(string queueName, CancellationToken cancellationToken = default)
    {
        var consumers = await _client.GetConsumersAsync(queueName, cancellationToken);
        return new ConsumerListResponse
        {
            Queue = queueName,
            Consumers = consumers
        };
    }
}
