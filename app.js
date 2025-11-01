// Finance Manager AI - Frontend JavaScript

const API_BASE_URL = 'http://localhost:8000/api';

class FinanceManagerApp {
    constructor() {
        this.currentSessionId = null;
        this.sessions = [];
        this.isLoading = false;

        this.init();
    }

    init() {
        this.attachEventListeners();
        this.loadSessions();
        this.loadInsights();

        // Auto-resize textarea
        const textarea = document.getElementById('messageInput');
        textarea.addEventListener('input', () => {
            textarea.style.height = 'auto';
            textarea.style.height = textarea.scrollHeight + 'px';
        });
    }

    attachEventListeners() {
        // Send message
        document.getElementById('sendBtn').addEventListener('click', () => this.sendMessage());
        document.getElementById('messageInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // New session
        document.getElementById('newSessionBtn').addEventListener('click', () => this.createNewSession());

        // Delete session
        document.getElementById('deleteSessionBtn').addEventListener('click', () => this.deleteCurrentSession());

        // Quick actions
        document.querySelectorAll('.action-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const action = btn.dataset.action;
                this.handleQuickAction(action);
            });
        });
    }

    async loadSessions() {
        try {
            const response = await fetch(`${API_BASE_URL}/sessions`);
            const data = await response.json();
            this.sessions = data.sessions || [];
            this.renderSessions();
        } catch (error) {
            console.error('Failed to load sessions:', error);
        }
    }

    renderSessions() {
        const sessionsList = document.getElementById('sessionsList');

        if (this.sessions.length === 0) {
            sessionsList.innerHTML = '<p style="color: var(--gray-600); font-size: 13px; text-align: center;">No sessions yet</p>';
            return;
        }

        sessionsList.innerHTML = this.sessions.map(session => {
            const date = new Date(session.last_active_at);
            const timeStr = date.toLocaleString();
            const isActive = session.session_id === this.currentSessionId;

            return `
                <div class="session-item ${isActive ? 'active' : ''}" 
                     data-session-id="${session.session_id}"
                     onclick="app.loadSession('${session.session_id}')">
                    <div>Session ${session.session_id.substring(0, 8)}...</div>
                    <div class="session-time">${timeStr}</div>
                </div>
            `;
        }).join('');
    }

    async createNewSession() {
        this.currentSessionId = null;
        document.getElementById('chatMessages').innerHTML = this.getWelcomeMessage();
        document.getElementById('currentSession').textContent = 'New Session';
        this.renderSessions();
    }

    async loadSession(sessionId) {
        try {
            this.showLoading(true);

            const response = await fetch(`${API_BASE_URL}/sessions/${sessionId}/history`);
            const data = await response.json();

            this.currentSessionId = sessionId;
            this.renderConversation(data.messages);

            document.getElementById('currentSession').textContent = `Session ${sessionId.substring(0, 8)}`;
            this.renderSessions();

        } catch (error) {
            console.error('Failed to load session:', error);
            this.showError('Failed to load session');
        } finally {
            this.showLoading(false);
        }
    }

    async deleteCurrentSession() {
        if (!this.currentSessionId) {
            alert('No active session to delete');
            return;
        }

        if (!confirm('Delete this session?')) {
            return;
        }

        try {
            await fetch(`${API_BASE_URL}/sessions/${this.currentSessionId}`, {
                method: 'DELETE'
            });

            await this.createNewSession();
            await this.loadSessions();

        } catch (error) {
            console.error('Failed to delete session:', error);
            this.showError('Failed to delete session');
        }
    }

    renderConversation(messages) {
        const chatMessages = document.getElementById('chatMessages');
        chatMessages.innerHTML = '';

        messages.forEach(msg => {
            this.appendMessage(msg.role, msg.content, msg.timestamp, msg.tool_results);
        });

        this.scrollToBottom();
    }

    async sendMessage() {
        const input = document.getElementById('messageInput');
        const message = input.value.trim();

        if (!message || this.isLoading) return;

        input.value = '';
        input.style.height = 'auto';

        // Remove welcome message if present
        const welcomeMsg = document.querySelector('.welcome-message');
        if (welcomeMsg) {
            welcomeMsg.remove();
        }

        // Add user message
        this.appendMessage('user', message);

        try {
            this.showLoading(true);

            const response = await fetch(`${API_BASE_URL}/chat`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: message,
                    session_id: this.currentSessionId
                })
            });

            const data = await response.json();

            // Update session ID
            if (!this.currentSessionId) {
                this.currentSessionId = data.session_id;
                document.getElementById('currentSession').textContent = 
                    `Session ${data.session_id.substring(0, 8)}`;
                await this.loadSessions();
            }

            // Add assistant response
            this.appendMessage('assistant', data.response, data.timestamp, data.tool_actions);

            // Reload insights if any financial action was taken
            if (data.tool_actions && data.tool_actions.length > 0) {
                this.loadInsights();
            }

        } catch (error) {
            console.error('Failed to send message:', error);
            this.appendMessage('assistant', 'Sorry, I encountered an error. Please try again.');
        } finally {
            this.showLoading(false);
        }
    }

    appendMessage(role, content, timestamp = null, toolResults = null) {
        const chatMessages = document.getElementById('chatMessages');

        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;

        const avatar = role === 'user' ? '👤' : '🤖';
        const time = timestamp ? new Date(timestamp).toLocaleTimeString() : new Date().toLocaleTimeString();

        let toolActionsHTML = '';
        if (toolResults && toolResults.length > 0) {
            toolActionsHTML = toolResults.map(result => {
                return `<div class="tool-action">✅ ${result.name}: ${result.result.message || 'Completed'}</div>`;
            }).join('');
        }

        messageDiv.innerHTML = `
            <div class="message-avatar">${avatar}</div>
            <div>
                <div class="message-content">
                    ${this.formatMessage(content)}
                    ${toolActionsHTML}
                </div>
                <div class="message-time">${time}</div>
            </div>
        `;

        chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }

    formatMessage(content) {
        // Simple formatting: convert newlines to <br>
        return content
            .replace(/\n/g, '<br>')
            .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>') // Bold
            .replace(/₹(\d+)/g, '<strong>₹$1</strong>'); // Highlight amounts
    }

    async loadInsights() {
        try {
            const response = await fetch(`${API_BASE_URL}/insights`);
            const data = await response.json();

            if (data.success) {
                this.renderInsights(data);
            }
        } catch (error) {
            console.error('Failed to load insights:', error);
        }
    }

    renderInsights(data) {
        const insightsContent = document.getElementById('insightsContent');
        const statsGrid = document.getElementById('statsGrid');

        // Main insight cards
        insightsContent.innerHTML = `
            <div class="insight-card">
                <div class="label">Total Income</div>
                <div class="amount positive">₹${data.total_income.toLocaleString('en-IN')}</div>
            </div>
            <div class="insight-card">
                <div class="label">Total Expenses</div>
                <div class="amount negative">₹${data.total_expenses.toLocaleString('en-IN')}</div>
            </div>
            <div class="insight-card">
                <div class="label">Net Savings</div>
                <div class="amount ${data.net_savings >= 0 ? 'positive' : 'negative'}">
                    ₹${data.net_savings.toLocaleString('en-IN')}
                </div>
            </div>
        `;

        // Stats
        statsGrid.innerHTML = `
            <div class="stat-item">
                <div class="label">Transactions</div>
                <div class="value">${data.expenses_count + data.income_count}</div>
            </div>
            <div class="stat-item">
                <div class="label">Categories</div>
                <div class="value">${Object.keys(data.category_breakdown || {}).length}</div>
            </div>
        `;
    }

    handleQuickAction(action) {
        const templates = {
            expense: 'I spent [amount] on [category] today',
            income: 'I received [amount] from [source]',
            budget: 'Set a budget of [amount] for [category] this month',
            goal: 'Create a goal to save [amount] by [date]',
            insights: 'Show me this month\'s financial summary'
        };

        const template = templates[action];
        if (template) {
            document.getElementById('messageInput').value = template;
            document.getElementById('messageInput').focus();
        }
    }

    getWelcomeMessage() {
        return `
            <div class="welcome-message">
                <h2>👋 Welcome to Finance Manager AI!</h2>
                <p>I can help you manage your finances. Try saying:</p>
                <ul>
                    <li>"I spent 500 on groceries today"</li>
                    <li>"I got my salary of 50000"</li>
                    <li>"Set a budget of 10000 for food this month"</li>
                    <li>"Show me this month's summary"</li>
                </ul>
            </div>
        `;
    }

    showLoading(show) {
        this.isLoading = show;
        const sendBtn = document.getElementById('sendBtn');
        sendBtn.disabled = show;
        sendBtn.textContent = show ? 'Sending...' : 'Send';

        const overlay = document.getElementById('loadingOverlay');
        if (show) {
            overlay.classList.remove('hidden');
        } else {
            overlay.classList.add('hidden');
        }
    }

    showError(message) {
        alert(message);
    }

    scrollToBottom() {
        const chatMessages = document.getElementById('chatMessages');
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
}

// Initialize app
let app;
document.addEventListener('DOMContentLoaded', () => {
    app = new FinanceManagerApp();
});
