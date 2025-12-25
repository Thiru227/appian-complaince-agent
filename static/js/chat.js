const chatForm = document.getElementById('chatForm');
const messageInput = document.getElementById('messageInput');
const chatMessages = document.getElementById('chatMessages');

chatForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const message = messageInput.value.trim();
    if (!message) return;
    
    const submitBtn = chatForm.querySelector('button[type="submit"]');
    const btnText = submitBtn.querySelector('.btn-text');
    const loader = submitBtn.querySelector('.loader');
    
    addUserMessage(message);
    messageInput.value = '';
    
    btnText.style.display = 'none';
    loader.style.display = 'inline-block';
    submitBtn.disabled = true;
    
    const loadingMsg = addLoadingMessage();

    try {
        const response = await fetch('/api/user/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ message: message })
        });

        const data = await response.json();

        loadingMsg.remove();

        if (response.ok) {
            addAssistantMessage(data);
        } else {
            addErrorMessage(data.error || 'An error occurred');
        }
    } catch (error) {
        loadingMsg.remove();
        addErrorMessage(`Request failed: ${error.message}`);
    } finally {
        btnText.style.display = 'inline';
        loader.style.display = 'none';
        submitBtn.disabled = false;
        messageInput.focus();
    }
});

function addUserMessage(message) {
    const div = document.createElement('div');
    div.className = 'user-message';
    div.innerHTML = `<p>${escapeHtml(message)}</p>`;
    chatMessages.appendChild(div);
    scrollToBottom();
}

function addLoadingMessage() {
    const div = document.createElement('div');
    div.className = 'loading-message';
    div.textContent = 'Analyzing policy documents...';
    chatMessages.appendChild(div);
    scrollToBottom();
    return div;
}

function addAssistantMessage(data) {
    const div = document.createElement('div');
    div.className = 'assistant-message';
    
    let html = '';
    
    if (data.extracted_context) {
        html += `
            <div class="extracted-context">
                <strong>Extracted Context:</strong><br>
                <span>Claim: ${escapeHtml(data.extracted_context.claim_type)}</span> | 
                <span>State: ${escapeHtml(data.extracted_context.state)}</span> | 
                <span>Category: ${escapeHtml(data.extracted_context.policy_category)}</span>
            </div>
        `;
    }
    
    if (data.intent) {
        html += `
            <div class="decision-section">
                <div class="decision-label">Decision Question</div>
                <div style="font-weight: 600; color: var(--primary-dark); margin-bottom: 1rem;">
                    ${escapeHtml(data.intent.decision_question)}
                </div>
            </div>
        `;
    }
    
    const primaryDecision = data.primary_decision;
    html += `
        <div class="decision-section">
            <div class="decision-label">Answer</div>
            <div class="decision-answer-text">${escapeHtml(primaryDecision.answer)}</div>
            <div class="decision-justification-text">${escapeHtml(primaryDecision.justification)}</div>
            <span class="verification-inline ${getVerificationClass(data.verification)}">
                ${data.verification}
            </span>
        </div>
    `;
    
    if (primaryDecision.citations && primaryDecision.citations.length > 0) {
        html += `
            <div class="citations-section">
                <h4>Citations</h4>
                <ul class="citations-list">
        `;
        primaryDecision.citations.forEach(citation => {
            html += `<li>${escapeHtml(citation.policy)} | v${escapeHtml(citation.version)} | Page ${citation.page}, Para ${citation.paragraph}</li>`;
        });
        html += '</ul></div>';
    }
    
    if (data.supporting_context && data.supporting_context.length > 0) {
        const contextId = 'context-' + Date.now();
        html += `
            <div class="context-toggle" onclick="toggleSupportingContext('${contextId}')">
                <div class="context-toggle-header">
                    <span>Supporting Context</span>
                    <span id="${contextId}-icon">▼</span>
                </div>
                <div id="${contextId}" class="context-items" style="display: none;">
        `;
        data.supporting_context.forEach(context => {
            html += `
                <div class="context-item">
                    <p>${escapeHtml(context.statement)}</p>
            `;
            if (context.citations && context.citations.length > 0) {
                html += '<ul class="citations-list">';
                context.citations.forEach(citation => {
                    html += `<li>${escapeHtml(citation.policy)} | v${escapeHtml(citation.version)} | Page ${citation.page}, Para ${citation.paragraph}</li>`;
                });
                html += '</ul>';
            }
            html += '</div>';
        });
        html += '</div></div>';
    }
    
    div.innerHTML = html;
    chatMessages.appendChild(div);
    scrollToBottom();
}

function addErrorMessage(errorText) {
    const div = document.createElement('div');
    div.className = 'assistant-message';
    div.innerHTML = `
        <div style="color: var(--error-red); font-weight: 600;">
            Error: ${escapeHtml(errorText)}
        </div>
    `;
    chatMessages.appendChild(div);
    scrollToBottom();
}

function toggleSupportingContext(id) {
    const content = document.getElementById(id);
    const icon = document.getElementById(id + '-icon');
    
    if (content.style.display === 'none') {
        content.style.display = 'block';
        icon.textContent = '▲';
    } else {
        content.style.display = 'none';
        icon.textContent = '▼';
    }
}

function getVerificationClass(verification) {
    const v = verification.toUpperCase();
    if (v === 'VERIFIED') return 'verified';
    if (v.includes('PARTIAL')) return 'partial';
    return 'not-supported';
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}