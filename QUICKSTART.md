# ⚡ Quick Start Guide

Get up and running with AI Voice Assistant in 5 minutes!

## Prerequisites

- Python 3.8+ installed
- Modern web browser (Chrome, Edge, Safari recommended)
- API key from OpenAI OR Anthropic

## Step 1: Clone or Download

```bash
git clone <repository-url>
cd AI-Voice-Assistant-Web
```

## Step 2: Install Dependencies

### Option A: Automated Setup (Recommended)

```bash
chmod +x setup.sh
./setup.sh
```

### Option B: Manual Setup

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create logs directory
mkdir logs
```

## Step 3: Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env file
nano .env  # or use your preferred editor
```

**Minimum required configuration:**

For OpenAI:
```bash
AI_PROVIDER=openai
OPENAI_API_KEY=sk-proj-your-key-here
```

For Anthropic:
```bash
AI_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

## Step 4: Run the Application

```bash
# Activate virtual environment if not already active
source venv/bin/activate

# Run the server
python app.py
```

You should see:
```
* Running on http://0.0.0.0:5000
```

## Step 5: Open in Browser

1. Open your browser
2. Navigate to: `http://localhost:5000`
3. Allow microphone permissions when prompted
4. Click the microphone button 🎤 and start talking!

## Alternative: Docker Setup

If you have Docker installed:

```bash
# Create .env file
cp .env.example .env
# Edit .env and add your API key

# Run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

## Troubleshooting

### "Port 5000 is already in use"

```bash
# Use a different port
PORT=8080 python app.py
# Then visit http://localhost:8080
```

### "API key not found"

Make sure you've added your API key to `.env`:
```bash
# Check if .env exists
ls -la .env

# View .env (without showing the key)
cat .env | grep API_KEY
```

### Microphone not working

1. Check browser permissions
2. Use HTTPS (required for some browsers)
3. Try a different browser (Chrome recommended)

## Next Steps

- 📖 Read the [README.md](README.md) for full documentation
- 🚀 See [DEPLOYMENT.md](DEPLOYMENT.md) for production deployment
- 📡 Check [API.md](API.md) for API documentation
- ⚙️ Customize settings in `.env` file

## Common Commands

```bash
# Start server
python app.py

# Run tests
pytest test_app.py -v

# Check logs
tail -f logs/app.log

# View health status
curl http://localhost:5000/health
```

## Getting Help

- Check the [README.md](README.md)
- Review [DEPLOYMENT.md](DEPLOYMENT.md)
- Open an issue on GitHub

---

**🎉 You're all set! Enjoy your AI Voice Assistant!**
