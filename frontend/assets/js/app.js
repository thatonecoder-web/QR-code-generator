"use strict";

// ==========================================
// DOM ELEMENTS
// ==========================================

const form = document.getElementById("generator-form");
const generateButton = document.getElementById("generate-button");
const clearButton = document.getElementById("clear-button");
const clearHistoryButton = document.getElementById("clear-history-button");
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
const REQUEST_TIMEOUT = 20000;

let currentImageUrl = null;
let generationHistory = [];
let isGenerating = false;

const imageUrls = new Set();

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

    const controller = new AbortController();

    const timeoutId = setTimeout(() => {
        controller.abort();
    }, REQUEST_TIMEOUT);

    let imageUrl = null;

    try {
        const endpoint = form.dataset.apiEndpoint;

        if (!endpoint) {
            throw new Error("The API endpoint is not configured.");
        }

        const response = await fetch(endpoint, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload),
            signal: controller.signal
        });

        if (!response.ok) {
            let errorMessage = "QR generation failed.";

            try {
                const errorData = await response.json();

                if (
                    errorData &&
                    typeof errorData.error === "string"
                ) {
                    errorMessage = errorData.error;
                }
            } catch {
                // Keep the default error message.
            }

            throw new Error(errorMessage);
        }

        // Validate the response content type.
        const expectedMimeType = payload.format === "svg"
            ? "image/svg+xml"
            : "image/png";

        const actualMimeType = response.headers
            .get("Content-Type")
            ?.split(";")[0]
            .trim()
            .toLowerCase();

        if (actualMimeType !== expectedMimeType) {
            throw new Error(
                "The server returned an unexpected image format."
            );
        }

        const imageBlob = await response.blob();

        if (!imageBlob.size) {
            throw new Error("The server returned an empty image.");
        }

        imageUrl = createTrackedObjectURL(imageBlob);

        // Validate that the browser can actually load the image.
        await validateImage(imageUrl);

        const matrixSize = readPositiveInteger(
            response.headers.get("X-QR-Matrix-Size")
        );

        const outputSize = readPositiveInteger(
            response.headers.get("X-QR-Output-Size")
        );

        const result = {
            id: createResultId(),
            imageUrl,
            data,
            mode: payload.mode,
            format: payload.format,
            errorCorrection: payload.error_correction,
            scale: payload.scale,
            quietZone: payload.quiet_zone,
            matrixSize,
            outputSize,
            createdAt: new Date()
        };

        generationHistory.unshift(result);

        if (generationHistory.length > MAX_HISTORY) {
            generationHistory.pop();
        }

        displayResult(result);
        renderHistory();
        releaseUnusedImageUrls();

        setStatus("QR code generated successfully!", "success");

    } catch (error) {
        if (imageUrl) {
            revokeImageUrl(imageUrl);
        }

        if (error.name === "AbortError") {
            setStatus(
                "The request timed out. Please try again.",
                "error"
            );
        } else if (error instanceof TypeError) {
            setStatus(
                "Unable to connect to the server. Check your connection and try again.",
                "error"
            );
        } else {
            setStatus(
                error.message || "Something went wrong.",
                "error"
            );
        }

    } finally {
        clearTimeout(timeoutId);
        setLoading(false);
    }
});

// ==========================================
// IMAGE VALIDATION
// ==========================================

function validateImage(imageUrl) {
    return new Promise((resolve, reject) => {
        const image = new Image();

        image.onload = () => {
            if (
                image.naturalWidth === 0 ||
                image.naturalHeight === 0
            ) {
                reject(
                    new Error("The generated image could not be displayed.")
                );
                return;
            }

            resolve();
        };

        image.onerror = () => {
            reject(
                new Error("The generated image is invalid or corrupted.")
            );
        };

        image.src = imageUrl;
    });
}

function readPositiveInteger(value) {
    if (value === null) {
        return null;
    }

    const number = Number(value);

    return Number.isSafeInteger(number) && number > 0
        ? number
        : null;
}

function createResultId() {
    if (typeof crypto.randomUUID === "function") {
        return crypto.randomUUID();
    }

    return `${Date.now()}-${Math.random().toString(36).slice(2)}`;
}

// ==========================================
// OBJECT URL MANAGEMENT
// ==========================================

function createTrackedObjectURL(blob) {
    const url = URL.createObjectURL(blob);
    imageUrls.add(url);

    return url;
}

function revokeImageUrl(url) {
    if (!imageUrls.has(url)) {
        return;
    }

    URL.revokeObjectURL(url);
    imageUrls.delete(url);
}

