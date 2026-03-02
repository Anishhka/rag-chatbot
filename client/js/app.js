let currentSessionId = "session_" + Math.random().toString(36).substr(2, 9);

document.addEventListener("DOMContentLoaded", () => {
    checkHealth();
    fetchDocuments();

    document.getElementById("clear-all-btn").addEventListener("click", clearAllData);

    document.getElementById("new-chat-btn").addEventListener("click", () => {
        currentSessionId = "session_" + Math.random().toString(36).substr(2, 9);
        const chatMessages = document.getElementById("chat-messages");
        chatMessages.innerHTML = `
            <div class="message assistant">
                <div class="avatar"><i class="fa-solid fa-robot"></i></div>
                <div class="content">New chat started! Ask me anything about your documents.</div>
            </div>`;
    });
});

async function checkHealth() {
    const statusDot = document.getElementById("ollama-status");
    const statusTooltip = document.getElementById("status-tooltip");

    try {
        const response = await fetch("/api/health");
        const data = await response.json();

        if (data.status === "ok" && data.model_available) {
            statusDot.className = "status-dot online tooltip";
            statusTooltip.textContent = "System Ready (Phi-3 available)";
        } else {
            statusDot.className = "status-dot offline tooltip";
            statusTooltip.textContent = "Ollama running, but model not available.";
        }
    } catch (err) {
        statusDot.className = "status-dot offline tooltip";
        statusTooltip.textContent = "Backend offline or unreachable.";
    }
}

async function fetchDocuments() {
    try {
        const response = await fetch("/api/documents");
        const data = await response.json();
        updateDocumentList(data.documents || []);
    } catch (err) {
        console.error("Failed to fetch documents:", err);
    }
}

function updateDocumentList(docs) {
    const list = document.getElementById("document-list");
    const count = document.getElementById("doc-count");

    count.textContent = docs.length;
    list.innerHTML = "";

    docs.forEach(doc => {
        const li = document.createElement("li");
        li.innerHTML = `
            <div class="doc-name"><i class="fa-solid fa-file-lines"></i> ${doc}</div>
        `;
        list.appendChild(li);
    });
}

async function clearAllData() {
    if (!confirm("Are you sure you want to delete all uploaded documents and chat history?")) {
        return;
    }

    try {
        await fetch(`/api/clear?session_id=${currentSessionId}`, { method: 'POST' });
        updateDocumentList([]);
        document.getElementById("chat-messages").innerHTML = `
            <div class="message assistant">
                <div class="avatar"><i class="fa-solid fa-robot"></i></div>
                <div class="content">Data cleared. Upload new documents to begin.</div>
            </div>`;
    } catch (err) {
        console.error("Failed to clear data:", err);
        alert("Failed to clear data.");
    }
}
