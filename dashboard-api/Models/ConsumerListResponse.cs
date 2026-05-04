namespace DashboardApi.Models;

public class ConsumerListResponse
{
    public string Queue { get; set; } = string.Empty;
    public List<ConsumerInfo> Consumers { get; set; } = new();
}
