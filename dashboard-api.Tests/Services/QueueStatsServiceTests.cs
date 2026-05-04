using DashboardApi.Models;
using DashboardApi.Services;
using Microsoft.Extensions.Caching.Memory;
using Microsoft.Extensions.Configuration;
using Moq;

namespace DashboardApi.Tests.Services;

public class QueueStatsServiceTests
{
    private readonly Mock<IRabbitMqManagementClient> _clientMock;
    private readonly QueueStatsService _service;
    private readonly IMemoryCache _cache;

    public QueueStatsServiceTests()
    {
        _clientMock = new Mock<IRabbitMqManagementClient>();
        _cache = new MemoryCache(new MemoryCacheOptions());
        var config = new ConfigurationBuilder()
            .AddInMemoryCollection(new Dictionary<string, string?> { { "Cache:TtlSeconds", "1" } })
            .Build();
        _service = new QueueStatsService(_clientMock.Object, _cache, config);
    }

    [Fact]
    public async Task GetAllQueuesAsync_ReturnsQueuesFromClient()
    {
        var queues = new List<QueueInfo>
        {
            new() { Name = "queue-1", MessagesReady = 5, ConsumerCount = 2, State = "running" },
            new() { Name = "queue-2", MessagesReady = 0, ConsumerCount = 1, State = "running" }
        };
        _clientMock.Setup(c => c.GetQueuesAsync(It.IsAny<CancellationToken>())).ReturnsAsync(queues);

        var result = await _service.GetAllQueuesAsync();

        Assert.Equal(2, result.Queues.Count);
        Assert.Equal("queue-1", result.Queues[0].Name);
        Assert.Equal("queue-2", result.Queues[1].Name);
        Assert.True(result.FetchedAt <= DateTime.UtcNow);
    }

    [Fact]
    public async Task GetAllQueuesAsync_CachesResult()
    {
        var queues = new List<QueueInfo> { new() { Name = "q1" } };
        _clientMock.Setup(c => c.GetQueuesAsync(It.IsAny<CancellationToken>())).ReturnsAsync(queues);

        var first = await _service.GetAllQueuesAsync();
        var second = await _service.GetAllQueuesAsync();

        Assert.Same(first, second);
        _clientMock.Verify(c => c.GetQueuesAsync(It.IsAny<CancellationToken>()), Times.Once);
    }

    [Fact]
    public async Task GetConsumersForQueueAsync_ReturnsConsumers()
    {
        var consumers = new List<ConsumerInfo>
        {
            new() { ConsumerTag = "tag-1", PeerHost = "10.0.0.1", PeerPort = 5672, AckRequired = true }
        };
        _clientMock.Setup(c => c.GetConsumersAsync("my-queue", It.IsAny<CancellationToken>())).ReturnsAsync(consumers);

        var result = await _service.GetConsumersForQueueAsync("my-queue");

        Assert.Equal("my-queue", result.Queue);
        Assert.Single(result.Consumers);
        Assert.Equal("tag-1", result.Consumers[0].ConsumerTag);
    }

    [Fact]
    public async Task GetConsumersForQueueAsync_PropagatesKeyNotFoundException()
    {
        _clientMock.Setup(c => c.GetConsumersAsync("missing", It.IsAny<CancellationToken>()))
            .ThrowsAsync(new KeyNotFoundException("Queue 'missing' not found"));

        await Assert.ThrowsAsync<KeyNotFoundException>(() => _service.GetConsumersForQueueAsync("missing"));
    }

    [Fact]
    public async Task GetAllQueuesAsync_SetsCorrectFetchedAt()
    {
        var before = DateTime.UtcNow;
        _clientMock.Setup(c => c.GetQueuesAsync(It.IsAny<CancellationToken>())).ReturnsAsync(new List<QueueInfo>());

        var result = await _service.GetAllQueuesAsync();
        var after = DateTime.UtcNow;

        Assert.InRange(result.FetchedAt, before, after);
    }
}
