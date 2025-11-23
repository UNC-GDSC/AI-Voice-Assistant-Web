/**
 * AI Voice Assistant - Client Application
 * Handles Web Speech API integration and WebSocket communication
 */

class VoiceAssistant {
    constructor() {
        // DOM Elements
        this.messagesContainer = document.getElementById('messages');
        this.micBtn = document.getElementById('micBtn');
        this.sendBtn = document.getElementById('sendBtn');
        this.clearBtn = document.getElementById('clearBtn');
        this.stopSpeakBtn = document.getElementById('stopSpeakBtn');
        this.textInput = document.getElementById('textInput');
        this.statusDot = document.getElementById('statusDot');
        this.statusText = document.getElementById('statusText');
        this.thinkingIndicator = document.getElementById('thinking');
        this.notification = document.getElementById('notification');
        this.notificationIcon = document.getElementById('notificationIcon');
        this.notificationText = document.getElementById('notificationText');

        // Speech API
        this.recognition = null;
        this.synthesis = window.speechSynthesis;
        this.isListening = false;
        this.isSpeaking = false;

        // WebSocket
        this.socket = null;
        this.connected = false;

        // Initialize
        this.init();
    }

    init() {
        this.checkBrowserSupport();
        this.initializeSpeechRecognition();
        this.initializeWebSocket();
        this.attachEventListeners();
        this.loadConfig();
    }

    checkBrowserSupport() {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        const hasSpeechRecognition = !!SpeechRecognition;
        const hasSpeechSynthesis = 'speechSynthesis' in window;

        const supportText = hasSpeechRecognition && hasSpeechSynthesis
            ? '✅ Full Support'
            : hasSpeechRecognition
                ? '⚠️ Partial (No Synthesis)'
                : hasSpeechSynthesis
                    ? '⚠️ Partial (No Recognition)'
                    : '❌ Not Supported';

        document.getElementById('browserSupport').textContent = supportText;

        if (!hasSpeechRecognition) {
            this.showNotification('Speech recognition not supported in this browser', 'error');
            this.micBtn.disabled = true;
        }
    }

    initializeSpeechRecognition() {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

        if (!SpeechRecognition) {
            console.error('Speech Recognition not supported');
            return;
        }

        this.recognition = new SpeechRecognition();
        this.recognition.continuous = false;
        this.recognition.interimResults = false;
        this.recognition.lang = 'en-US';
        this.recognition.maxAlternatives = 1;

        this.recognition.onstart = () => {
            this.isListening = true;
            this.micBtn.classList.add('recording');
            this.showNotification('Listening... Speak now', 'info');
        };

        this.recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            console.log('Speech recognized:', transcript);
            this.textInput.value = transcript;
            this.sendMessage(transcript);
        };

        this.recognition.onerror = (event) => {
            console.error('Speech recognition error:', event.error);
            this.isListening = false;
            this.micBtn.classList.remove('recording');

            let errorMessage = 'Speech recognition error';
            switch (event.error) {
                case 'no-speech':
                    errorMessage = 'No speech detected. Please try again.';
                    break;
                case 'audio-capture':
                    errorMessage = 'No microphone found. Please check your device.';
                    break;
                case 'not-allowed':
                    errorMessage = 'Microphone permission denied. Please allow access.';
                    break;
                default:
                    errorMessage = `Speech error: ${event.error}`;
            }

            this.showNotification(errorMessage, 'error');
        };

