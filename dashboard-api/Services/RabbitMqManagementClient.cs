using System.Net;
using System.Net.Http.Headers;
using System.Text;
using System.Text.Json;
using DashboardApi.Configuration;
using DashboardApi.Models;
using Microsoft.Extensions.Options;

namespace DashboardApi.Services;

public class RabbitMqManagementClient : IRabbitMqManagementClient
{
    private readonly HttpClient _httpClient;
    private readonly ILogger<RabbitMqManagementClient> _logger;

    public RabbitMqManagementClient(HttpClient httpClient, IOptions<RabbitMqOptions> options, ILogger<RabbitMqManagementClient> logger)
    {
        _httpClient = httpClient;
        _logger = logger;

        var opts = options.Value;
        _httpClient.BaseAddress = new Uri(opts.ManagementUrl.TrimEnd('/') + "/");
        var credentials = Convert.ToBase64String(Encoding.ASCII.GetBytes($"{opts.Username}:{opts.Password}"));
        _httpClient.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Basic", credentials);
        _httpClient.Timeout = TimeSpan.FromSeconds(5);
    }

    public async Task<List<QueueInfo>> GetQueuesAsync(CancellationToken cancellationToken = default)
    {
        var response = await _httpClient.GetAsync("api/queues", cancellationToken);
        response.EnsureSuccessStatusCode();

        var json = await response.Content.ReadAsStringAsync(cancellationToken);
        var queues = JsonSerializer.Deserialize<List<JsonElement>>(json) ?? new();

        return queues.Select(MapToQueueInfo).ToList();
    }

    public async Task<List<ConsumerInfo>> GetConsumersAsync(string queueName, CancellationToken cancellationToken = default)
    {
        var encodedName = Uri.EscapeDataString(queueName);
        var response = await _httpClient.GetAsync($"api/queues/%2F/{encodedName}", cancellationToken);

        if (response.StatusCode == HttpStatusCode.NotFound)
            throw new KeyNotFoundException($"Queue '{queueName}' not found");

        response.EnsureSuccessStatusCode();

        var json = await response.Content.ReadAsStringAsync(cancellationToken);
        var queueDetail = JsonSerializer.Deserialize<JsonElement>(json);

        var consumers = new List<ConsumerInfo>();
        if (queueDetail.TryGetProperty("consumer_details", out var consumerDetails))
        {
            foreach (var c in consumerDetails.EnumerateArray())
            {
                consumers.Add(MapToConsumerInfo(c));
            }
        }

        return consumers;
    }

    public async Task<bool> CheckConnectivityAsync(CancellationToken cancellationToken = default)
    {
        try
        {
            using var cts = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
            cts.CancelAfter(TimeSpan.FromSeconds(3));
            var response = await _httpClient.GetAsync("api/overview", cts.Token);
            return response.IsSuccessStatusCode;
        }
        catch (Exception ex)
        {
            _logger.LogWarning(ex, "RabbitMQ Management API connectivity check failed");
            return false;
        }
    }

    private static QueueInfo MapToQueueInfo(JsonElement element)
    {
        var info = new QueueInfo
        {
            Name = element.GetProperty("name").GetString() ?? string.Empty,
            MessagesReady = GetIntOrDefault(element, "messages_ready"),
            MessagesUnacknowledged = GetIntOrDefault(element, "messages_unacknowledged"),
            ConsumerCount = GetIntOrDefault(element, "consumers"),
            State = element.TryGetProperty("state", out var state) ? state.GetString() ?? "unknown" : "unknown"
        };

        if (element.TryGetProperty("message_stats", out var stats))
        {
            if (stats.TryGetProperty("publish_details", out var publishDetails) &&
                publishDetails.TryGetProperty("rate", out var publishRate))
            {
                info.PublishRate = publishRate.GetDouble();
            }

            if (stats.TryGetProperty("deliver_get_details", out var deliverDetails) &&
                deliverDetails.TryGetProperty("rate", out var deliverRate))
            {
                info.DeliverRate = deliverRate.GetDouble();
            }
        }

        return info;
    }

    private static ConsumerInfo MapToConsumerInfo(JsonElement element)
    {
        var info = new ConsumerInfo
        {
            ConsumerTag = element.TryGetProperty("consumer_tag", out var tag) ? tag.GetString() ?? string.Empty : string.Empty,
            PrefetchCount = GetIntOrDefault(element, "prefetch_count"),
            AckRequired = element.TryGetProperty("ack_required", out var ack) && ack.GetBoolean()
        };

        if (element.TryGetProperty("channel_details", out var channel))
        {
            info.PeerHost = channel.TryGetProperty("peer_host", out var host) ? host.GetString() ?? string.Empty : string.Empty;
            info.PeerPort = GetIntOrDefault(channel, "peer_port");
        }

        return info;
    }

    private static int GetIntOrDefault(JsonElement element, string property)
    {
        if (element.TryGetProperty(property, out var prop) && prop.ValueKind == JsonValueKind.Number)
            return prop.GetInt32();
        return 0;
    }
}
