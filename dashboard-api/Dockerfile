# Stage 1: Build React frontend
FROM node:20-alpine AS frontend
WORKDIR /app
COPY dashboard-ui/package.json dashboard-ui/package-lock.json ./
RUN npm ci
COPY dashboard-ui/ ./
RUN npm run build

# Stage 2: Build .NET API
FROM mcr.microsoft.com/dotnet/sdk:8.0 AS backend
WORKDIR /src
COPY dashboard-api/dashboard-api.csproj ./
RUN dotnet restore
COPY dashboard-api/ ./
RUN dotnet publish -c Release -o /app/publish

# Stage 3: Runtime — serve both from Kestrel
FROM mcr.microsoft.com/dotnet/aspnet:8.0
WORKDIR /app
COPY --from=backend /app/publish .
COPY --from=frontend /app/dist ./wwwroot/
ENV ASPNETCORE_URLS=http://+:5000
EXPOSE 5000
ENTRYPOINT ["dotnet", "dashboard-api.dll"]