        this.recognition.onend = () => {
            this.isListening = false;
            this.micBtn.classList.remove('recording');
        };
    }

    initializeWebSocket() {
        this.socket = io({
            reconnection: true,
            reconnectionDelay: 1000,
            reconnectionAttempts: 5
        });

        this.socket.on('connect', () => {
            console.log('WebSocket connected');
            this.connected = true;
            this.updateStatus('connected', 'Connected');
            this.showNotification('Connected to server', 'success');
        });

        this.socket.on('connected', (data) => {
            console.log('Session established:', data.session_id);
        });

        this.socket.on('disconnect', () => {
            console.log('WebSocket disconnected');
            this.connected = false;
            this.updateStatus('disconnected', 'Disconnected');
            this.showNotification('Disconnected from server', 'error');
        });

        this.socket.on('assistant_thinking', () => {
            this.showThinking(true);
        });

        this.socket.on('assistant_response', (data) => {
            this.showThinking(false);
            this.addMessage('assistant', data.message);
            this.speak(data.message);
        });

        this.socket.on('error', (data) => {
            this.showThinking(false);
            this.showNotification(data.message || 'An error occurred', 'error');
        });

        this.socket.on('history_cleared', () => {
            this.messagesContainer.innerHTML = '';
            this.addMessage('assistant', 'Conversation cleared. How can I help you?');
            this.showNotification('Conversation cleared', 'success');
        });

        this.socket.on('pong', (data) => {
            console.log('Pong received:', data.timestamp);
        });

        // Connection error handling
        this.socket.on('connect_error', (error) => {
            console.error('Connection error:', error);
            this.updateStatus('disconnected', 'Connection Error');
            this.showNotification('Failed to connect to server', 'error');
        });

        // Start ping interval for keep-alive
        setInterval(() => {
            if (this.connected) {
                this.socket.emit('ping');
            }
        }, 30000); // Every 30 seconds
    }

    attachEventListeners() {
        // Microphone button
        this.micBtn.addEventListener('click', () => {
            if (!this.connected) {
                this.showNotification('Not connected to server', 'error');
                return;
            }

            if (this.isListening) {
                this.recognition.stop();
            } else {
                // Stop any ongoing speech
                if (this.isSpeaking) {
                    this.synthesis.cancel();
                }
                this.recognition.start();
            }
        });

        // Send button
        this.sendBtn.addEventListener('click', () => {
            const message = this.textInput.value.trim();
            if (message) {
                this.sendMessage(message);
                this.textInput.value = '';
            }
        });

        // Enter key to send
        this.textInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                const message = this.textInput.value.trim();
                if (message) {
                    this.sendMessage(message);
                    this.textInput.value = '';
                }
            }
        });

        // Clear button
        this.clearBtn.addEventListener('click', () => {
            if (confirm('Clear conversation history?')) {
                this.socket.emit('clear_history');
            }
        });

        // Stop speaking button
        this.stopSpeakBtn.addEventListener('click', () => {
            this.synthesis.cancel();
            this.isSpeaking = false;
            this.stopSpeakBtn.style.display = 'none';
        });

        // Handle speech synthesis events
        window.addEventListener('beforeunload', () => {
            if (this.synthesis.speaking) {
                this.synthesis.cancel();
            }
        });
    }

    async loadConfig() {
        try {
            const response = await fetch('/api/config');
            const config = await response.json();

            document.getElementById('aiProvider').textContent =
                config.ai_provider.charAt(0).toUpperCase() + config.ai_provider.slice(1);
            document.getElementById('aiModel').textContent = config.model || 'N/A';
        } catch (error) {
            console.error('Failed to load config:', error);
        }
    }

    sendMessage(message) {
        if (!this.connected) {
            this.showNotification('Not connected to server', 'error');
            return;
        }

        if (!message.trim()) {
            return;
        }

        // Add user message to UI
        this.addMessage('user', message);

        // Stop any ongoing speech
        if (this.isSpeaking) {
            this.synthesis.cancel();
        }

        // Send to server
        this.socket.emit('user_message', { message: message });
    }

    addMessage(role, content) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;

        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        avatar.textContent = role === 'user' ? '👤' : '🤖';

        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.textContent = content;

        const timeDiv = document.createElement('div');
        timeDiv.className = 'message-time';
        timeDiv.textContent = new Date().toLocaleTimeString();

        contentDiv.appendChild(timeDiv);
        messageDiv.appendChild(avatar);
        messageDiv.appendChild(contentDiv);

        this.messagesContainer.appendChild(messageDiv);
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
    }

    speak(text) {
        if (!('speechSynthesis' in window)) {
            console.warn('Speech synthesis not supported');
            return;
        }

        // Cancel any ongoing speech
        this.synthesis.cancel();

        const utterance = new SpeechSynthesisUtterance(text);
        utterance.lang = 'en-US';
        utterance.rate = 1.0;
        utterance.pitch = 1.0;
        utterance.volume = 1.0;

        // Get available voices
        const voices = this.synthesis.getVoices();
        const preferredVoice = voices.find(voice =>
            voice.lang.startsWith('en') && voice.name.includes('Female')
        ) || voices.find(voice => voice.lang.startsWith('en'));

        if (preferredVoice) {
            utterance.voice = preferredVoice;
        }

        utterance.onstart = () => {
            this.isSpeaking = true;
            this.stopSpeakBtn.style.display = 'flex';
        };

        utterance.onend = () => {
            this.isSpeaking = false;
            this.stopSpeakBtn.style.display = 'none';
        };

        utterance.onerror = (event) => {
            console.error('Speech synthesis error:', event);
            this.isSpeaking = false;
            this.stopSpeakBtn.style.display = 'none';
        };

        this.synthesis.speak(utterance);
    }

    showThinking(show) {
        if (show) {
            this.thinkingIndicator.classList.add('show');
        } else {
            this.thinkingIndicator.classList.remove('show');
        }
    }

    updateStatus(status, text) {
        this.statusText.textContent = text;

        if (status === 'connected') {
            this.statusDot.classList.add('connected');
        } else {
            this.statusDot.classList.remove('connected');
        }
    }

    showNotification(message, type = 'info') {
        const icons = {
            success: '✅',
            error: '❌',
            info: 'ℹ️'
        };

        this.notificationIcon.textContent = icons[type] || icons.info;
        this.notificationText.textContent = message;
        this.notification.className = `notification ${type} show`;

        // Auto-hide after 4 seconds
        setTimeout(() => {
            this.notification.classList.remove('show');
        }, 4000);
    }
}

// Initialize the application when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        new VoiceAssistant();
    });
} else {
    new VoiceAssistant();
}

// Load voices when they become available
if ('speechSynthesis' in window) {
    speechSynthesis.onvoiceschanged = () => {
        console.log('Voices loaded:', speechSynthesis.getVoices().length);
    };
}
