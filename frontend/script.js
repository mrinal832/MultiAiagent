const API_BASE = '';  // Relative URL — works on localhost AND Cloud Run

// Elements
const chatInput = document.getElementById('chat-input');
const sendBtn = document.getElementById('send-btn');
const chatHistory = document.getElementById('chat-history');
const navBtns = document.querySelectorAll('.nav-btn');
const contentSections = document.querySelectorAll('.content-section');
const toastEl = document.getElementById('toast');

// Dashboard Lists
const lists = {
    tasks: document.getElementById('list-tasks'),
    events: document.getElementById('list-events'),
    notes: document.getElementById('list-notes')
};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    fetchDashboardData();
    
    // Tab Navigation
    navBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const target = btn.getAttribute('data-target');
            
            navBtns.forEach(b => b.classList.remove('active'));
            contentSections.forEach(s => s.classList.remove('active'));
            
            btn.classList.add('active');
            document.getElementById(`sec-${target}`).classList.add('active');
        });
    });

    // Chat Events
    sendBtn.addEventListener('click', handleChat);
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleChat();
    });
});

async function fetchDashboardData() {
    try {
        const [tasksRes, eventsRes, notesRes] = await Promise.all([
            fetch(`${API_BASE}/tasks`),
            fetch(`${API_BASE}/events`),
            fetch(`${API_BASE}/notes`)
        ]);

        const tasks = await tasksRes.json();
        const events = await eventsRes.json();
        const notes = await notesRes.json();

        renderTasks(tasks);
        renderEvents(events);
        renderNotes(notes);
    } catch (err) {
        console.error('Failed to fetch dashboard data:', err);
        showToast('Error loading dashboard connect. Is the API running?');
    }
}

function renderTasks(tasks) {
    lists.tasks.innerHTML = '';
    if (tasks.length === 0) {
        lists.tasks.innerHTML = '<li><p>No tasks found.</p></li>';
        return;
    }
    tasks.forEach(t => {
        const li = document.createElement('li');
        li.innerHTML = `
            <div>
                <h3>${t.title}</h3>
                <p>Status: ${t.status}</p>
                <p>Due: ${t.due_date || 'N/A'}</p>
            </div>
            <button class="delete-btn" onclick="deleteItem('tasks', ${t.id})">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>
            </button>
        `;
        lists.tasks.appendChild(li);
    });
}

function renderEvents(events) {
    lists.events.innerHTML = '';
    if (events.length === 0) {
        lists.events.innerHTML = '<li><p>No events found.</p></li>';
        return;
    }
    events.forEach(e => {
        const li = document.createElement('li');
        li.innerHTML = `
            <div>
                <h3>${e.title}</h3>
                <p>Date: ${e.event_date} at ${e.event_time}</p>
            </div>
            <button class="delete-btn" onclick="deleteItem('events', ${e.id})">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>
            </button>
        `;
        lists.events.appendChild(li);
    });
}

function renderNotes(notes) {
    lists.notes.innerHTML = '';
    if (notes.length === 0) {
        lists.notes.innerHTML = '<li><p>No notes found.</p></li>';
        return;
    }
    notes.forEach(n => {
        const li = document.createElement('li');
        li.innerHTML = `
            <div>
                <p>${n.content}</p>
                <p style="font-size: 0.75rem; margin-top: 8px;">Added: ${new Date(n.created_at).toLocaleString()}</p>
            </div>
            <button class="delete-btn" onclick="deleteItem('notes', ${n.id})">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>
            </button>
        `;
        lists.notes.appendChild(li);
    });
}

// Global delete function called from inline onclick
async function deleteItem(type, id) {
    if (!confirm('Are you sure you want to delete this?')) return;
    try {
        const res = await fetch(`${API_BASE}/${type}/${id}`, {
            method: 'DELETE'
        });
        if (res.ok) {
            showToast('Item deleted successfully');
            fetchDashboardData();
        } else {
            showToast('Failed to delete item');
        }
    } catch (err) {
        console.error(err);
        showToast('Error connecting to API');
    }
}

function appendMessage(sender, htmlContent, isPreformatted = false) {
    const msgDiv = document.createElement('div');
    msgDiv.classList.add('message', sender);
    
    const bubbleDiv = document.createElement('div');
    bubbleDiv.classList.add('bubble');
    
    if (isPreformatted) {
        bubbleDiv.innerHTML = htmlContent;
    } else {
        bubbleDiv.innerText = htmlContent;
    }
    
    msgDiv.appendChild(bubbleDiv);
    chatHistory.appendChild(msgDiv);
    scrollToBottom();
    
    return msgDiv; // Return to allow removal or manipulation
}

function appendTypingIndicator() {
    const html = `
        <div class="typing-indicator">
            <span></span><span></span><span></span>
        </div>
    `;
    const tempDivInner = document.createElement('div');
    tempDivInner.innerHTML = html;
    
    return appendMessage('ai', tempDivInner.innerHTML, true);
}

function scrollToBottom() {
    chatHistory.scrollTop = chatHistory.scrollHeight;
}

function showToast(message) {
    toastEl.innerText = message;
    toastEl.classList.add('show');
    setTimeout(() => {
        toastEl.classList.remove('show');
    }, 3000);
}

async function handleChat() {
    const text = chatInput.value.trim();
    if (!text) return;

    // Prevent double-submit
    sendBtn.disabled = true;
    chatInput.value = '';
    
    // Add User message
    appendMessage('user', text);
    
    // Add AI Typing Indicator
    const typingMsg = appendTypingIndicator();

    try {
        const res = await fetch(`${API_BASE}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: text })
        });
        
        const data = await res.json();
        
        // Remove typing indicator
        typingMsg.remove();
        
        if (data.status === 'success') {
            // Build structured HTML from response message (supports \n line breaks)
            const messageLines = data.message.replace(/\\n/g, '\n').split('\n');
            let bodyHtml = messageLines.map(line => {
                line = line.trim();
                if (!line) return '';
                // Make bold text between ** **
                line = line.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
                // Detect bullet lines
                if (line.startsWith('•') || line.startsWith('-')) {
                    return `<div class="response-line bullet">${line}</div>`;
                }
                return `<div class="response-line">${line}</div>`;
            }).join('');

            let finalHtml = `<div class="structured-response">${bodyHtml}</div>`;

            // Add execution trace for demo / interview value
            if (data.execution_trace && data.execution_trace.length > 0) {
                const traceList = data.execution_trace.map(t => `<li>✓ ${t}</li>`).join('');
                finalHtml += `
                <details class="execution-trace">
                    <summary>🔍 View Agent Execution Trace</summary>
                    <ul>${traceList}</ul>
                </details>
                `;
            }

            appendMessage('ai', finalHtml, true);
            
            // Always refresh ALL dashboard tabs after any action
            if (data.plan && data.plan.length > 0) {
                showToast('Actions processed successfully!');
                fetchDashboardData();
            }
        } else {
            appendMessage('ai', `I'm sorry, I couldn't process that request: ${data.message || 'Unknown error'}`);
            showToast('Error processing request.');
        }

    } catch (err) {
        console.error(err);
        typingMsg.remove();
        appendMessage('ai', "Error connecting to the Multi-Agent API Server. Make sure it's running on port 8000.");
        showToast('Connection failed.');
    } finally {
        sendBtn.disabled = false;
    }
}
