let chart;
let originalData = [];

// 🔹 Regrouper les données par JOUR (moyenne)
function groupByDay(data) {
    const grouped = {};

    data.forEach(row => {
        const day = new Date(row.dt).toLocaleDateString("fr-FR");

        if (!grouped[day]) {
            grouped[day] = [];
        }
        grouped[day].push(row.hum);
    });

    return {
        labels: Object.keys(grouped),
        values: Object.values(grouped).map(vals =>
            vals.reduce((a, b) => a + b, 0) / vals.length
        )
    };
}

async function loadHumHistory() {
    const res = await fetch("/api");
    const json = await res.json();

    originalData = json.data;

    const grouped = groupByDay(originalData);
    drawChart(grouped);
}

function drawChart(grouped) {
    const ctx = document.getElementById("humChart");

    chart = new Chart(ctx, {
        type: "line",
        data: {
            labels: grouped.labels,
            datasets: [{
                label: "Humidité (%)",
                data: grouped.values,
                borderWidth: 2,
                tension: 0.4,
                pointRadius: 0,        // ❌ pas de points
            }]
        },
        options: {
            scales: {
                x: {
                    grid: { display: false }
                },
                y: {
                    grid: { display: false }
                }
            }
        }
    });
}

// 🔹 Filtre par date
function applyFilter() {
    const start = document.getElementById("startDate").value;
    const end   = document.getElementById("endDate").value;

    if (!start || !end) return;

    const filtered = originalData.filter(row => {
        const d = new Date(row.dt);
        return d >= new Date(start) && d <= new Date(end);
    });

    const grouped = groupByDay(filtered);

    chart.data.labels = grouped.labels;
    chart.data.datasets[0].data = grouped.values;
    chart.update();
}

loadHumHistory();
