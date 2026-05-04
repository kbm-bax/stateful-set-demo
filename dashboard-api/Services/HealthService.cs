using DashboardApi.Models;

namespace DashboardApi.Services;

public class HealthService
{
    private readonly IRabbitMqManagementClient _client;

    public HealthService(IRabbitMqManagementClient client)
    {
        _client = client;
    }

    public Task<HealthResult> GetLivenessAsync()
    {
        return Task.FromResult(new HealthResult { Status = "healthy" });
    }

    public async Task<HealthResult> GetReadinessAsync(CancellationToken cancellationToken = default)
    {
        var isReachable = await _client.CheckConnectivityAsync(cancellationToken);
        return isReachable
            ? new HealthResult { Status = "ready" }
            : new HealthResult { Status = "not_ready", Reason = "RabbitMQ Management API is unreachable" };
    }
}
