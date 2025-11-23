# 🎙️ AI Voice Assistant

A production-ready, browser-based voice assistant powered by Web Speech API and advanced AI models (OpenAI GPT or Anthropic Claude). Features real-time voice interaction, text chat, and a modern responsive interface.

## ✨ Features

- 🎤 **Voice Recognition** - Browser-based speech-to-text using Web Speech API
- 🔊 **Text-to-Speech** - Natural voice responses with customizable voices
- 🤖 **AI-Powered** - Supports OpenAI (GPT-4) and Anthropic (Claude) models
- 💬 **Real-time Chat** - WebSocket-based instant messaging
- 📱 **Responsive Design** - Works on desktop, tablet, and mobile devices
- 🔒 **Production Ready** - Security features, logging, error handling, and monitoring
- 🐳 **Docker Support** - Easy deployment with Docker and docker-compose
- 🌐 **CORS Configured** - Secure cross-origin resource sharing
- 📊 **Health Monitoring** - Built-in health check endpoints
- 🔄 **Session Management** - Maintains conversation context

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Modern web browser (Chrome, Firefox, Edge, Safari)
- OpenAI API key OR Anthropic API key

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd AI-Voice-Assistant-Web
   ```

2. **Run the setup script**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

3. **Configure environment variables**

   Edit the `.env` file and add your API key:
   ```bash
   # For OpenAI
   AI_PROVIDER=openai
   OPENAI_API_KEY=your_api_key_here
   OPENAI_MODEL=gpt-4o-mini

   # OR for Anthropic
   AI_PROVIDER=anthropic
   ANTHROPIC_API_KEY=your_api_key_here
   ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
   ```

4. **Activate virtual environment and run**
   ```bash
   source venv/bin/activate
   python app.py
   ```

5. **Open in browser**

   Navigate to `http://localhost:5000`

## 🐳 Docker Deployment

### Using Docker Compose (Recommended)

1. **Create `.env` file with your API keys**
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

2. **Start the service**
   ```bash
   docker-compose up -d
   ```

3. **Check logs**
   ```bash
   docker-compose logs -f
   ```

4. **Stop the service**
   ```bash
   docker-compose down
   ```

### Using Docker directly

```bash
# Build the image
docker build -t ai-voice-assistant .

# Run the container
docker run -d \
  -p 5000:5000 \
  -e OPENAI_API_KEY=your_key \
  -e AI_PROVIDER=openai \
  --name voice-assistant \
  ai-voice-assistant
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `AI_PROVIDER` | AI provider to use (`openai` or `anthropic`) | `openai` | Yes |
| `OPENAI_API_KEY` | OpenAI API key | - | If using OpenAI |
| `OPENAI_MODEL` | OpenAI model name | `gpt-4o-mini` | No |
| `ANTHROPIC_API_KEY` | Anthropic API key | - | If using Anthropic |
| `ANTHROPIC_MODEL` | Anthropic model name | `claude-3-5-sonnet-20241022` | No |
| `SECRET_KEY` | Flask secret key | Auto-generated | No |
| `HOST` | Server host | `0.0.0.0` | No |
| `PORT` | Server port | `5000` | No |
| `CORS_ORIGINS` | Allowed CORS origins | `*` | No |
| `LOG_LEVEL` | Logging level | `INFO` | No |
| `MAX_CONVERSATION_HISTORY` | Max messages to keep | `20` | No |

### Supported AI Models

**OpenAI:**
- `gpt-4o` - Most capable, best for complex tasks
- `gpt-4o-mini` - Fast and efficient (recommended)
- `gpt-4-turbo` - Advanced reasoning
- `gpt-3.5-turbo` - Legacy model

**Anthropic:**
- `claude-3-5-sonnet-20241022` - Latest and most capable (recommended)
- `claude-3-opus-20240229` - Most powerful
- `claude-3-sonnet-20240229` - Balanced performance
- `claude-3-haiku-20240307` - Fastest

## 📖 Usage

### Voice Interaction

1. Click the **microphone button** 🎤
2. Grant microphone permissions when prompted
3. Speak your question or command
4. Listen to the AI's voice response

### Text Chat

1. Type your message in the text input field
2. Press **Enter** or click **Send** 📤
3. View the response in the chat

### Controls

- **🎤 Microphone** - Start/stop voice input
- **📤 Send** - Send typed message
- **🔇 Stop** - Stop current voice output
- **🗑️ Clear** - Clear conversation history

## 🏗️ Architecture

```
┌─────────────────┐
│   Web Browser   │
│  ┌───────────┐  │
│  │ HTML/CSS  │  │
│  └─────┬─────┘  │
│  ┌─────▼─────┐  │
│  │ JavaScript│  │
│  │ (app.js)  │  │
│  └─────┬─────┘  │
│        │        │
│  ┌─────▼─────┐  │
│  │Web Speech │  │
│  │    API    │  │
│  └─────┬─────┘  │
└────────┼────────┘
         │ WebSocket
         │
