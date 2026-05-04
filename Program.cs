using RabbitMQ.Client;
using RabbitMQ.Client.Events;
using System;
using System.Text;
using System.Threading;
using System.Threading.Tasks;

namespace RabbitMQSubscriber;

/// <summary>
/// RabbitMQ Subscriber Application
/// 
/// Subscribes to a RabbitMQ queue using the pod name as the queue name.
/// The pod name is obtained from the HOSTNAME environment variable.
/// </summary>
public class Program
{
    public static async Task Main(string[] args)
    {
        try
        {
            var podName = GetEnvironmentVariable("HOSTNAME");
            var rabbitmqHost = GetEnvironmentVariable("RABBITMQ_HOST", "rabbitmq");
            var rabbitmqPort = int.Parse(GetEnvironmentVariable("RABBITMQ_PORT", "5672"));
            var rabbitmqUsername = GetEnvironmentVariable("RABBITMQ_USERNAME", "guest");
            var rabbitmqPassword = GetEnvironmentVariable("RABBITMQ_PASSWORD", "guest");

            Console.WriteLine($"Pod name (queue name): {podName}");
            Console.WriteLine($"RabbitMQ host: {rabbitmqHost}:{rabbitmqPort}");
            Console.WriteLine($"RabbitMQ user: {rabbitmqUsername}");

            var subscriber = new RabbitMQSubscriber(
                queueName: podName,
                host: rabbitmqHost,
                port: rabbitmqPort,
                username: rabbitmqUsername,
                password: rabbitmqPassword
            );

            // Handle graceful shutdown
            using var cts = new CancellationTokenSource();
            Console.CancelKeyPress += (s, e) =>
            {
                e.Cancel = true;
                Console.WriteLine("\nShutdown signal received");
                cts.Cancel();
            };

            await subscriber.ConnectAsync();
            await subscriber.DeclareQueueAsync();
            await subscriber.StartConsumingAsync(cts.Token);
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine($"Fatal error: {ex.Message}");
            Environment.Exit(1);
        }
    }

    private static string GetEnvironmentVariable(string key, string? defaultValue = null)
    {
        var value = Environment.GetEnvironmentVariable(key);
        if (string.IsNullOrEmpty(value))
        {
            if (defaultValue != null)
                return defaultValue;
            throw new InvalidOperationException($"Environment variable '{key}' is not set");
        }
        return value;
    }
}

/// <summary>
/// RabbitMQ Subscriber implementation
/// </summary>
public class RabbitMQSubscriber
{
    private readonly string _queueName;
    private readonly string _host;
    private readonly int _port;
    private readonly string _username;
    private readonly string _password;
    private IConnection? _connection;
    private IChannel? _channel;

    public RabbitMQSubscriber(string queueName, string host, int port, string username, string password)
    {
        _queueName = queueName;
        _host = host;
        _port = port;
        _username = username;
        _password = password;
    }

    /// <summary>
    /// Establish connection to RabbitMQ
    /// </summary>
    public async Task ConnectAsync()
    {
        try
        {
            var factory = new ConnectionFactory
            {
                HostName = _host,
                Port = _port,
                UserName = _username,
                Password = _password,
                RequestedHeartbeat = TimeSpan.FromSeconds(600),
                NetworkRecoveryInterval = TimeSpan.FromSeconds(10),
                AutomaticRecoveryEnabled = true
            };

            _connection = await factory.CreateConnectionAsync();
            _channel = await _connection.CreateChannelAsync();

            Console.WriteLine($"✓ Connected to RabbitMQ at {_host}:{_port}");
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine($"Failed to connect to RabbitMQ: {ex.Message}");
            throw;
        }
    }

    /// <summary>
    /// Declare the queue if it doesn't exist
    /// </summary>
    public async Task DeclareQueueAsync()
    {
        try
        {
            if (_channel == null)
                throw new InvalidOperationException("Channel is not connected");

            await _channel.QueueDeclareAsync(
                queue: _queueName,
                durable: true,
                exclusive: false,
                autoDelete: false
            );

            Console.WriteLine($"✓ Queue '{_queueName}' declared/verified");
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine($"Failed to declare queue: {ex.Message}");
            throw;
        }
    }

    /// <summary>
    /// Start consuming messages from the queue
    /// </summary>
    public async Task StartConsumingAsync(CancellationToken cancellationToken)
    {
        try
        {
            if (_channel == null)
                throw new InvalidOperationException("Channel is not connected");

            // Set quality of service
            await _channel.BasicQosAsync(prefetchSize: 0, prefetchCount: 1, global: false);

            var consumer = new AsyncEventingBasicConsumer(_channel);
            consumer.ReceivedAsync += async (model, ea) =>
            {
                try
                {
                    var body = ea.Body.ToArray();
                    var message = Encoding.UTF8.GetString(body);
                    Console.WriteLine($"Received message: {message}");

                    // Acknowledge the message
                    await _channel.BasicAckAsync(ea.DeliveryTag, multiple: false);
                }
                catch (Exception ex)
                {
                    Console.Error.WriteLine($"Error processing message: {ex.Message}");
                    // Acknowledge even on error to prevent infinite loops
                    await _channel.BasicAckAsync(ea.DeliveryTag, multiple: false);
                }
            };

            await _channel.BasicConsumeAsync(
                queue: _queueName,
                autoAck: false,
                consumer: consumer
            );

            Console.WriteLine($"✓ Started consuming from queue '{_queueName}'");
            Console.WriteLine("Waiting for messages... (Press CTRL+C to stop)");

            // Wait for cancellation
            try
            {
                await Task.Delay(Timeout.Infinite, cancellationToken);
            }
            catch (OperationCanceledException)
            {
                Console.WriteLine("Consumer cancelled");
            }
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine($"Error during message consumption: {ex.Message}");
            throw;
        }
    }

    /// <summary>
    /// Close the connection gracefully
    /// </summary>
    public void Dispose()
    {
        try
        {
            _channel?.Dispose();
            _connection?.Dispose();
            Console.WriteLine("Connection closed");
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine($"Error closing connection: {ex.Message}");
        }
    }
}
