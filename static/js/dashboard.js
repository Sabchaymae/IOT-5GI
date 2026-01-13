async function loadLatestData() {
    try {
        const response = await fetch('/latest/');
        if (!response.ok) throw new Error("Erreur réseau");
        const data = await response.json();

        // 1. Mise à jour Température et Humidité
        const tempEl = document.getElementById('temp');
        const humEl = document.getElementById('hum');
        if (tempEl) tempEl.textContent = parseFloat(data.temperature).toFixed(1) + " °C";
        if (humEl) humEl.textContent = parseFloat(data.humidity).toFixed(1) + " %";

        // 2. Gestion de l'alerte et affichage des blocs
        const badge = document.getElementById('incident-badge');
        const details = document.getElementById('incident-details');

        if (!data.incident_start) {
            if (badge) { badge.className = "badge ok"; badge.textContent = "SITUATION NORMALE"; }
            if (details) details.classList.add('hidden');
        } else {
            if (badge) { badge.className = "badge alert"; badge.textContent = "ALERTE EN COURS"; }
            if (details) details.classList.remove('hidden');

            const start = new Date(data.incident_start);
            const diffMinutes = Math.floor((new Date() - start) / 60000);

            const durationEl = document.getElementById('incident-duration');
            if (durationEl) durationEl.textContent = Math.max(0, diffMinutes);

            // Affichage des blocs selon le temps écoulé
            const op2 = document.getElementById('op2_box');
            const op3 = document.getElementById('op3_box');
            if (op2) op2.classList.toggle('hidden', diffMinutes < 20);
            if (op3) op3.classList.toggle('hidden', diffMinutes < 40);

            // --- MISE À JOUR DES COMMENTAIRES ---
            if (data.comments) {
                const c1 = document.getElementById('op1_comment');
                const c2 = document.getElementById('op2_comment');
                const c3 = document.getElementById('op3_comment');

                // On injecte les valeurs reçues du JSON
                if (c1) c1.value = data.comments.n1 || "";
                if (c2) c2.value = data.comments.n2 || "";
                if (c3) c3.value = data.comments.n3 || "";
            }
        }
    } catch (error) {
        console.error("Erreur de rafraîchissement :", error);
    }
}
function validerIntervention(niveau) {
    const comment = document.getElementById(`op${niveau}_comment`)?.value;
    const ack = document.getElementById(`op${niveau}_ack`)?.checked;

    if (!ack) {
        alert("Veuillez cocher l'accusé de réception.");
        return;
    }

    fetch('/valider_intervention/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({
            niveau: niveau,
            commentaire: comment
        })
    })
    .then(response => response.json())
    .then(data => {
        alert("Intervention enregistrée ✅");
    })
    .catch(error => {
        console.error("Erreur :", error);
        alert("Erreur lors de l'enregistrement ❌");
    });
}
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let cookie of cookies) {
            cookie = cookie.trim();
            if (cookie.startsWith(name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Lancement automatique
setInterval(loadLatestData, 50000);
loadLatestData();