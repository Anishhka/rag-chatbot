document.addEventListener("DOMContentLoaded", () => {
    const dropZone = document.getElementById("drop-zone");
    const fileInput = document.getElementById("file-input");
    const progressDiv = document.getElementById("upload-progress");
    const progressFill = document.querySelector(".progress-fill");

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
        document.body.addEventListener(eventName, preventDefaults, false);
    });

    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, highlight, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, unhighlight, false);
    });

    dropZone.addEventListener('drop', handleDrop, false);

    fileInput.addEventListener('change', (e) => {
        handleFiles(e.target.files);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    function highlight(e) {
        dropZone.classList.add('dragover');
    }

    function unhighlight(e) {
        dropZone.classList.remove('dragover');
    }

    function handleDrop(e) {
        let dt = e.dataTransfer;
        let files = dt.files;
        handleFiles(files);
    }

    async function handleFiles(files) {
        if (!files || files.length === 0) return;

        const validFiles = Array.from(files).filter(f =>
            f.name.toLowerCase().endsWith('.pdf') ||
            f.name.toLowerCase().endsWith('.txt')
        );

        if (validFiles.length === 0) {
            alert("Only PDF and TXT files are supported.");
            return;
        }

        const formData = new FormData();
        validFiles.forEach(file => {
            formData.append('files', file);
        });

        progressDiv.classList.remove('hidden');
        progressFill.style.width = '30%';
        dropZone.style.pointerEvents = 'none';
        dropZone.style.opacity = '0.5';

        try {
            const response = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });

            if (response.ok) {
                progressFill.style.width = '100%';
                setTimeout(() => {
                    progressDiv.classList.add('hidden');
                    progressFill.style.width = '0%';
                    dropZone.style.pointerEvents = 'all';
                    dropZone.style.opacity = '1';

                    if (typeof fetchDocuments === 'function') {
                        fetchDocuments();
                    }

                    if (typeof addMessage === 'function') {
                        addMessage(`Successfully processed ${validFiles.length} file(s). You can now ask questions about them.`, "assistant");
                    }
                }, 500);
            } else {
                throw new Error("Upload failed");
            }
        } catch (error) {
            console.error('Error uploading files:', error);
            alert("Error uploading files.");
            progressDiv.classList.add('hidden');
            progressFill.style.width = '0%';
            dropZone.style.pointerEvents = 'all';
            dropZone.style.opacity = '1';
        }
    }
});
