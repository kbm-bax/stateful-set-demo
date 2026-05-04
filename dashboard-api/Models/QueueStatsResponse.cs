namespace DashboardApi.Models;

public class QueueStatsResponse
{
    public DateTime FetchedAt { get; set; }
    public List<QueueInfo> Queues { get; set; } = new();
}
