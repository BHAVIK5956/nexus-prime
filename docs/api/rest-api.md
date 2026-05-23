# REST API Reference

## Base URL
`http://localhost:8765`

## Endpoints

### POST /api/chat
Send a message to NEXUS PRIME.

Request:
```json
{
  "message": "Your message here"
}
```

Response:
```json
{
  "response": "NEXUS PRIME response",
  "success": true,
  "confidence": 0.85,
  "duration": 1.23
}
```

### GET /api/health
Health check endpoint.

Response:
```json
{
  "overall": "healthy",
  "checks": {
    "runtime": {"status": "healthy", "message": "Runtime is running"},
    "providers": {"status": "healthy", "message": "1 providers registered"}
  }
}
```

### GET /api/metrics
System metrics.

### GET /api/agents
Agent statistics.

### GET /api/tools
List available tools.

### GET /api/config
Current configuration.

## WebSocket
Connect to `ws://localhost:8766/ws` for real-time events.
