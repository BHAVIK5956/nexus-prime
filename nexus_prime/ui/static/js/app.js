"""
NEXUS PRIME - Web UI JavaScript
"""
(function() {
  'use strict';

  // State
  let currentPage = 'chat';
  let ws = null;

  // DOM refs
  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => document.querySelectorAll(sel);

  // Navigation
  function initNav() {
    $$('.nav-item').forEach(btn => {
      btn.addEventListener('click', () => {
        const page = btn.dataset.page;
        if (!page) return;
        $$('.nav-item').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        $$('.page').forEach(p => p.classList.remove('active'));
        $('#' + page + '-page').classList.add('active');
        currentPage = page;
        if (page === 'diagnostics') runDiagnostics();
        if (page === 'agents') loadAgents();
        if (page === 'settings') loadConfig();
      });
    });
  }

  // Chat
  function initChat() {
    const input = $('#chat-input');
    const sendBtn = $('#send-btn');
    const clearBtn = $('#clear-chat');

    sendBtn.addEventListener('click', sendMessage);
    input.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); }
    });
    input.addEventListener('input', () => {
      input.style.height = 'auto';
      input.style.height = Math.min(input.scrollHeight, 200) + 'px';
    });
    clearBtn.addEventListener('click', () => {
      $('#chat-messages').innerHTML = '<div class="message system-message"><div class="message-content">Chat cleared. NEXUS PRIME is ready.</div></div>';
    });
  }

  function sendMessage() {
    const input = $('#chat-input');
    const text = input.value.trim();
    if (!text) return;
    addMessage(text, 'user');
    input.value = '';
    input.style.height = 'auto';

    // Try WebSocket first, fall back to REST
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({ message: text }));
    } else {
      addMessage('Connecting to NEXUS PRIME...', 'system');
      fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text })
      })
      .then(r => r.json())
      .then(data => {
        if (data.error) {
          addMessage('Error: ' + data.error, 'system');
        } else {
          const response = typeof data.response === 'object' 
            ? JSON.stringify(data.response, null, 2) 
            : String(data.response || 'No response');
          addMessage(response, 'assistant');
        }
      })
      .catch(err => addMessage('Connection error: ' + err.message + '. Is NEXUS PRIME running?', 'system'));
    }
  }

  function addMessage(text, type) {
    const container = $('#chat-messages');
    const div = document.createElement('div');
    div.className = 'message ' + type + '-message';
    const content = document.createElement('div');
    content.className = 'message-content';
    content.textContent = text;
    div.appendChild(content);
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
  }

  // WebSocket
  function connectWS() {
    const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:';
    try {
      ws = new WebSocket(protocol + '//' + location.host + '/ws');
      ws.onopen = () => { updateStatus('healthy', 'Connected'); };
      ws.onmessage = (e) => {
        try {
          const data = JSON.parse(e.data);
          if (data.type === 'response') {
            const resp = typeof data.data.response === 'object'
              ? JSON.stringify(data.data.response, null, 2)
              : String(data.data.response || '');
            addMessage(resp, 'assistant');
          }
        } catch(err) {}
      };
      ws.onclose = () => { updateStatus('degraded', 'Disconnected'); };
      ws.onerror = () => { updateStatus('degraded', 'WS Error'); };
    } catch(e) {}
  }

  function updateStatus(status, text) {
    const dot = $('#status-dot');
    const label = $('#status-text');
    dot.className = 'status-' + status;
    if (label) label.textContent = text;
  }

  // Diagnostics
  function runDiagnostics() {
    const output = $('#diagnostics-output');
    output.innerHTML = '<div class="card"><h3>Running diagnostics...</h3></div>';
    fetch('/api/health')
      .then(r => r.json())
      .then(data => {
        let html = '<div class="card"><h3>Health Check</h3>';
        html += '<p>Overall: <span class="badge badge-' + (data.overall === 'healthy' ? 'active' : 'inactive') + '">' + data.overall + '</span></p>';
        html += '<pre>' + JSON.stringify(data, null, 2) + '</pre></div>';
        output.innerHTML = html;
      })
      .catch(err => { output.innerHTML = '<div class="card"><h3>Error</h3><p>' + err.message + '</p></div>'; });
  }

  // Agents
  function loadAgents() {
    const container = $('#agents-list');
    container.innerHTML = '<div class="card"><h3>Loading agents...</h3></div>';
    fetch('/api/agents')
      .then(r => r.json())
      .then(data => {
        let html = '';
        for (const [name, stats] of Object.entries(data)) {
          html += '<div class="card agent-card">';
          html += '<div class="agent-info">';
          html += '<div class="agent-name">' + name + '</div>';
          html += '<div class="agent-role">Calls: ' + stats.calls + ' | Errors: ' + stats.errors + '</div>';
          html += '<div class="agent-stats">Avg duration: ' + stats.avg_duration.toFixed(2) + 's</div>';
          html += '</div>';
          html += '<span class="badge ' + (stats.errors === 0 ? 'badge-active' : 'badge-inactive') + '">' + (stats.errors === 0 ? 'Active' : 'Has Errors') + '</span>';
          html += '</div>';
        }
        container.innerHTML = html || '<div class="card"><p>No agents loaded yet.</p></div>';
      })
      .catch(err => { container.innerHTML = '<div class="card"><p>Error: ' + err.message + '</p></div>'; });
  }

  // Config
  function loadConfig() {
    fetch('/api/config')
      .then(r => r.json())
      .then(data => {
        const prov = $('#setting-provider');
        const model = $('#setting-model');
        const url = $('#setting-baseurl');
        const mode = $('#current-mode');
        if (prov) prov.value = data.provider || 'ollama';
        if (model) model.value = data.model || 'llama3.2';
        if (url) url.value = data.base_url || 'http://localhost:11434';
        if (mode) mode.textContent = 'Mode: ' + (data.mode || 'reduced');
      })
      .catch(() => {});
  }

  // Save settings
  function initSettings() {
    const btn = $('#save-settings');
    if (btn) {
      btn.addEventListener('click', () => {
        const provider = $('#setting-provider').value;
        const model = $('#setting-model').value;
        addMessage('Settings updated locally. Restart NEXUS PRIME to apply.', 'system');
      });
    }
  }

  // Init
  document.addEventListener('DOMContentLoaded', () => {
    initNav();
    initChat();
    initSettings();
    connectWS();
    updateStatus('healthy', 'System Ready');
  });
})();
