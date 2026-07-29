// Historique pour les graphiques
const MAX_POINTS = 20;
let cpuData      = Array(MAX_POINTS).fill(0);
let ramData      = Array(MAX_POINTS).fill(0);
let sessionData  = Array(MAX_POINTS).fill(0);
let labels       = Array(MAX_POINTS).fill('');

// Initialisation graphique CPU/RAM
const ctxCpuRam = document.getElementById('chart-cpu-ram').getContext('2d');
const chartCpuRam = new Chart(ctxCpuRam, {
    type: 'line',
    data: {
        labels: labels,
        datasets: [
            {
                label: 'CPU %',
                data: cpuData,
                borderColor: '#ff6b35',
                backgroundColor: 'rgba(255,107,53,0.1)',
                tension: 0.4, fill: true, pointRadius: 0,
            },
            {
                label: 'RAM %',
                data: ramData,
                borderColor: '#00b4d8',
                backgroundColor: 'rgba(0,180,216,0.1)',
                tension: 0.4, fill: true, pointRadius: 0,
            }
        ]
    },
    options: {
        responsive: true,
        animation: false,
        scales: {
            y: { min: 0, max: 100, grid: { color: '#2a2d3e' }, ticks: { color: '#666' } },
            x: { grid: { color: '#2a2d3e' }, ticks: { color: '#666' } }
        },
        plugins: { legend: { labels: { color: '#999' } } }
    }
});

// Initialisation graphique Sessions
const ctxSessions = document.getElementById('chart-sessions').getContext('2d');
const chartSessions = new Chart(ctxSessions, {
    type: 'line',
    data: {
        labels: labels,
        datasets: [{
            label: 'Sessions',
            data: sessionData,
            borderColor: '#00ff88',
            backgroundColor: 'rgba(0,255,136,0.1)',
            tension: 0.4, fill: true, pointRadius: 0,
        }]
    },
    options: {
        responsive: true,
        animation: false,
        scales: {
            y: { min: 0, grid: { color: '#2a2d3e' }, ticks: { color: '#666' } },
            x: { grid: { color: '#2a2d3e' }, ticks: { color: '#666' } }
        },
        plugins: { legend: { labels: { color: '#999' } } }
    }
});

function formatBytes(bytes) {
    if (bytes >= 1048576) return (bytes / 1048576).toFixed(1) + ' MB';
    if (bytes >= 1024)    return (bytes / 1024).toFixed(1) + ' KB';
    return bytes + ' B';
}

function getGaugeClass(val) {
    if (val >= 80) return 'high';
    if (val >= 50) return 'medium';
    return 'low';
}

function updateHeure() {
    const now = new Date();
    document.getElementById('last-update').textContent =
        now.toLocaleTimeString('fr-FR');
}

// Mise à jour métriques système
async function updateSysteme() {
    try {
        const res  = await fetch('/api/systeme');
        const data = await res.json();
        const cpu  = data.cpu_usage;
        const ram  = data.ram_usage;
        const heure = new Date().toLocaleTimeString('fr-FR');

        // Cartes
        document.getElementById('cpu-value').innerHTML =
            `${cpu}<span class="card-unit">%</span>`;
        document.getElementById('ram-value').innerHTML =
            `${ram}<span class="card-unit">%</span>`;

        // Barres
        const cpuBar = document.getElementById('cpu-bar');
        cpuBar.style.width = cpu + '%';
        cpuBar.className = `gauge-fill ${getGaugeClass(cpu)}`;

        const ramBar = document.getElementById('ram-bar');
        ramBar.style.width = ram + '%';
        ramBar.className = `gauge-fill ${getGaugeClass(ram)}`;

        // Graphiques
        cpuData.push(cpu); cpuData.shift();
        ramData.push(ram); ramData.shift();
        labels.push(heure); labels.shift();

        chartCpuRam.data.labels   = [...labels];
        chartCpuRam.data.datasets[0].data = [...cpuData];
        chartCpuRam.data.datasets[1].data = [...ramData];
        chartCpuRam.update();

    } catch(e) { console.error('Erreur systeme:', e); }
}

// Mise à jour sessions
async function updateSessions() {
    try {
        const res  = await fetch('/api/sessions');
        const data = await res.json();
        const total = data.total || 0;

        document.getElementById('sessions-value').textContent = total;

        sessionData.push(total); sessionData.shift();
        chartSessions.data.labels = [...labels];
        chartSessions.data.datasets[0].data = [...sessionData];
        chartSessions.update();

    } catch(e) { console.error('Erreur sessions:', e); }
}

// Mise à jour interfaces
async function updateInterfaces() {
    try {
        const res  = await fetch('/api/interfaces');
        const data = await res.json();

        const tbody = document.getElementById('interfaces-table');
        tbody.innerHTML = '';

        let upCount = 0;
        data.forEach(iface => {
            if (iface.statut === 'UP') upCount++;
            const vlan = iface.vlan_id ? `VLAN ${iface.vlan_id}` : iface.type;
            tbody.innerHTML += `
                <tr>
                    <td><strong>${iface.nom}</strong></td>
                    <td>${iface.ip}</td>
                    <td>${vlan}</td>
                    <td class="badge-${iface.statut.toLowerCase()}">${iface.statut}</td>
                    <td>${iface.vitesse ? iface.vitesse + ' Mbps' : '--'}</td>
                    <td>${formatBytes(iface.rx_bytes)}</td>
                    <td>${formatBytes(iface.tx_bytes)}</td>
                </tr>`;
        });

        document.getElementById('interfaces-up').textContent = upCount;

    } catch(e) { console.error('Erreur interfaces:', e); }
}

// Mise à jour politiques firewall
async function updateFirewall() {
    try {
        const res  = await fetch('/api/firewall/politiques');
        const data = await res.json();

        const tbody = document.getElementById('firewall-table');
        tbody.innerHTML = '';

        data.forEach(p => {
            const action = p.action === 'accept'
                ? '<span class="badge-allow">✅ ALLOW</span>'
                : '<span class="badge-deny">❌ DENY</span>';
            tbody.innerHTML += `
                <tr>
                    <td>${p.id}</td>
                    <td>${p.nom}</td>
                    <td>${p.src_intf.join(', ')}</td>
                    <td>${p.dst_intf.join(', ')}</td>
                    <td>${action}</td>
                    <td>${p.nat === 'enable' ? '✅' : '❌'}</td>
                </tr>`;
        });

    } catch(e) { console.error('Erreur firewall:', e); }
}

// Boucle principale de rafraîchissement
async function refresh() {
    updateHeure();
    await updateSysteme();
    await updateSessions();
    await updateInterfaces();
    await updateFirewall();
}

// Lancement immédiat puis toutes les 5 secondes
refresh();
setInterval(refresh, 5000);


async function checkAlertes() {
    try {
        const res  = await fetch('/api/alertes');
        const data = await res.json();
        const badge = document.getElementById('alerte-badge');
        const count = document.getElementById('alerte-count');

        if (data.length > 0) {
            badge.style.display = 'inline-block';
            count.textContent   = data.length;
        } else {
            badge.style.display = 'none';
        }
    } catch(e) {
        console.error('Erreur alertes:', e);
    }
}

checkAlertes();
setInterval(checkAlertes, 10000);