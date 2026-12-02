
const fruitImage = document.getElementById("fruitImage");
const uploadArea = document.getElementById("uploadArea");
const previewContainer = document.getElementById("previewContainer");
const imagePreview = document.getElementById("imagePreview");
const fileName = document.getElementById("fileName");
const removeImage = document.getElementById("removeImage");
const analyzeButton = document.getElementById("analyzeButton");
const uploadMessage = document.getElementById("uploadMessage");

const resultPlaceholder = document.getElementById("resultPlaceholder");
const loadingContainer = document.getElementById("loadingContainer");
const predictionResult = document.getElementById("predictionResult");

const fruitName = document.getElementById("fruitName");
const freshnessCategory = document.getElementById("freshnessCategory");
const confidenceScore = document.getElementById("confidenceScore");
const storageAdvice = document.getElementById("storageAdvice");

let selectedFile = null;
let previewURL = null;
let isAnalyzing = false;

const MAX_FILE_SIZE = 5 * 1024 * 1024;
const ALLOWED_TYPES = ["image/jpeg", "image/png"];

function showMessage(message, color = "#dc3545") {
    if (!uploadMessage) return;

    uploadMessage.textContent = message;
    uploadMessage.style.color = color;
}

async function readApiResponse(response) {
    let data;

    try {
        data = await response.json();
    } catch {
        throw new Error(
            `The server returned an invalid response (HTTP ${response.status}).`
        );
    }

    if (data.status === "rejected") {
        return {
            rejected: true,
            message: data.message || "This image does not appear to contain a fruit.",
            confidence: data.fruit_confidence
        };
    }

    if (!response.ok || data.status !== "success") {
        throw new Error(
            data.message || `Request failed with HTTP ${response.status}.`
        );
    }

    if (!data.result || !data.result.prediction) {
        throw new Error("The server returned an incomplete prediction.");
    }

    return {
        rejected: false,
        result: data.result,
        scanId: data.scan_id
    };
}

function showFruitRejection(message, confidence) {
    let rejectionContainer = document.getElementById("fruitRejection");

    if (!rejectionContainer) {
        rejectionContainer = document.createElement("div");
        rejectionContainer.id = "fruitRejection";
        rejectionContainer.className = "fruit-rejection";
        rejectionContainer.setAttribute("role", "alert");

        const heading = document.createElement("h3");
        heading.textContent = "Image Rejected";

        const description = document.createElement("p");
        description.id = "fruitRejectionMessage";

        const confidenceText = document.createElement("p");
        confidenceText.id = "fruitRejectionConfidence";

        rejectionContainer.append(
            heading,
            description,
            confidenceText
        );

        resultPlaceholder.parentNode.insertBefore(
            rejectionContainer,
            resultPlaceholder.nextSibling
        );
    }

    document.getElementById("fruitRejectionMessage").textContent =
        message || "This image does not appear to contain a fruit.";

    const confidenceText = document.getElementById("fruitRejectionConfidence");

    if (
        confidence !== undefined &&
        confidence !== null &&
        Number.isFinite(Number(confidence))
    ) {
        confidenceText.textContent =
            `Non-fruit detection confidence: ${Number(confidence).toFixed(2)}%`;

        confidenceText.hidden = false;
    } else {
        confidenceText.textContent = "";
        confidenceText.hidden = true;
    }

    rejectionContainer.hidden = false;
    resultPlaceholder.hidden = true;
    predictionResult.hidden = true;
}

function hideFruitRejection() {
    const rejectionContainer = document.getElementById("fruitRejection");

    if (rejectionContainer) {
        rejectionContainer.hidden = true;
    }
}

function resetPredictionDisplay() {
    predictionResult.hidden = true;
    loadingContainer.hidden = true;
    resultPlaceholder.hidden = false;

    hideFruitRejection();
}

function handleFile(file) {
    if (!file || isAnalyzing) return;

    if (!ALLOWED_TYPES.includes(file.type)) {
        showMessage("Invalid file! Please select JPG, JPEG or PNG.");
        return;
    }

    if (file.size > MAX_FILE_SIZE) {
        showMessage("File is too large! Maximum size is 5 MB.");
        return;
    }

    selectedFile = file;

    if (previewURL) {
        URL.revokeObjectURL(previewURL);
    }

    previewURL = URL.createObjectURL(file);

    imagePreview.src = previewURL;
    imagePreview.alt = file.name;
    fileName.textContent = file.name;

    previewContainer.hidden = false;
    analyzeButton.disabled = false;

    resetPredictionDisplay();

    showMessage("Image uploaded successfully!", "#198754");
}

