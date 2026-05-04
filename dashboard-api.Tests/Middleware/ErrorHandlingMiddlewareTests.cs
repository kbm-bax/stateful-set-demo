using System.Net;
using System.Text.Json;
using DashboardApi.Middleware;
using Microsoft.AspNetCore.Http;
using Microsoft.Extensions.Logging;
using Moq;

namespace DashboardApi.Tests.Middleware;

public class ErrorHandlingMiddlewareTests
{
    private readonly Mock<ILogger<ErrorHandlingMiddleware>> _loggerMock;

    public ErrorHandlingMiddlewareTests()
    {
        _loggerMock = new Mock<ILogger<ErrorHandlingMiddleware>>();
    }

    private (ErrorHandlingMiddleware middleware, DefaultHttpContext context) CreateMiddleware(RequestDelegate next)
    {
        var middleware = new ErrorHandlingMiddleware(next, _loggerMock.Object);
        var context = new DefaultHttpContext();
        context.Response.Body = new MemoryStream();
        return (middleware, context);
    }

    private static async Task<JsonElement> ReadResponseBody(HttpContext context)
    {
        context.Response.Body.Seek(0, SeekOrigin.Begin);
        using var reader = new StreamReader(context.Response.Body);
        var body = await reader.ReadToEndAsync();
        return JsonSerializer.Deserialize<JsonElement>(body);
    }

    [Fact]
    public async Task PassesThrough_WhenNoException()
    {
        var (middleware, context) = CreateMiddleware(_ => Task.CompletedTask);

        await middleware.InvokeAsync(context);

        Assert.Equal(200, context.Response.StatusCode);
    }

    [Fact]
    public async Task Returns404_ForKeyNotFoundException()
    {
        var (middleware, context) = CreateMiddleware(_ => throw new KeyNotFoundException("Queue 'x' not found"));

        await middleware.InvokeAsync(context);
        var body = await ReadResponseBody(context);

        Assert.Equal(404, context.Response.StatusCode);
        Assert.Equal("application/json", context.Response.ContentType);
        Assert.Equal("Queue 'x' not found", body.GetProperty("error").GetString());
    }

    [Fact]
    public async Task Returns503_ForHttpRequestException()
    {
        var (middleware, context) = CreateMiddleware(_ => throw new HttpRequestException("Connection refused"));

        await middleware.InvokeAsync(context);
        var body = await ReadResponseBody(context);

        Assert.Equal(503, context.Response.StatusCode);
        Assert.Equal("RabbitMQ Management API is unavailable", body.GetProperty("error").GetString());
    }

    [Fact]
    public async Task Returns503_ForTaskCanceledException_WhenNotClientCancellation()
    {
        var (middleware, context) = CreateMiddleware(_ => throw new TaskCanceledException("Timeout"));

        await middleware.InvokeAsync(context);
        var body = await ReadResponseBody(context);

        Assert.Equal(503, context.Response.StatusCode);
        Assert.Equal("RabbitMQ Management API request timed out", body.GetProperty("error").GetString());
    }

    [Fact]
    public async Task Returns500_ForUnhandledException()
    {
        var (middleware, context) = CreateMiddleware(_ => throw new InvalidOperationException("Something broke"));

        await middleware.InvokeAsync(context);
        var body = await ReadResponseBody(context);

        Assert.Equal(500, context.Response.StatusCode);
        Assert.Equal("An internal error occurred", body.GetProperty("error").GetString());
    }
}
