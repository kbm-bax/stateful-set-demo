using RabbitMQ.Client;
using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace RabbitMQSubscriber;

/// <summary>
/// RabbitMQ Publisher - Test utility to send messages to queues
/// 
/// Usage: dotnet run --project Publisher.cs -- <queue-name> <message>
/// Example: dotnet run --project Publisher.cs -- rabbitmq-subscriber-0 "Hello world"
/// </summary>
public class PublisherProgram
{
    public static async Task Main(string[] args)
    {
        try
        {
            if (args.Length < 2)
            {
                Console.WriteLine("Usage: dotnet run -- <queue-name> <message>");
                Console.WriteLine("Example: dotnet run -- rabbitmq-subscriber-0 \"Hello world\"");
                Console.WriteLine("\nEnvironment variables:");
                Console.WriteLine("  RABBITMQ_HOST (default: localhost)");
                Console.WriteLine("  RABBITMQ_PORT (default: 5672)");
                Console.WriteLine("  RABBITMQ_USERNAME (default: guest)");
                Console.WriteLine("  RABBITMQ_PASSWORD (default: guest)");
                return;
            }

            var queueName = args[0];
            var message = string.Join(" ", args.Skip(1));
            var host = Environment.GetEnvironmentVariable("RABBITMQ_HOST") ?? "localhost";
            var port = int.Parse(Environment.GetEnvironmentVariable("RABBITMQ_PORT") ?? "5672");
            var username = Environment.GetEnvironmentVariable("RABBITMQ_USERNAME") ?? "guest";
            var password = Environment.GetEnvironmentVariable("RABBITMQ_PASSWORD") ?? "guest";

            var publisher = new RabbitMQPublisher(host, port, username, password);
            await publisher.PublishMessageAsync(queueName, message);
            Console.WriteLine("✓ Message sent successfully!");
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine($"Error: {ex.Message}");
            Environment.Exit(1);
        }
    }
}

/// <summary>
/// RabbitMQ Publisher implementation
/// </summary>
public class RabbitMQPublisher
{
    private readonly string _host;
    private readonly int _port;
    private readonly string _username;
    private readonly string _password;

    public RabbitMQPublisher(string host, int port, string username, string password)
    {
        _host = host;
        _port = port;
        _username = username;
        _password = password;
    }

    /// <summary>
    /// Publish a message to a queue
    /// </summary>
    public async Task PublishMessageAsync(string queueName, string message)
    {
        try
        {
            var factory = new ConnectionFactory
            {
                HostName = _host,
                Port = _port,
                UserName = _username,
                Password = _password
            };

            using var connection = await factory.CreateConnectionAsync();
            using var channel = await connection.CreateChannelAsync();

            // Declare the queue to ensure it exists
            await channel.QueueDeclareAsync(
                queue: queueName,
                durable: true,
                exclusive: false,
                autoDelete: false
            );

            var body = Encoding.UTF8.GetBytes(message);

            // Publish the message
            await channel.BasicPublishAsync(
                exchange: string.Empty,
                routingKey: queueName,
                body: body
            );

            Console.WriteLine($"✓ Published to queue '{queueName}': {message}");
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine($"Failed to publish message: {ex.Message}");
            throw;
        }
    }
}
