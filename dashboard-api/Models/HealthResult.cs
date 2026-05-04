namespace DashboardApi.Models;

public class HealthResult
{
    public string Status { get; set; } = string.Empty;
    public string? Reason { get; set; }
}
