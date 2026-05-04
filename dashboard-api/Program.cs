using DashboardApi.Configuration;
using DashboardApi.Middleware;
using DashboardApi.Models;
using DashboardApi.Services;

var builder = WebApplication.CreateBuilder(args);

// Configuration
builder.Services.Configure<RabbitMqOptions>(builder.Configuration.GetSection(RabbitMqOptions.SectionName));

// Services
builder.Services.AddHttpClient<IRabbitMqManagementClient, RabbitMqManagementClient>()
    .ConfigurePrimaryHttpMessageHandler(() => new HttpClientHandler
    {
        ServerCertificateCustomValidationCallback = HttpClientHandler.DangerousAcceptAnyServerCertificateValidator
    });
builder.Services.AddMemoryCache();
builder.Services.AddScoped<QueueStatsService>();
builder.Services.AddScoped<HealthService>();

// CORS for frontend development
builder.Services.AddCors(options =>
{
    options.AddDefaultPolicy(policy =>
    {
        policy.AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader();
    });
});

// OpenAPI / Swagger
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen(c =>
{
    c.SwaggerDoc("v1", new() { Title = "Dashboard API", Version = "v1", Description = "RabbitMQ Queue Health Monitoring API" });
});

var app = builder.Build();

app.UseMiddleware<ErrorHandlingMiddleware>();
app.UseCors();

app.UseDefaultFiles();
app.UseStaticFiles();

app.UseSwagger();
app.UseSwaggerUI(c => c.SwaggerEndpoint("/swagger/v1/swagger.json", "Dashboard API v1"));

// API Endpoints
app.MapGet("/api/queues", async (QueueStatsService service, CancellationToken ct) =>
{
    var result = await service.GetAllQueuesAsync(ct);
    return Results.Ok(result);
})
.WithName("GetQueues")
.WithTags("Queues")
.Produces<QueueStatsResponse>(200)
.Produces(503);

app.MapGet("/api/queues/{queueName}/consumers", async (string queueName, QueueStatsService service, CancellationToken ct) =>
{
    var result = await service.GetConsumersForQueueAsync(queueName, ct);
    return Results.Ok(result);
})
.WithName("GetConsumers")
.WithTags("Queues")
.Produces<ConsumerListResponse>(200)
.Produces(404)
.Produces(503);

app.MapGet("/healthz", async (HealthService service) =>
{
    var result = await service.GetLivenessAsync();
    return Results.Ok(result);
})
.WithName("Liveness")
.WithTags("Health")
.Produces<HealthResult>(200);

app.MapGet("/readyz", async (HealthService service, CancellationToken ct) =>
{
    var result = await service.GetReadinessAsync(ct);
    return result.Status == "ready" ? Results.Ok(result) : Results.Json(result, statusCode: 503);
})
.WithName("Readiness")
.WithTags("Health")
.Produces<HealthResult>(200)
.Produces<HealthResult>(503);

app.MapFallbackToFile("index.html");

app.Run();
