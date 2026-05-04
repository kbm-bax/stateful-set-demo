namespace DashboardApi.Models;

public class ConsumerInfo
{
    public string ConsumerTag { get; set; } = string.Empty;
    public string PeerHost { get; set; } = string.Empty;
    public int PeerPort { get; set; }
    public int PrefetchCount { get; set; }
    public bool AckRequired { get; set; }
}
