namespace DashboardApi.Models;

public class QueueInfo
{
    public string Name { get; set; } = string.Empty;
    public int MessagesReady { get; set; }
    public int MessagesUnacknowledged { get; set; }
    public int MessagesTotal => MessagesReady + MessagesUnacknowledged;
    public double PublishRate { get; set; }
    public double DeliverRate { get; set; }
    public int ConsumerCount { get; set; }
    public string State { get; set; } = "unknown";
}
