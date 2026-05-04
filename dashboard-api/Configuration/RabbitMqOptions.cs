namespace DashboardApi.Configuration;

public class RabbitMqOptions
{
    public const string SectionName = "RabbitMq";

    public string ManagementUrl { get; set; } = "http://localhost:15672";
    public string Username { get; set; } = "guest";
    public string Password { get; set; } = "guest";
}