function releaseUnusedImageUrls() {
    const activeUrls = new Set(
        generationHistory.map(result => result.imageUrl)
    );

    if (currentImageUrl) {
        activeUrls.add(currentImageUrl);
    }

    for (const url of imageUrls) {
        if (!activeUrls.has(url)) {
            revokeImageUrl(url);
        }
    }
}

// ==========================================
// DISPLAY GENERATED QR CODE
// ==========================================

function displayResult(result) {
    currentImageUrl = result.imageUrl;

    preview.src = result.imageUrl;
    preview.hidden = false;

    placeholder.textContent = "Your QR code will appear here.";
    placeholder.hidden = true;

    dimensions.textContent =
        result.matrixSize && result.outputSize
            ? `${result.matrixSize} × ${result.matrixSize} modules (${result.outputSize} × ${result.outputSize} pixels)`
            : "Unavailable";

    formatDisplay.textContent = result.format.toUpperCase();

    resultDetails.hidden = false;

    downloadButton.href = result.imageUrl;
    downloadButton.download = createFilename(result);
    downloadButton.hidden = false;
}

function createFilename(result) {
    const timestamp = result.createdAt
        .toISOString()
        .replace(/[:.]/g, "-");

    return `qrcode-${timestamp}.${result.format}`;
}

// ==========================================
// PREVIEW ERROR HANDLING
// ==========================================

preview.addEventListener("error", () => {
    preview.hidden = true;
    placeholder.hidden = false;

    placeholder.textContent =
        "Unable to display this QR code. Try generating it again.";

    setStatus(
        "The QR code preview could not be displayed.",
        "error"
    );
});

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

    placeholder.textContent = "Your QR code will appear here.";
    placeholder.hidden = false;

    resultDetails.hidden = true;

    downloadButton.hidden = true;
    downloadButton.removeAttribute("href");
    downloadButton.removeAttribute("download");

    currentImageUrl = null;

    releaseUnusedImageUrls();

    setStatus("Current result cleared.", "success");

    dataInput.focus();
});

// ==========================================
// GENERATION HISTORY
// ==========================================

function renderHistory() {
    historyList.replaceChildren();

    historyEmpty.hidden = generationHistory.length > 0;

    generationHistory.forEach((result, index) => {
        const item = document.createElement("li");
        item.className = "history-entry";

        const restoreButton = document.createElement("button");

        restoreButton.type = "button";
        restoreButton.className = "history-item";

        const previewText = result.data.length > 35
            ? `${result.data.slice(0, 35)}...`
            : result.data;

        restoreButton.textContent =
            `${previewText} | ${result.format.toUpperCase()} | ${result.mode}`;

        restoreButton.setAttribute(
            "aria-label",
            `Restore QR code ${index + 1}: ${previewText}`
        );

        // Use the stable result ID rather than a captured array index.
        restoreButton.addEventListener("click", () => {
            restoreHistoryEntry(result.id);
        });

        const deleteButton = document.createElement("button");

        deleteButton.type = "button";
        deleteButton.className = "history-delete";
        deleteButton.textContent = "Delete";

        deleteButton.setAttribute(
            "aria-label",
            `Delete QR code ${index + 1} from history`
        );

        deleteButton.addEventListener("click", () => {
            deleteHistoryEntry(result.id);
        });

        item.appendChild(restoreButton);
        item.appendChild(deleteButton);

        historyList.appendChild(item);
    });

    clearHistoryButton.disabled = generationHistory.length === 0;
}

function restoreHistoryEntry(id) {
    const index = generationHistory.findIndex(
        result => result.id === id
    );

    if (index === -1) {
        return;
    }

    const [result] = generationHistory.splice(index, 1);

    generationHistory.unshift(result);

    displayResult(result);

    dataInput.value = result.data;
    updateCharacterCount();

    renderHistory();
    releaseUnusedImageUrls();

    setStatus(
        "Previous QR code restored from history.",
        "success"
    );
}

function deleteHistoryEntry(id) {
    generationHistory = generationHistory.filter(
        result => result.id !== id
    );

    renderHistory();
    releaseUnusedImageUrls();

    setStatus("History entry deleted.", "success");
}

function clearHistory() {
    generationHistory = [];

    renderHistory();
    releaseUnusedImageUrls();

    setStatus("Generation history cleared.", "success");
}

// ==========================================
// CLEAR HISTORY BUTTON
// ==========================================

clearHistoryButton.addEventListener("click", () => {
    if (isGenerating || generationHistory.length === 0) {
        return;
    }

    clearHistory();
});

// ==========================================
// LOADING AND STATUS
// ==========================================

function setLoading(isLoading) {
    isGenerating = isLoading;

    generateButton.disabled = isLoading;
    clearButton.disabled = isLoading;
    clearHistoryButton.disabled =
        isLoading || generationHistory.length === 0;

    form.setAttribute("aria-busy", String(isLoading));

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