fruitImage.addEventListener("change", function () {
    handleFile(this.files[0]);
});

uploadArea.addEventListener("dragover", function (event) {
    event.preventDefault();
    uploadArea.classList.add("drag-over");
});

uploadArea.addEventListener("dragleave", function () {
    uploadArea.classList.remove("drag-over");
});

uploadArea.addEventListener("drop", function (event) {
    event.preventDefault();
    uploadArea.classList.remove("drag-over");

    const file = event.dataTransfer.files[0];

    if (file) {
        handleFile(file);
    }
});

removeImage.addEventListener("click", function () {
    if (isAnalyzing) return;

    selectedFile = null;
    fruitImage.value = "";

    imagePreview.src = "";
    fileName.textContent = "";

    previewContainer.hidden = true;
    analyzeButton.disabled = true;

    resetPredictionDisplay();

    if (previewURL) {
        URL.revokeObjectURL(previewURL);
        previewURL = null;
    }

    showMessage("Image removed.", "#667085");
});

function getStorageAdvice(prediction) {
    const advice = {
        Fresh: "Your fruit is classified as fresh. Store it under suitable conditions. Refrigerate when appropriate for the fruit type and avoid excess moisture.",

        Mild: "Your fruit shows signs of reduced freshness. Consume it soon if it is otherwise safe. Inspect for mould, unusual odour and texture changes.",

        Rotten: "Your fruit is classified as spoiled. Do not consume it. Dispose of it safely."
    };

    return advice[prediction] || "No storage recommendation is available.";
}

function updateFreshnessBadge(prediction) {
    const categoryClasses = {
        Fresh: "fresh",
        Mild: "mild",
        Rotten: "rotten"
    };

    freshnessCategory.className = "freshness-badge";

    const statusClass = categoryClasses[prediction];

    if (statusClass) {
        freshnessCategory.classList.add(statusClass);
    }

    freshnessCategory.textContent = prediction;
}

function createConfidenceMeter() {
    let meter = document.getElementById("confidenceMeter");

    if (meter) return meter;

    meter = document.createElement("div");
    meter.id = "confidenceMeter";
    meter.className = "confidence-meter";

    const label = document.createElement("div");
    label.className = "confidence-meter-label";

    const labelText = document.createElement("span");
    labelText.textContent = "Model Confidence";

    const value = document.createElement("span");
    value.id = "confidenceValue";
    value.textContent = "0.00%";

    label.append(labelText, value);

    const track = document.createElement("div");
    track.className = "confidence-track";

    const fill = document.createElement("div");
    fill.id = "confidenceFill";
    fill.className = "confidence-fill";

    track.appendChild(fill);
    meter.append(label, track);

    confidenceScore.after(meter);

    return meter;
}

function updateConfidenceMeter(confidence) {
    createConfidenceMeter();

    const confidenceValue = document.getElementById("confidenceValue");
    const confidenceFill = document.getElementById("confidenceFill");

    const value = Number.isFinite(confidence)
        ? Math.min(100, Math.max(0, confidence))
        : 0;

    confidenceValue.textContent = `${value.toFixed(2)}%`;

    confidenceFill.style.width = "0%";

    requestAnimationFrame(() => {
        confidenceFill.style.width = `${value}%`;
    });
}

function createProbabilityBreakdown() {
    const container = document.createElement("div");
    container.id = "probabilityBreakdown";
    container.className = "probability-breakdown";

    const heading = document.createElement("h4");
    heading.className = "probability-heading";
    heading.textContent = "Probability Breakdown";

    container.appendChild(heading);

    const categories = [
        { name: "Fresh", className: "fresh" },
        { name: "Mild", className: "mild" },
        { name: "Rotten", className: "rotten" }
    ];

    categories.forEach(category => {
        const row = document.createElement("div");
        row.className = "probability-row";

        const labelContainer = document.createElement("div");
        labelContainer.className = "probability-label";

        const label = document.createElement("span");
        label.textContent = category.name;

        const percentage = document.createElement("span");
        percentage.className = "probability-value";
        percentage.textContent = "0.00%";

        labelContainer.append(label, percentage);

        const track = document.createElement("div");
        track.className = "probability-track";

        const fill = document.createElement("div");
        fill.className = `probability-fill ${category.className}`;

        track.appendChild(fill);
        row.append(labelContainer, track);

        container.appendChild(row);
    });

    return container;
}

