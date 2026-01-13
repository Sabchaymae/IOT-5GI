let chart;
let originalData = [];

// ✅ Regroupement par jour avec moyenne
function groupByDay(data) {
    const grouped = {};

    data.forEach(row => {
        const d = new Date(row.dt);
        // clé par jour seulement
        const dayKey = `${String(d.getDate()).padStart(2,'0')}/${String(d.getMonth()+1).padStart(2,'0')}/${d.getFullYear()}`;

        if (!grouped[dayKey]) grouped[dayKey] = [];
        grouped[dayKey].push(row.temp);  // on push toutes les températures du jour
    });

    // Trier les jours chronologiquement
    const sortedKeys = Object.keys(grouped).sort((a, b) => {
        const [da, ma, ya] = a.split("/").map(Number);
        const [db, mb, yb] = b.split("/").map(Number);
        return new Date(ya, ma-1, da) - new Date(yb, mb-1, db);
    });

    // Calcul de la moyenne par jour
    const labels = [];
    const values = [];

    sortedKeys.forEach(k => {
        labels.push(k);
        const temps = grouped[k];
        const avg = temps.reduce((a, b) => a + b, 0) / temps.length;
        values.push(avg);
    });

    return { labels, values };
}

// 🔹 Charger l'historique
async function loadTempHistory() {
    const res = await fetch("/api");
    const json = await res.json();

    originalData = json.data;
    updateChart(originalData);
}

// 🔹 Mettre à jour le graphique
function updateChart(data) {
    const grouped = groupByDay(data);

    if (!chart) {
        chart = new Chart(document.getElementById("tempChart"), {
            type: "line",
            data: {
                labels: grouped.labels,
                datasets: [{
                    label: "Température (°C)",
                    data: grouped.values,
                    borderWidth: 2,
                    tension: 0.4,
                    pointRadius: 0
                }]
            },
            options: {
                scales: {
                    x: { grid: { display: false } },
                    y: { grid: { display: false } }
                }
            }
        });
    } else {
        chart.data.labels = grouped.labels;
        chart.data.datasets[0].data = grouped.values;
        chart.update();
    }
}

// 🔹 Filtrer par date
function applyFilter() {
    const start = document.getElementById("startDate").value;
    const end   = document.getElementById("endDate").value;
    if (!start || !end) return;

    const filtered = originalData.filter(row => {
        const d = new Date(row.dt);
        return d >= new Date(start) && d <= new Date(end + "T23:59:59");
    });

    updateChart(filtered);
}

loadTempHistory();
