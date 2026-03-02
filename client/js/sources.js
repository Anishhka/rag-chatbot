function createSourcesPanel(sources) {
    if (!sources || sources.length === 0) return "";

    let chunksHtml = sources.map(source => {
        let chunkText = source.content.replace(/</g, "&lt;").replace(/>/g, "&gt;");
        return `
            <div class="source-chunk">
                <div class="source-meta">
                    <span><i class="fa-solid fa-file"></i> ${source.source}</span>
                    <span><i class="fa-solid fa-layer-group"></i> Chunk ${source.chunk_index}</span>
                    ${source.page ? `<span><i class="fa-solid fa-file-lines"></i> Page ${source.page}</span>` : ''}
                </div>
                <div class="source-text">${chunkText}</div>
            </div>
        `;
    }).join("");

    return `
        <div class="sources-panel">
            <div class="sources-header">
                <span><i class="fa-solid fa-quote-right"></i> Sources (${sources.length})</span>
                <i class="fa-solid fa-chevron-down"></i>
            </div>
            <div class="sources-body">
                ${chunksHtml}
            </div>
        </div>
    `;
}
