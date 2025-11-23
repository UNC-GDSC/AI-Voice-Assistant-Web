# 📡 API Documentation

Complete API documentation for the AI Voice Assistant.

## Table of Contents

1. [HTTP Endpoints](#http-endpoints)
2. [WebSocket Events](#websocket-events)
3. [Authentication](#authentication)
4. [Rate Limiting](#rate-limiting)
5. [Error Handling](#error-handling)
6. [Examples](#examples)

---

## HTTP Endpoints

### GET /

Main application page.

**Response:**
- **Content-Type:** `text/html`
- **Status Code:** `200 OK`

**Example:**
```bash
curl http://localhost:5000/
```

---

### GET /health

Health check endpoint for monitoring and load balancers.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.000Z",
  "ai_provider": "openai",
  "ai_available": true,
  "active_sessions": 5,
  "config": {
    "env": "production",
    "debug": false,
    "ai_provider": "openai",
    "ai_model": "gpt-4o-mini",
    "max_conversation_history": 20,
    "rate_limiting_enabled": true,
    "security_headers_enabled": true,
    "metrics_enabled": true
  }
}
```

**Status Codes:**
- `200 OK` - Service is healthy
- `503 Service Unavailable` - Service is unhealthy

**Example:**
```bash
curl http://localhost:5000/health
```

---

### GET /api/config

Get client configuration.

**Response:**
```json
{
  "ai_provider": "openai",
  "model": "gpt-4o-mini",
  "max_history": 20
}
```

**Status Codes:**
- `200 OK` - Success

**Example:**
```bash
curl http://localhost:5000/api/config
```

---

### GET /metrics

Prometheus-compatible metrics endpoint.

**Response:**
- **Content-Type:** `text/plain`
- **Format:** Prometheus metrics format

**Example Response:**
```
# HELP app_uptime_seconds Application uptime in seconds
# TYPE app_uptime_seconds gauge
app_uptime_seconds 3600.5

# HELP app_total_requests Total number of HTTP requests
# TYPE app_total_requests counter
app_total_requests 1234

# HELP app_active_connections Active WebSocket connections
# TYPE app_active_connections gauge
app_active_connections 42
```

**Status Codes:**
- `200 OK` - Success
- `404 Not Found` - Metrics disabled

**Example:**
```bash
curl http://localhost:5000/metrics
```

---

### GET /api/stats

Get detailed application statistics.

**Response:**
```json
{
  "uptime_seconds": 3600.5,
  "timestamp": "2024-01-15T10:30:00.000Z",
  "total_requests": 1234,
  "total_errors": 12,
  "error_rate": 0.0097,
  "requests_per_second": 0.34,
  "active_connections": 42,
  "total_connections": 156,
  "total_messages_sent": 3456,
  "total_messages_received": 3450,
  "ai_requests": 1728,
  "ai_errors": 5,
  "ai_error_rate": 0.0029,
  "ai_avg_response_time": 1.234,
  "top_endpoints": {
    "/": 800,
    "/health": 234,
    "/api/config": 100
  },
  "system": {
    "cpu_usage_percent": 25.4,
    "memory_usage_percent": 45.2,
    "memory_available_mb": 2048.5,
    "disk_usage_percent": 67.8,
    "disk_free_gb": 25.3
  }
}
```

**Status Codes:**
- `200 OK` - Success

**Example:**
```bash
curl http://localhost:5000/api/stats | jq
```

---

## WebSocket Events

The application uses Socket.IO for real-time communication.

### Connection

Establish WebSocket connection.

**Client → Server:**
```javascript
const socket = io('http://localhost:5000');
```

**Server → Client:**
```javascript
{
  "session_id": "abc123...",
  "status": "connected"
}
```

**Event:** `connected`

---

### User Message

Send a message from user to assistant.

**Client → Server:**
```javascript
socket.emit('user_message', {
  message: "Hello, how are you?"
});
```

**Payload:**
```json
{
  "message": "Hello, how are you?"
}
```

**Server → Client (Thinking):**
```javascript
{
  "status": "processing"
}
```

**Event:** `assistant_thinking`

**Server → Client (Response):**
```javascript
{
  "message": "I'm doing well, thank you for asking! How can I help you today?",
  "timestamp": "2024-01-15T10:30:00.000Z"
}
```

**Event:** `assistant_response`

---

### Clear History

Clear conversation history.

**Client → Server:**
```javascript
socket.emit('clear_history');
```

**Server → Client:**
```javascript
{
  "status": "success"
}
```

**Event:** `history_cleared`

---

### Ping/Pong

Keep-alive mechanism.

**Client → Server:**
```javascript
socket.emit('ping');
```

**Server → Client:**
```javascript
{
  "timestamp": "2024-01-15T10:30:00.000Z"
}
```

**Event:** `pong`

---

### Error Events

**Server → Client:**
```javascript
{
  "message": "Error description"
}
```

**Event:** `error`

**Common Error Messages:**
- `"Session not found"` - Invalid or expired session
- `"Empty message received"` - Message payload is empty
- `"AI provider not available"` - AI service is down
- `"Failed to process message. Please try again."` - General error

---

## Authentication

Currently, the application does not require authentication for the web interface. For API access, you can implement API key authentication:

**Request Header:**
```
X-API-Key: your_api_key_here
```

---

## Rate Limiting

Rate limiting is enabled by default to prevent abuse.

**Default Limits:**
- General endpoints: 10 requests/second
- API endpoints: 30 requests/second
- WebSocket messages: 100 messages/minute per session

**Rate Limit Headers:**
```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1705315800
```

**Response when rate limited:**
```json
{
  "error": "Rate limit exceeded",
  "message": "Too many requests. Please try again later."
}
```

**Status Code:** `429 Too Many Requests`

---

## Error Handling

### HTTP Error Responses

**404 Not Found:**
```json
{
  "error": "Not found"
}
```

**500 Internal Server Error:**
```json
{
  "error": "Internal server error"
}
```

**429 Too Many Requests:**
```json
{
  "error": "Rate limit exceeded",
  "message": "Too many requests. Please try again later."
}
```

### WebSocket Error Events

Errors are sent via the `error` event:
```javascript
socket.on('error', (data) => {
  console.error('Error:', data.message);
});
```

---

## Examples

### JavaScript/Node.js Example

```javascript
const io = require('socket.io-client');

// Connect to server
const socket = io('http://localhost:5000');

// Handle connection
socket.on('connect', () => {
  console.log('Connected to server');
});

socket.on('connected', (data) => {
  console.log('Session ID:', data.session_id);

  // Send a message
  socket.emit('user_message', {
    message: 'Hello, assistant!'
  });
});

// Handle thinking indicator
socket.on('assistant_thinking', () => {
  console.log('Assistant is thinking...');
});

// Handle response
socket.on('assistant_response', (data) => {
  console.log('Assistant:', data.message);
  console.log('Timestamp:', data.timestamp);
});

// Handle errors
socket.on('error', (data) => {
  console.error('Error:', data.message);
});

// Handle disconnection
socket.on('disconnect', () => {
  console.log('Disconnected from server');
});
```

### Python Example

```python
import socketio
import time

# Create Socket.IO client
sio = socketio.Client()

@sio.on('connect')
def on_connect():
    print('Connected to server')

@sio.on('connected')
def on_connected(data):
    print(f"Session ID: {data['session_id']}")

    # Send a message
    sio.emit('user_message', {'message': 'Hello, assistant!'})

@sio.on('assistant_thinking')
def on_thinking(data):
    print('Assistant is thinking...')

@sio.on('assistant_response')
def on_response(data):
    print(f"Assistant: {data['message']}")
    print(f"Timestamp: {data['timestamp']}")

@sio.on('error')
def on_error(data):
    print(f"Error: {data['message']}")

@sio.on('disconnect')
def on_disconnect():
    print('Disconnected from server')

# Connect
sio.connect('http://localhost:5000')

# Wait for events
time.sleep(5)

# Disconnect
sio.disconnect()
```

### cURL Examples

**Health Check:**
```bash
curl -X GET http://localhost:5000/health
```

**Get Configuration:**
```bash
curl -X GET http://localhost:5000/api/config
```

**Get Metrics:**
```bash
curl -X GET http://localhost:5000/metrics
```

**Get Statistics:**
```bash
curl -X GET http://localhost:5000/api/stats | jq
```

### Browser JavaScript Example

```html
<!DOCTYPE html>
<html>
<head>
    <script src="https://cdn.socket.io/4.6.0/socket.io.min.js"></script>
</head>
<body>
    <script>
        // Connect to server
        const socket = io('http://localhost:5000');

        // Handle connection
        socket.on('connected', (data) => {
            console.log('Connected with session:', data.session_id);

            // Send message
            socket.emit('user_message', {
                message: 'Hello from browser!'
            });
        });

        // Handle response
        socket.on('assistant_response', (data) => {
            console.log('Response:', data.message);
        });

        // Handle errors
        socket.on('error', (data) => {
            console.error('Error:', data.message);
        });
    </script>
</body>
</html>
```

---

## Response Times

Typical response times:

| Endpoint | Average Response Time |
|----------|----------------------|
| `/health` | < 10ms |
| `/api/config` | < 10ms |
| `/metrics` | < 50ms |
| `/api/stats` | < 100ms |
| WebSocket message | 500ms - 3s (depends on AI provider) |

---

## Security Headers

All HTTP responses include security headers:

```
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Strict-Transport-Security: max-age=31536000; includeSubDomains
Content-Security-Policy: default-src 'self' ...
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: microphone=(self), geolocation=(), camera=()
```

---

## CORS Configuration

CORS is configured via the `CORS_ORIGINS` environment variable:

```bash
# Allow all origins (development only)
CORS_ORIGINS=*

# Allow specific origins
CORS_ORIGINS=https://example.com,https://app.example.com
```

---

For more information, see:
- [README.md](README.md) - General documentation
- [DEPLOYMENT.md](DEPLOYMENT.md) - Deployment guide