┌────────▼────────┐
│  Flask Server   │
│  ┌───────────┐  │
│  │SocketIO   │  │
│  └─────┬─────┘  │
│  ┌─────▼─────┐  │
│  │  Session  │  │
│  │ Management│  │
│  └─────┬─────┘  │
│  ┌─────▼─────┐  │
│  │AI Provider│  │
│  └─────┬─────┘  │
└────────┼────────┘
         │ HTTPS
         │
┌────────▼────────┐
│   AI Services   │
│  ┌───────────┐  │
│  │  OpenAI   │  │
│  │     or    │  │
│  │ Anthropic │  │
│  └───────────┘  │
└─────────────────┘
```

## 🔒 Security Features

- **Secret Key Management** - Secure session handling
- **CORS Protection** - Configurable allowed origins
- **Rate Limiting** - Prevent abuse (configurable)
- **Input Validation** - Sanitize user inputs
- **Environment Variables** - Secure credential storage
- **Non-root Docker User** - Container security
- **HTTPS Ready** - Works behind reverse proxies

## 📊 Monitoring

### Health Check Endpoint

```bash
curl http://localhost:5000/health
```

Response:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.000Z",
  "ai_provider": "openai",
  "ai_available": true,
  "active_sessions": 5
}
```

### Logs

Logs are stored in the `logs/` directory:
- `logs/app.log` - Application logs
- Structured JSON logging for easy parsing
- Configurable log levels (DEBUG, INFO, WARNING, ERROR)

### Docker Logs

```bash
# View logs
docker-compose logs -f

# View last 100 lines
docker-compose logs --tail=100
```

## 🔧 Production Deployment

### Using Systemd (Linux)

1. **Copy files to production directory**
   ```bash
   sudo cp -r . /var/www/AI-Voice-Assistant-Web
   cd /var/www/AI-Voice-Assistant-Web
   ```

2. **Install dependencies**
   ```bash
   ./setup.sh
   ```

3. **Configure environment**
   ```bash
   sudo nano .env
   ```

4. **Install systemd service**
   ```bash
   sudo cp voice-assistant.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable voice-assistant
   sudo systemctl start voice-assistant
   ```

5. **Check status**
   ```bash
   sudo systemctl status voice-assistant
   ```

### Using Nginx (Reverse Proxy)

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:5000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 🧪 Browser Compatibility

| Browser | Speech Recognition | Speech Synthesis | Status |
|---------|-------------------|------------------|---------|
| Chrome | ✅ | ✅ | Fully Supported |
| Edge | ✅ | ✅ | Fully Supported |
| Safari | ✅ | ✅ | Fully Supported |
| Firefox | ❌ | ✅ | Partial Support |
| Opera | ✅ | ✅ | Fully Supported |

**Note:** Speech recognition requires HTTPS in production (except localhost)

## 🐛 Troubleshooting

### Microphone not working

- Ensure browser has microphone permissions
- Check if microphone is not used by another application
- Try HTTPS instead of HTTP (required by some browsers)

### WebSocket connection fails

- Check firewall settings
- Verify CORS_ORIGINS is configured correctly
- Ensure no proxy is blocking WebSocket connections

### AI responses are slow

- Check your internet connection
- Consider using a faster model (e.g., `gpt-4o-mini`)
- Verify API key has sufficient quota

### Docker container won't start

- Check logs: `docker-compose logs`
- Verify `.env` file exists and has valid API keys
- Ensure port 5000 is not already in use

## 📝 API Documentation

### WebSocket Events

**Client → Server:**
- `user_message` - Send user message
- `clear_history` - Clear conversation
- `ping` - Keep-alive ping

**Server → Client:**
- `connected` - Connection established
- `assistant_thinking` - AI is processing
- `assistant_response` - AI response ready
- `error` - Error occurred
- `history_cleared` - History cleared
- `pong` - Ping response

### HTTP Endpoints

- `GET /` - Main application
- `GET /health` - Health check
- `GET /api/config` - Get configuration

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- Web Speech API by W3C
- OpenAI for GPT models
- Anthropic for Claude models
- Flask and Socket.IO communities

## 📞 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing documentation
- Review troubleshooting section

## 🔮 Roadmap

- [ ] Multi-language support
- [ ] Voice customization options
- [ ] Conversation export
- [ ] User authentication
- [ ] Custom system prompts
- [ ] Voice activity detection
- [ ] Offline mode support
- [ ] Mobile app versions

---

**Made with ❤️ for seamless voice AI interactions**
