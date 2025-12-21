const ctx = document.getElementById('dhtChart').getContext('2d');
let chart;

function formatDate(date) {
  return date.toISOString().split('T')[0];
}

async function fetchData(start=null, end=null) {
  const statusEl = document.getElementById('status');
  statusEl.textContent = "Chargement...";
  try {
    let url = "/chart/history/";  // <-- endpoint correct

    if(!start && !end) {
      const today = new Date();
      start = formatDate(today) + "T00:00:00";
      end = formatDate(today) + "T23:59:59";
    }

    url += `?start=${encodeURIComponent(start)}&end=${encodeURIComponent(end)}`;

    const res = await fetch(url);
    if(!res.ok) throw new Error(`Erreur ${res.status}`);
    const data = await res.json();

    const labels = data.map(item => new Date(item.timestamp).toLocaleTimeString());
    const tempData = data.map(item => item.temperature);
    const humData = data.map(item => item.humidity);

    if(chart) chart.destroy();

    chart = new Chart(ctx, {
      type: 'line',
      data: {
        labels,
        datasets: [
          {
            label: 'Température (°C)',
            data: tempData,
            borderColor: '#e74c3c',
            backgroundColor: '#e74c3c33',
            tension: 0.3
          },
          {
            label: 'Humidité (%)',
            data: humData,
            borderColor: '#3498db',
            backgroundColor: '#3498db33',
            tension: 0.3
          }
        ]
      },
     options: {
    scales: {
        x: {
            grid: {
                display: false   // ❌ supprime le quadrillage horizontal
            }
        },
        y: {
            grid: {
                display: false   // ❌ supprime le quadrillage vertical
            }
        }
    }
}

    });

    statusEl.textContent = "Graphique mis à jour.";
  } catch (err) {
    console.error(err);
    statusEl.textContent = "Erreur : " + err.message;
  }
}

// Filtrer par date via le bouton
document.getElementById('filterBtn').addEventListener('click', () => {
  const start = document.getElementById('start').value;
  const end = document.getElementById('end').value;
  fetchData(start, end);
});

// Chargement initial : données du jour
fetchData();
