const form = document.getElementById("prediction-form");
const btn = document.getElementById("predict-btn");
const resultDiv = document.getElementById("result");

const DEFAULT_VALUES = {
    age: "54", sex: "1", cp: "0", trestbps: "130", chol: "250",
    fbs: "0", restecg: "0", thalach: "150", exang: "0",
    oldpeak: "1.0", slope: "0", ca: "0", thal: "1",
};

function loadPreset(name) {
    const profile = window.SAMPLE_PROFILES[name];
    if (!profile) return;

    Object.entries(profile).forEach(([key, value]) => {
        const field = document.getElementById(key);
        if (field) field.value = value;
    });
}

function resetForm() {
    Object.entries(DEFAULT_VALUES).forEach(([key, value]) => {
        const field = document.getElementById(key);
        if (field) field.value = value;
    });
    resultDiv.classList.add("hidden");
}

async function loadModelStats() {
    try {
        const response = await fetch("/model-info");
        if (!response.ok) return;

        const info = await response.json();
        const metrics = info.metrics || {};

        if (metrics.accuracy != null) {
            document.getElementById("stat-accuracy").textContent =
                (metrics.accuracy * 100).toFixed(1) + "%";
        }
        if (metrics.roc_auc != null) {
            document.getElementById("stat-auc").textContent =
                metrics.roc_auc.toFixed(3);
        }
    } catch {
        /* stats are optional */
    }
}

function showResult(result) {
    const riskClass = result.risk_class || "low";
    const icons = { low: "💚", moderate: "⚡", high: "⚠️" };

    resultDiv.classList.remove("hidden", "risk-low", "risk-moderate", "risk-high");
    resultDiv.classList.add(`risk-${riskClass}`);

    document.getElementById("result-icon").textContent = icons[riskClass] || "📊";

    const badge = document.getElementById("risk-badge");
    badge.textContent = `${result.risk_level} Risk`;
    badge.className = `risk-badge ${riskClass}`;

    document.getElementById("result-label").textContent = result.label;
    document.getElementById("result-confidence").textContent =
        `Model confidence: ${result.confidence}%`;

    document.getElementById("bar-no").style.width = result.probability_no_disease + "%";
    document.getElementById("bar-yes").style.width = result.probability_disease + "%";
    document.getElementById("prob-no").textContent = result.probability_no_disease + "%";
    document.getElementById("prob-yes").textContent = result.probability_disease + "%";

    const recSection = document.getElementById("recommendations");
    const recList = document.getElementById("rec-list");
    recList.innerHTML = "";

    if (result.recommendations && result.recommendations.length) {
        result.recommendations.forEach((tip) => {
            const li = document.createElement("li");
            li.textContent = tip;
            recList.appendChild(li);
        });
        recSection.classList.remove("hidden");
    } else {
        recSection.classList.add("hidden");
    }

    const factorsSection = document.getElementById("key-factors");
    const factorsList = document.getElementById("factors-list");
    factorsList.innerHTML = "";

    if (result.key_factors && result.key_factors.length) {
        result.key_factors.forEach((f) => {
            const chip = document.createElement("div");
            chip.className = "factor-chip";
            chip.innerHTML = `<strong>${f.label}</strong> — value: ${f.value}`;
            factorsList.appendChild(chip);
        });
        factorsSection.classList.remove("hidden");
    } else {
        factorsSection.classList.add("hidden");
    }

    resultDiv.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

form.addEventListener("submit", async (e) => {
    e.preventDefault();

    btn.disabled = true;
    btn.textContent = "Analyzing...";

    const formData = new FormData(form);
    const data = {};
    formData.forEach((value, key) => {
        data[key] = value;
    });

    try {
        const response = await fetch("/predict", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data),
        });

        const result = await response.json();

        if (!response.ok) {
            alert(result.error || "Prediction failed");
            return;
        }

        showResult(result);
    } catch {
        alert("Network error. Is the Flask server running?");
    } finally {
        btn.disabled = false;
        btn.textContent = "Analyze Risk";
    }
});

document.querySelectorAll(".preset-btn").forEach((presetBtn) => {
    presetBtn.addEventListener("click", () => {
        loadPreset(presetBtn.dataset.preset);
    });
});

document.getElementById("reset-btn").addEventListener("click", resetForm);

loadModelStats();
