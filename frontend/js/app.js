
const API_BASE_URL = "https://agripredictai-api.onrender.com/api";

const predictionForm = document.getElementById("predictionForm");
const predictButton = document.getElementById("predictButton");
const formError = document.getElementById("formError");
const resultSection = document.getElementById("resultSection");

// Load model information and backend status
async function loadDashboard() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const health = await response.json();

        if (!response.ok || !health.success) {
            throw new Error("Backend is not available");
        }

        document.getElementById("apiStatus").textContent = "Online";
        document.getElementById("modelName").textContent =
            health.model || "Random Forest";

        await loadModelInfo();

    } catch (error) {
        console.error("Dashboard connection error:", error);

        document.getElementById("apiStatus").textContent = "Offline";
        document.getElementById("modelName").textContent = "Unavailable";

        showError(
            "Cannot connect to the backend. Please make sure the Flask server is running on port 5000."
        );
    }
}

// Load model metrics and supported crop information
async function loadModelInfo() {
    try {
        const response = await fetch(`${API_BASE_URL}/model-info`);
        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error("Could not load model information");
        }

        const metrics = data.metrics || {};

        const r2 = Number(metrics.r2_score ?? metrics.r2);

        document.getElementById("modelAccuracy").textContent =
            Number.isFinite(r2) ? `${(r2 * 100).toFixed(2)}%` : "--";

        const crops = data.supported_crops || [];

        document.getElementById("cropCount").textContent = crops.length;

        populateSelect("cropSelect", crops, "Select a crop");

        // Optional metadata, if supplied by the API
        if (Array.isArray(data.supported_regions)) {
            populateSelect(
                "regionSelect",
                data.supported_regions,
                "Select a region"
            );
        }

        if (Array.isArray(data.supported_soil_types)) {
            populateSelect(
                "soilSelect",
                data.supported_soil_types,
                "Select soil type"
            );
        }

    } catch (error) {
        console.error("Model information error:", error);
        document.getElementById("modelAccuracy").textContent = "--";
        document.getElementById("cropCount").textContent = "--";
    }
}

// Populate dropdown options
function populateSelect(elementId, values, placeholder) {
    const select = document.getElementById(elementId);

    select.innerHTML = "";

    const firstOption = document.createElement("option");
    firstOption.value = "";
    firstOption.textContent = placeholder;
    select.appendChild(firstOption);

    values.forEach(value => {
        const option = document.createElement("option");
        option.value = value;
        option.textContent = value;
        select.appendChild(option);
    });
}

// Display errors
function showError(message) {
    formError.textContent = message;
    formError.hidden = false;
}

// Hide errors
function clearError() {
    formError.textContent = "";
    formError.hidden = true;
}

// Submit prediction request
predictionForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    clearError();
    resultSection.hidden = true;

    const formData = new FormData(predictionForm);
    const payload = {};

    for (const [key, value] of formData.entries()) {
        payload[key] = value.trim();
    }

    const numericFields = [
        "Year",
        "Temperature",
        "Rainfall",
        "Humidity",
        "pH",
        "Nitrogen",
        "Phosphorus",
        "Potassium",
        "Fertilizer",
        "Pesticide"
    ];

    for (const field of numericFields) {
        payload[field] = Number(payload[field]);

        if (!Number.isFinite(payload[field])) {
            showError(`Please enter a valid number for ${field}.`);
            return;
        }
    }

    predictButton.disabled = true;
    predictButton.textContent = "⏳ Generating Prediction...";

    try {
        const response = await fetch(`${API_BASE_URL}/predict`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || "Prediction failed.");
        }

            displayPrediction(data.prediction);

            await loadRecommendations(payload);

    } catch (error) {
        console.error("Prediction error:", error);

        showError(
            error.message ||
            "Unable to generate prediction. Check your backend connection."
        );

    } finally {
        predictButton.disabled = false;
        predictButton.innerHTML = "<span>✨</span> Predict Crop Yield";
    }
});

// Display prediction results
function displayPrediction(prediction) {
    document.getElementById("predictedYield").textContent =
        Number(prediction.predicted_yield).toLocaleString(
            "en-IN",
            { maximumFractionDigits: 2 }
        );

    document.getElementById("yieldUnit").textContent =
        prediction.yield_unit || "Source dataset units";

    const category = prediction.category || "Unknown";

    const categoryBadge = document.getElementById("yieldCategory");
    categoryBadge.textContent = category;

    const categoryColors = {
        High: "#d9f3df",
        Medium: "#fff0c7",
        Low: "#ffe0dc"
    };

    const categoryTextColors = {
        High: "#176b45",
        Medium: "#926300",
        Low: "#b83228"
    };

    categoryBadge.style.background =
        categoryColors[category] || "#e5e7eb";

    categoryBadge.style.color =
        categoryTextColors[category] || "#374151";

    document.getElementById("resultNote").textContent =
        `Prediction generated for ${prediction.crop}. ` +
        "This is a machine learning estimate based on historical dataset patterns, not a guaranteed harvest result.";

    resultSection.hidden = false;

    resultSection.scrollIntoView({
        behavior: "smooth",
        block: "center"
    });
}


