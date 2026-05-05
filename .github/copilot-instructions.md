# Copilot Instructions — stateful-set-demo

## Project Context
- This is a RabbitMQ StatefulSet demo with a queue health monitoring dashboard
- The project follows AI-DLC (AI-Driven Development Lifecycle) methodology

## Technology Stack
- Backend: C# / .NET 8 (Web API)
- Frontend: React / TypeScript / Vite
- Messaging: RabbitMQ
- Infrastructure: Kubernetes (microk8s), Helm, Docker
- Testing: xUnit (.NET), Vitest (frontend)

## Code Conventions
- Backend follows C# naming conventions (PascalCase for public members)
- Frontend follows TypeScript/React conventions (camelCase, PascalCase components)
- API endpoints follow RESTful patterns
- Configuration via environment variables and appsettings

## General Rules
- All artifacts must be traceable to approved user stories in `aidlc-docs/`
- AI-generated artifacts are subject to the same review and approval standards as human-generated artifacts
- Never hardcode secrets, credentials, or connection strings
- Use synthetic data in all examples and tests