function updateProbabilityBreakdown(probabilities) {
    let container = document.getElementById("probabilityBreakdown");

    if (!container) {
        container = createProbabilityBreakdown();

        const confidenceMeter = document.getElementById("confidenceMeter");
        confidenceMeter.after(container);
    }

    const categories = ["Fresh", "Mild", "Rotten"];

    categories.forEach((category, index) => {
        const rawValue = Number(probabilities[category] ?? 0);

        const value = Number.isFinite(rawValue)
            ? Math.min(100, Math.max(0, rawValue))
            : 0;

        const row = container.querySelectorAll(".probability-row")[index];

        const percentage = row.querySelector(".probability-value");
        const fill = row.querySelector(".probability-fill");

        percentage.textContent = `${value.toFixed(2)}%`;

        fill.style.width = "0%";

        requestAnimationFrame(() => {
            fill.style.width = `${value}%`;
        });
    });
}

function displayPrediction(result, scanId) {
    if (result.is_fruit === false) {
        showFruitRejection(
            "This image does not appear to contain a fruit.",
            result.fruit_confidence
        );

        return;
    }

    const prediction = result.prediction;
    const rawConfidence = Number(result.confidence);

    const confidence = Number.isFinite(rawConfidence)
        ? Math.min(100, Math.max(0, rawConfidence))
        : 0;

    hideFruitRejection();

    fruitName.textContent = "Freshness Analysis";

    updateFreshnessBadge(prediction);

    confidenceScore.textContent =
        `Confidence: ${confidence.toFixed(2)}%`;

    updateConfidenceMeter(confidence);

    storageAdvice.textContent = getStorageAdvice(prediction);

    updateProbabilityBreakdown(result.probabilities || {});

    let scanIdText = document.getElementById("scanId");

    if (!scanIdText) {
        scanIdText = document.createElement("p");
        scanIdText.id = "scanId";
        scanIdText.className = "scan-id";

        document.getElementById("probabilityBreakdown").after(scanIdText);
    }

    scanIdText.textContent = scanId !== undefined && scanId !== null
        ? `Scan ID: ${scanId}`
        : "Scan ID: Not available";

    predictionResult.hidden = false;
    resultPlaceholder.hidden = true;
}

analyzeButton.addEventListener("click", async function () {
    if (!selectedFile || isAnalyzing) return;

    isAnalyzing = true;
    analyzeButton.disabled = true;

    const formData = new FormData();
    formData.append("image", selectedFile);

    loadingContainer.hidden = false;
    predictionResult.hidden = true;
    resultPlaceholder.hidden = true;

    hideFruitRejection();

    showMessage("Sending image to AI model...", "#198754");

    try {
        const response = await fetch("/api/predict", {
            method: "POST",
            body: formData
        });

        const data = await readApiResponse(response);

        loadingContainer.hidden = true;

        if (data.rejected) {
            showFruitRejection(
                data.message,
                data.confidence
            );

            showMessage(
                "Image rejected. Please upload a fruit image.",
                "#dc3545"
            );

            return;
        }

        displayPrediction(data.result, data.scanId);

        showMessage("AI prediction completed successfully!", "#198754");

    } catch (error) {
        console.error("Prediction error:", error);

        loadingContainer.hidden = true;
        predictionResult.hidden = true;
        resultPlaceholder.hidden = false;

        showMessage(
            error.message || "Unable to connect to the prediction server."
        );

    } finally {
        isAnalyzing = false;
        analyzeButton.disabled = !selectedFile;
    }
});

window.addEventListener("pagehide", function () {
    if (previewURL) {
        URL.revokeObjectURL(previewURL);
        previewURL = null;
    }
});