// ==========================================
// CROP IMPROVEMENT RECOMMENDATIONS
// ==========================================

async function loadRecommendations(payload) {

    const recommendationSection =
        document.getElementById("recommendationSection");

    const recommendationList =
        document.getElementById("recommendationList");

    recommendationSection.hidden = false;

recommendationList.innerHTML =
    "<p>Analyzing your crop conditions...</p>";

    try {

        const response = await fetch(
            `${API_BASE_URL}/recommendations`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            }
        );

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(
                data.error || "Could not generate recommendations."
            );
        }

        document.getElementById("recommendationScore").textContent =
            `${data.recommendation_score}%`;

        document.getElementById("recommendationProgress").style.width =
            `${data.recommendation_score}%`;

        document.getElementById("recommendationSummary").textContent =
            `${data.matching_factors} of ${data.analyzed_factors} factors match historical high-yield ranges for ${data.crop}.`;

        recommendationList.innerHTML = "";

        renderRecommendationChart(data.recommendations);

               data.recommendations.forEach(item => {

            const card = document.createElement("div");
            card.className = "recommendation-item";

            // Determine status style
            let statusClass = "status-warning";
            let statusIcon = "⚠";

            if (item.status === "Within historical high-yield range") {
                statusClass = "status-good";
                statusIcon = "✓";
            } else if (item.status === "Below historical high-yield range") {
                statusClass = "status-below";
                statusIcon = "↓";
            } else if (item.status === "Above historical high-yield range") {
                statusClass = "status-above";
                statusIcon = "↑";
            }

            // Factor name
            const heading = document.createElement("h4");
            heading.textContent = item.factor;

            // Status
            const status = document.createElement("span");
            status.className = `recommendation-status ${statusClass}`;
            status.textContent = `${statusIcon} ${item.status}`;

            // User input
            const value = document.createElement("p");
            value.textContent = `Your value: ${item.input_value}`;

            // Historical range
            const range = document.createElement("p");
            range.textContent =
                `Historical range: ${item.reference_lower} – ${item.reference_upper}`;

            // Historical median
            const median = document.createElement("p");
            median.className = "recommendation-median";
            median.textContent =
                `Historical median: ${item.reference_median}`;

            // Explanation
            const message = document.createElement("p");
            message.textContent = item.message;

            card.append(
                heading,
                status,
                value,
                range,
                median,
                message
            );

            recommendationList.appendChild(card);
        });

        document.getElementById("recommendationDisclaimer").textContent =
            data.disclaimer;

        recommendationSection.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    } catch (error) {

        console.error("Recommendation error:", error);

        recommendationList.textContent =
            `Recommendation error: ${error.message}`;
    }
}


// ==========================================
// RECOMMENDATION COMPARISON CHART
// ==========================================

function renderRecommendationChart(recommendations) {

    const canvas = document.getElementById("recommendationChart");

    if (!canvas || !Array.isArray(recommendations)) {
        return;
    }

    const ctx = canvas.getContext("2d");

    const width = canvas.clientWidth;
    const rowHeight = 58;
    const height = recommendations.length * rowHeight + 35;

    const dpr = window.devicePixelRatio || 1;

    canvas.width = width * dpr;
    canvas.height = height * dpr;

    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    canvas.style.height = `${height}px`;

    ctx.clearRect(0, 0, width, height);

    const left = width < 500 ? 95 : 125;
    const right = 25;
    const chartWidth = width - left - right;

    recommendations.forEach((item, index) => {

        const y = index * rowHeight + 25;

        const lower = Number(item.reference_lower);
        const median = Number(item.reference_median);
        const upper = Number(item.reference_upper);
        const input = Number(item.input_value);

        const values = [lower, median, upper, input];

        const minValue = Math.min(...values);
        const maxValue = Math.max(...values);

        const padding = (maxValue - minValue || 1) * 0.15;

        const domainMin = minValue - padding;
        const domainMax = maxValue + padding;

        const position = value =>
            left + ((value - domainMin) / (domainMax - domainMin)) * chartWidth;

        // Factor label
        ctx.fillStyle = "#244c30";
        ctx.font = "bold 12px Arial";
        ctx.textAlign = "left";
        ctx.fillText(item.factor, 8, y + 4);

        // Reference range line
        ctx.strokeStyle = "#239653";
        ctx.lineWidth = 8;
        ctx.lineCap = "round";

        ctx.beginPath();
        ctx.moveTo(position(lower), y);
        ctx.lineTo(position(upper), y);
        ctx.stroke();

        // Historical median marker
        ctx.fillStyle = "#176b45";
        ctx.beginPath();
        ctx.arc(position(median), y, 5, 0, Math.PI * 2);
        ctx.fill();

        // User input marker
        ctx.fillStyle = "#e07824";
        ctx.beginPath();
        ctx.arc(position(input), y, 7, 0, Math.PI * 2);
        ctx.fill();

        // Input value label
        ctx.fillStyle = "#526257";
        ctx.font = "11px Arial";
        ctx.textAlign = "center";
        ctx.fillText(
            `Input: ${input}`,
            position(input),
            y + 20
        );

    });

}


// Initialize dashboard
loadDashboard();
