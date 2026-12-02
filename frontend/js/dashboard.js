
const totalScans = document.getElementById("totalScans");
const freshCount = document.getElementById("freshCount");
const moderateCount = document.getElementById("moderateCount");
const spoiledCount = document.getElementById("spoiledCount");

const freshPercentage = document.getElementById("freshPercentage");
const moderatePercentage = document.getElementById("moderatePercentage");
const spoiledPercentage = document.getElementById("spoiledPercentage");

const historyTable = document.getElementById("historyTable");
const clearHistoryButton = document.getElementById("clearHistory");

const historySearch = document.getElementById("historySearch");
const freshnessFilter = document.getElementById("freshnessFilter");
const sortOrder = document.getElementById("sortOrder");
const resetFilters = document.getElementById("resetFilters");
const matchingCount = document.getElementById("matchingCount");

let freshnessChart = null;
let allScans = [];

function loadDashboard() {
    fetch("/api/history")
        .then(response => {
            if (!response.ok) {
                throw new Error("Unable to load scan history.");
            }

            return response.json();
        })
        .then(data => {
            if (data.status !== "success") {
                throw new Error(data.message || "Failed to load dashboard.");
            }

            allScans = data.history || [];

            updateStatistics(allScans);
            updateChart(allScans);
            applyFilters();
        })
        .catch(error => {
            console.error("Dashboard error:", error);

            allScans = [];

            updateStatistics([]);
            updateChart([]);
            applyFilters();

            historyTable.innerHTML = `
                <tr>
                    <td colspan="4" class="empty-history">
                        Unable to load scan history.
                    </td>
                </tr>
            `;
        });
}

function updateStatistics(scans) {
    const total = scans.length;

    const fresh = scans.filter(
        scan => scan.prediction === "Fresh"
    ).length;

    const moderate = scans.filter(
        scan => scan.prediction === "Mild"
    ).length;

    const spoiled = scans.filter(
        scan => scan.prediction === "Rotten"
    ).length;

    totalScans.textContent = total;
    freshCount.textContent = fresh;
    moderateCount.textContent = moderate;
    spoiledCount.textContent = spoiled;

    freshPercentage.textContent =
        total ? `${((fresh / total) * 100).toFixed(1)}%` : "0%";

    moderatePercentage.textContent =
        total ? `${((moderate / total) * 100).toFixed(1)}%` : "0%";

    spoiledPercentage.textContent =
        total ? `${((spoiled / total) * 100).toFixed(1)}%` : "0%";
}

function updateChart(scans) {
    const chartCanvas = document.getElementById("freshnessChart");

    if (!chartCanvas || typeof Chart === "undefined") {
        return;
    }

    const fresh = scans.filter(
        scan => scan.prediction === "Fresh"
    ).length;

    const moderate = scans.filter(
        scan => scan.prediction === "Mild"
    ).length;

    const spoiled = scans.filter(
        scan => scan.prediction === "Rotten"
    ).length;

    if (freshnessChart) {
        freshnessChart.destroy();
    }

    freshnessChart = new Chart(chartCanvas, {
        type: "doughnut",

        data: {
            labels: ["Fresh", "Moderately Fresh", "Spoiled"],

            datasets: [{
                data: [fresh, moderate, spoiled],

                backgroundColor: [
                    "#198754",
                    "#f0ad4e",
                    "#dc3545"
                ],

                borderWidth: 0,
                hoverOffset: 6
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            cutout: "65%",

            plugins: {
                legend: {
                    position: "bottom"
                }
            }
        }
    });
}

function getFreshnessLabel(prediction) {
    const labels = {
        Fresh: "Fresh",
        Mild: "Moderately Fresh",
        Rotten: "Spoiled"
    };

    return labels[prediction] || prediction;
}

function formatDate(dateValue) {
    if (!dateValue) {
        return "N/A";
    }

    const date = new Date(
        dateValue.replace(" ", "T") + "Z"
    );

    if (Number.isNaN(date.getTime())) {
        return dateValue;
    }

    return date.toLocaleString();
}

function applyFilters() {
    const searchValue = historySearch.value.trim().toLowerCase();
    const selectedFreshness = freshnessFilter.value;
    const selectedSort = sortOrder.value;

    let filteredScans = allScans.filter(scan => {
        const imageName = (scan.image_name || "").toLowerCase();

        const matchesSearch = imageName.includes(searchValue);

        const matchesFreshness =
            selectedFreshness === "all" ||
            scan.prediction.toLowerCase() === selectedFreshness;

        return matchesSearch && matchesFreshness;
    });

    filteredScans.sort((a, b) => {
        const dateA = new Date(
            (a.created_at || "").replace(" ", "T") + "Z"
        ).getTime();

        const dateB = new Date(
            (b.created_at || "").replace(" ", "T") + "Z"
        ).getTime();

        return selectedSort === "oldest"
            ? dateA - dateB
            : dateB - dateA;
    });

    updateHistory(filteredScans);

    matchingCount.textContent =
        `Showing ${filteredScans.length} of ${allScans.length} scans`;
}

function updateHistory(scans) {
    historyTable.innerHTML = "";

    if (scans.length === 0) {
        const message =
            allScans.length === 0
                ? "No scan history available yet."
                : "No scans match your selected filters.";

        historyTable.innerHTML = `
            <tr>
                <td colspan="4" class="empty-history">
                    ${message}
                </td>
            </tr>
        `;

        return;
    }

    scans.forEach(scan => {
        const row = document.createElement("tr");

        const imageCell = document.createElement("td");
        imageCell.textContent = scan.image_name || "Unknown image";

        const freshnessCell = document.createElement("td");
        freshnessCell.textContent = getFreshnessLabel(scan.prediction);

        const confidenceCell = document.createElement("td");
        confidenceCell.textContent =
            `${Number(scan.confidence).toFixed(1)}%`;

        const dateCell = document.createElement("td");
        dateCell.textContent = formatDate(scan.created_at);

        row.append(
            imageCell,
            freshnessCell,
            confidenceCell,
            dateCell
        );

        historyTable.appendChild(row);
    });
}

function resetHistoryFilters() {
    historySearch.value = "";
    freshnessFilter.value = "all";
    sortOrder.value = "newest";

    applyFilters();
}

function clearHistory() {
    const confirmed = confirm(
        "Are you sure you want to delete all scan history?"
    );

    if (!confirmed) {
        return;
    }

    clearHistoryButton.disabled = true;
    clearHistoryButton.textContent = "Clearing...";

    fetch("/api/history", {
        method: "DELETE"
    })
        .then(response => {
            if (!response.ok) {
                throw new Error("Failed to clear history.");
            }

            return response.json();
        })
        .then(data => {
            if (data.status !== "success") {
                throw new Error(data.message || "Unable to clear history.");
            }

            historySearch.value = "";
            freshnessFilter.value = "all";
            sortOrder.value = "newest";

            loadDashboard();

            alert("Scan history cleared successfully.");
        })
        .catch(error => {
            console.error("Clear history error:", error);
            alert(error.message);
        })
        .finally(() => {
            clearHistoryButton.disabled = false;
            clearHistoryButton.textContent = "Clear History";
        });
}

historySearch.addEventListener("input", applyFilters);
freshnessFilter.addEventListener("change", applyFilters);
sortOrder.addEventListener("change", applyFilters);
resetFilters.addEventListener("click", resetHistoryFilters);

clearHistoryButton.addEventListener("click", clearHistory);

loadDashboard();
