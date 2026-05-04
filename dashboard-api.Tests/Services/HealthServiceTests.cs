using DashboardApi.Services;
using Moq;

namespace DashboardApi.Tests.Services;

public class HealthServiceTests
{
    private readonly Mock<IRabbitMqManagementClient> _clientMock;
    private readonly HealthService _service;

    public HealthServiceTests()
    {
        _clientMock = new Mock<IRabbitMqManagementClient>();
        _service = new HealthService(_clientMock.Object);
    }

    [Fact]
    public async Task GetLivenessAsync_ReturnsHealthy()
    {
        var result = await _service.GetLivenessAsync();

        Assert.Equal("healthy", result.Status);
        Assert.Null(result.Reason);
    }

    [Fact]
    public async Task GetReadinessAsync_WhenRabbitMqReachable_ReturnsReady()
    {
        _clientMock.Setup(c => c.CheckConnectivityAsync(It.IsAny<CancellationToken>())).ReturnsAsync(true);

        var result = await _service.GetReadinessAsync();

        Assert.Equal("ready", result.Status);
        Assert.Null(result.Reason);
    }

    [Fact]
    public async Task GetReadinessAsync_WhenRabbitMqUnreachable_ReturnsNotReady()
    {
        _clientMock.Setup(c => c.CheckConnectivityAsync(It.IsAny<CancellationToken>())).ReturnsAsync(false);

        var result = await _service.GetReadinessAsync();

        Assert.Equal("not_ready", result.Status);
        Assert.Equal("RabbitMQ Management API is unreachable", result.Reason);
    }
}
