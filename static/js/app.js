const caseForm = document.getElementById('caseForm');
const resultsSection = document.getElementById('resultsSection');
const intentText = document.getElementById('intentText');
const verificationBadge = document.getElementById('verificationBadge');
const decisionAnswer = document.getElementById('decisionAnswer');
const decisionJustification = document.getElementById('decisionJustification');
const decisionCitations = document.getElementById('decisionCitations');
const supportingContextList = document.getElementById('supportingContextList');
const contextContent = document.getElementById('contextContent');

caseForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const submitBtn = caseForm.querySelector('button[type="submit"]');
    const btnText = submitBtn.querySelector('.btn-text');
    const loader = submitBtn.querySelector('.loader');
    
    btnText.style.display = 'none';
    loader.style.display = 'inline-block';
    submitBtn.disabled = true;
    resultsSection.style.display = 'none';

    const formData = {
        claim_type: document.getElementById('claimType').value,
        state: document.getElementById('state').value,
        policy_category: document.getElementById('policyCategory').value
    };

    try {
        const response = await fetch('/api/user/query', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });

        const data = await response.json();

        if (response.ok) {
            displayResults(data);
        } else {
            alert(`Error: ${data.error}`);
        }
    } catch (error) {
        alert(`Request failed: ${error.message}`);
    } finally {
        btnText.style.display = 'inline';
        loader.style.display = 'none';
        submitBtn.disabled = false;
    }
});

function displayResults(data) {
    if (data.intent) {
        intentText.textContent = data.intent.decision_question;
    }
    
    const primaryDecision = data.primary_decision;
    decisionAnswer.textContent = primaryDecision.answer;
    decisionJustification.textContent = primaryDecision.justification;
    
    const verification = data.verification.toUpperCase();
    verificationBadge.textContent = verification;
    
    if (verification === 'VERIFIED') {
        verificationBadge.className = 'verification-badge verified';
    } else if (verification.includes('PARTIAL')) {
        verificationBadge.className = 'verification-badge partial';
    } else {
        verificationBadge.className = 'verification-badge not-supported';
    }
    
    decisionCitations.innerHTML = '';
    if (primaryDecision.citations && primaryDecision.citations.length > 0) {
        primaryDecision.citations.forEach(citation => {
            const li = document.createElement('li');
            li.textContent = `${citation.policy} | Version: ${citation.version} | Page ${citation.page}, Paragraph ${citation.paragraph}`;
            decisionCitations.appendChild(li);
        });
    } else {
        const li = document.createElement('li');
        li.textContent = 'No citations available';
        li.style.color = '#ef4444';
        decisionCitations.appendChild(li);
    }
    
    supportingContextList.innerHTML = '';
    const supportingContext = data.supporting_context || [];
    
    if (supportingContext.length > 0) {
        supportingContext.forEach(context => {
            const contextDiv = document.createElement('div');
            contextDiv.className = 'context-item';
            
            const statement = document.createElement('p');
            statement.className = 'context-statement';
            statement.textContent = context.statement;
            contextDiv.appendChild(statement);
            
            if (context.citations && context.citations.length > 0) {
                const citationsList = document.createElement('ul');
                citationsList.className = 'context-citations';
                context.citations.forEach(citation => {
                    const li = document.createElement('li');
                    li.textContent = `${citation.policy} | Version: ${citation.version} | Page ${citation.page}, Para ${citation.paragraph}`;
                    citationsList.appendChild(li);
                });
                contextDiv.appendChild(citationsList);
            }
            
            supportingContextList.appendChild(contextDiv);
        });
    } else {
        const noContext = document.createElement('p');
        noContext.textContent = 'No additional context available';
        noContext.style.color = '#6b7280';
        noContext.style.fontStyle = 'italic';
        supportingContextList.appendChild(noContext);
    }
    
    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function toggleContext() {
    const content = document.getElementById('contextContent');
    const toggle = document.getElementById('contextToggle');
    
    if (content.style.display === 'none') {
        content.style.display = 'block';
        toggle.textContent = '▲';
    } else {
        content.style.display = 'none';
        toggle.textContent = '▼';
    }
}
