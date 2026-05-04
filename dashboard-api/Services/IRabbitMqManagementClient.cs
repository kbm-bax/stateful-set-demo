using DashboardApi.Models;

namespace DashboardApi.Services;

public interface IRabbitMqManagementClient
{
    Task<List<QueueInfo>> GetQueuesAsync(CancellationToken cancellationToken = default);
    Task<List<ConsumerInfo>> GetConsumersAsync(string queueName, CancellationToken cancellationToken = default);
    Task<bool> CheckConnectivityAsync(CancellationToken cancellationToken = default);
}
