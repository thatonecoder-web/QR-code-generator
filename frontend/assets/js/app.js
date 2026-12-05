"use strict";

// ==========================================
// DOM ELEMENTS
// ==========================================

const form = document.getElementById("generator-form");
const generateButton = document.getElementById("generate-button");
const clearButton = document.getElementById("clear-button");
const statusMessage = document.getElementById("form-status");

const dataInput = document.getElementById("qr-data");
const characterCount = document.getElementById("character-count");

const preview = document.getElementById("qr-preview");
const placeholder = document.getElementById("qr-placeholder");

const resultDetails = document.getElementById("qr-result-details");
const dimensions = document.getElementById("qr-dimensions");
const formatDisplay = document.getElementById("qr-format");
const downloadButton = document.getElementById("download-button");

const historyList = document.getElementById("history-list");
const historyEmpty = document.getElementById("history-empty");

// ==========================================
// APPLICATION STATE
// ==========================================

const MAX_HISTORY = 5;

let currentImageUrl = null;
let generationHistory = [];
let isGenerating = false;

// ==========================================
// FORM SUBMISSION
// ==========================================

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    if (isGenerating) {
        return;
    }

    const data = dataInput.value;

    if (!data.trim()) {
        setStatus("Please enter some text or a URL.", "error");
        dataInput.focus();
        return;
    }

    const formData = new FormData(form);

    const payload = {
        data,
        error_correction: formData.get("error_correction"),
        mode: formData.get("mode"),
        format: formData.get("format"),
        scale: Number(formData.get("scale")),
        quiet_zone: Number(formData.get("quiet_zone"))
    };

    setLoading(true);
    setStatus("Generating your QR code...", "loading");

    try {
        const response = await fetch(form.dataset.apiEndpoint, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        if (!response.ok) {
            let errorMessage = "QR generation failed.";

            try {
                const errorData = await response.json();
                errorMessage = errorData.error || errorMessage;
            } catch {
                // Keep the default error message if the response
                // doesn't contain valid JSON.
            }

            throw new Error(errorMessage);
        }

        const imageBlob = await response.blob();
        const imageUrl = URL.createObjectURL(imageBlob);

        const matrixSize = response.headers.get("X-QR-Matrix-Size");
        const outputSize = response.headers.get("X-QR-Output-Size");
        const outputFormat = response.headers.get("X-QR-Format");

        const result = {
            imageUrl,
            data,
            mode: payload.mode,
            format: outputFormat || payload.format,
            errorCorrection: payload.error_correction,
            scale: payload.scale,
            quietZone: payload.quiet_zone,
            matrixSize,
            outputSize,
            createdAt: new Date()
        };

        addToHistory(result);
        displayResult(result);

        setStatus("QR code generated successfully!", "success");

    } catch (error) {
        setStatus(
            error.message || "Something went wrong.",
            "error"
        );

    } finally {
        setLoading(false);
    }
});

// ==========================================
// DISPLAY GENERATED QR CODE
// ==========================================

function displayResult(result) {
    currentImageUrl = result.imageUrl;

    preview.src = result.imageUrl;
    preview.hidden = false;

    placeholder.hidden = true;

    dimensions.textContent =
        result.matrixSize && result.outputSize
            ? `${result.matrixSize} × ${result.matrixSize} modules (${result.outputSize} × ${result.outputSize} pixels)`
            : "Unavailable";

    formatDisplay.textContent = result.format.toUpperCase();

    resultDetails.hidden = false;

    downloadButton.href = result.imageUrl;
    downloadButton.download = `qrcode.${result.format}`;
    downloadButton.hidden = false;
}

// ==========================================
// CHARACTER COUNTER
// ==========================================

function updateCharacterCount() {
    const count = Array.from(dataInput.value).length;

    characterCount.textContent =
        `${count} ${count === 1 ? "character" : "characters"}`;
}

dataInput.addEventListener("input", updateCharacterCount);

// ==========================================
// CLEAR CURRENT FORM AND RESULT
// ==========================================

clearButton.addEventListener("click", () => {
    if (isGenerating) {
        return;
    }

    dataInput.value = "";

    updateCharacterCount();

    preview.removeAttribute("src");
    preview.hidden = true;

    placeholder.hidden = false;

    resultDetails.hidden = true;
    downloadButton.hidden = true;
    downloadButton.removeAttribute("href");

    currentImageUrl = null;

    releaseUnusedImageUrls();

    setStatus("Current result cleared.", "success");

    dataInput.focus();
});

// ==========================================
// GENERATION HISTORY
// ==========================================

function addToHistory(result) {
    generationHistory.unshift(result);

    if (generationHistory.length > MAX_HISTORY) {
        generationHistory.pop();
    }

    renderHistory();
    releaseUnusedImageUrls();
}

function renderHistory() {
    historyList.replaceChildren();

    historyEmpty.hidden = generationHistory.length > 0;

    generationHistory.forEach((result, index) => {
        const item = document.createElement("li");
        const button = document.createElement("button");

        button.type = "button";
        button.className = "history-item";

        const previewText = result.data.length > 35
            ? `${result.data.slice(0, 35)}...`
            : result.data;

        button.textContent =
            `${previewText} | ${result.format.toUpperCase()} | ${result.mode}`;

        button.setAttribute(
            "aria-label",
            `Restore QR code ${index + 1}: ${previewText}`
        );

        button.addEventListener("click", () => {
            displayResult(result);

            setStatus(
                "Previous QR code restored from history.",
                "success"
            );

            // Move the selected entry to the top.
            generationHistory.splice(index, 1);
            generationHistory.unshift(result);

            renderHistory();
        });

        item.appendChild(button);
        historyList.appendChild(item);
    });
}

// ==========================================
// IMAGE URL CLEANUP
// ==========================================

function releaseUnusedImageUrls() {
    const activeUrls = new Set(
        generationHistory.map(result => result.imageUrl)
    );

    if (currentImageUrl) {
        activeUrls.add(currentImageUrl);
    }

    // Only revoke URLs that are no longer referenced.
    // This prevents breaking the currently displayed image.
    for (const result of imageUrls) {
        if (!activeUrls.has(result)) {
            URL.revokeObjectURL(result);
            imageUrls.delete(result);
        }
    }
}

// Tracks all generated object URLs.
const imageUrls = new Set();

// Register each newly generated URL.
const originalCreateObjectURL = URL.createObjectURL.bind(URL);

URL.createObjectURL = function (blob) {
    const url = originalCreateObjectURL(blob);
    imageUrls.add(url);
    return url;
};

// ==========================================
// LOADING AND STATUS
// ==========================================

function setLoading(isLoading) {
    isGenerating = isLoading;

    generateButton.disabled = isLoading;
    clearButton.disabled = isLoading;

    generateButton.textContent = isLoading
        ? "Generating..."
        : "Generate QR Code";
}

function setStatus(message, state) {
    statusMessage.textContent = message;
    statusMessage.dataset.state = state;
}

// ==========================================
// INITIALIZATION
// ==========================================

updateCharacterCount();
renderHistory();