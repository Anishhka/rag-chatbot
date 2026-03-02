document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("chat-form");
    const input = document.getElementById("chat-input");
    const sendBtn = document.getElementById("send-btn");

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        const query = input.value.trim();
        if (!query) return;

        addMessage(query, "user");
        input.value = "";

        input.disabled = true;
        sendBtn.disabled = true;

        const typingIndicator = addTypingIndicator();
        scrollToBottom();

        try {
            const response = await fetch("/api/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    query: query,
                    session_id: window.currentSessionId || "default"
                })
            });

            const data = await response.json();

            typingIndicator.remove();

            if (response.ok) {
                addMessage(data.answer, "assistant", data.sources);
            } else {
                addMessage("Error: " + (data.detail || "Failed to get answer"), "assistant");
            }
        } catch (err) {
            typingIndicator.remove();
            addMessage("Network error. Make sure the backend is running.", "assistant");
        } finally {
            input.disabled = false;
            sendBtn.disabled = false;
            input.focus();
            scrollToBottom();
        }
    });
});

function addMessage(text, role, sources = []) {
    const chatMessages = document.getElementById("chat-messages");
    const msgDiv = document.createElement("div");
    msgDiv.className = `message ${role}`;

    const formattedText = text.replace(/\\n\\n/g, '</p><p>').replace(/\\n/g, '<br>');

    let icon = role === "user" ? "fa-user" : "fa-robot";
    let contentHtml = `<p>${formattedText}</p>`;

    if (sources && sources.length > 0) {
        contentHtml += createSourcesPanel(sources);
    }

    msgDiv.innerHTML = `
        <div class="avatar"><i class="fa-solid ${icon}"></i></div>
        <div class="content">${contentHtml}</div>
    `;

    chatMessages.appendChild(msgDiv);

    if (sources && sources.length > 0) {
        const panelHeaders = msgDiv.querySelectorAll('.sources-header');
        panelHeaders.forEach(header => {
            header.addEventListener('click', (e) => {
                const body = e.currentTarget.nextElementSibling;
                const icon = e.currentTarget.querySelector('i');
                body.classList.toggle('open');
                if (body.classList.contains('open')) {
                    icon.style.transform = 'rotate(180deg)';
                } else {
                    icon.style.transform = 'rotate(0)';
                }
            });
        });
    }

    scrollToBottom();
}

function addTypingIndicator() {
    const chatMessages = document.getElementById("chat-messages");
    const msgDiv = document.createElement("div");
    msgDiv.className = "message assistant typing";
    msgDiv.innerHTML = `
        <div class="avatar"><i class="fa-solid fa-robot"></i></div>
        <div class="content">
            <div class="typing-indicator" style="display: flex; align-items: center; gap: 8px;">
                <i class="fa-solid fa-spinner fa-spin" style="color: var(--accent);"></i>
                <span style="font-size: 0.85rem; color: var(--text-muted);">Generating answer... (this may take a couple minutes on CPU)</span>
            </div>
        </div>
    `;
    chatMessages.appendChild(msgDiv);
    return msgDiv;
}

function scrollToBottom() {
    const chatMessages = document.getElementById("chat-messages");
    chatMessages.scrollTop = chatMessages.scrollHeight;
}
