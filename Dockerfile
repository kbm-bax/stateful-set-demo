# Build stage
FROM mcr.microsoft.com/dotnet/sdk:8.0 AS builder

WORKDIR /src

# Copy project file
COPY RabbitMQSubscriber.csproj .

# Restore dependencies
RUN dotnet restore

# Copy source code
COPY Program.cs .

# Build the application
RUN dotnet publish -c Release -o /app/publish

# Runtime stage
FROM mcr.microsoft.com/dotnet/runtime:8.0

WORKDIR /app

# Copy published application
COPY --from=builder /app/publish .

# Run the subscriber
ENTRYPOINT ["dotnet", "RabbitMQSubscriber.dll"]
