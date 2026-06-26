const humidityEl = document.getElementById('humidity');
const temperatureEl = document.getElementById('temperature');
const moistureEl = document.getElementById('moisture');
const pumpStateEl = document.getElementById('pumpState');
const lastSeenEl = document.getElementById('lastSeen');
const statusPillEl = document.getElementById('status-pill');
const modeSelectEl = document.getElementById('modeSelect');
const pumpBtnEl = document.getElementById('pumpBtn');
const refreshBtnEl = document.getElementById('refreshBtn');
const historyListEl = document.getElementById('historyList');

let chart;
let pumpOn = false;

function updateUi(data) {
  humidityEl.textContent = `${data.humidity ?? '--'}%`;
  temperatureEl.textContent = `${data.temperature ?? '--'}°C`;
  moistureEl.textContent = `${data.moisture ?? '--'}`;
  pumpOn = Boolean(data.pump);
  pumpStateEl.textContent = pumpOn ? 'ON' : 'OFF';
  pumpStateEl.style.color = pumpOn ? '#33d1c9' : '#ffb347';
  pumpBtnEl.textContent = pumpOn ? 'Turn pump OFF' : 'Turn pump ON';
  modeSelectEl.value = data.mode || 'auto';
  lastSeenEl.textContent = `Last seen: ${data.lastSeen ? new Date(Number(data.lastSeen)).toLocaleString() : 'N/A'}`;
  statusPillEl.textContent = data.mode === 'auto' ? 'Auto mode' : 'Manual mode';
}

function renderHistory(items) {
  if (!items.length) {
    historyListEl.innerHTML = '<p class="small">No history data yet.</p>';
    return;
  }

  historyListEl.innerHTML = '';
  const list = document.createElement('ul');
  items.slice().reverse().forEach((entry) => {
    const li = document.createElement('li');
    li.innerHTML = `<strong>${entry.datetime || 'Unknown'}</strong><br />Humidity: ${entry.humidity}% • Temp: ${entry.temperature}°C • Moisture: ${entry.moisture}`;
    list.appendChild(li);
  });
  historyListEl.appendChild(list);
}

async function fetchData() {
  const [deviceRes, historyRes] = await Promise.all([
    fetch('/api/data'),
    fetch('/api/history')
  ]);

  const deviceData = await deviceRes.json();
  const historyData = await historyRes.json();
  updateUi(deviceData);
  renderHistory(historyData);
  renderChart(historyData, deviceData);
}

function renderChart(historyData, latestData) {
  const labels = historyData.map((entry) => entry.datetime || '');
  const humidity = historyData.map((entry) => Number(entry.humidity) || 0);
  const temperature = historyData.map((entry) => Number(entry.temperature) || 0);
  const moisture = historyData.map((entry) => Number(entry.moisture) || 0);

  if (chart) {
    chart.destroy();
  }

  const ctx = document.getElementById('sensorChart').getContext('2d');
  chart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Humidity (%)',
          data: humidity,
          borderColor: '#33d1c9',
          tension: 0.35,
          fill: false
        },
        {
          label: 'Temp (°C)',
          data: temperature,
          borderColor: '#6f7cff',
          tension: 0.35,
          fill: false
        },
        {
          label: 'Moisture',
          data: moisture,
          borderColor: '#ffb347',
          tension: 0.35,
          fill: false
        }
      ]
    },
    options: {
      responsive: true,
      animation: false,
      plugins: {
        legend: { labels: { color: '#eef4ff' } }
      },
      scales: {
        x: { ticks: { color: '#8ea3c2' } },
        y: { ticks: { color: '#8ea3c2' } }
      }
    }
  });

  if (latestData) {
    humidityEl.textContent = `${latestData.humidity ?? '--'}%`;
    temperatureEl.textContent = `${latestData.temperature ?? '--'}°C`;
    moistureEl.textContent = `${latestData.moisture ?? '--'}`;
  }
}

async function sendControl(state) {
  await fetch('/api/control', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ state, mode: modeSelectEl.value })
  });
  await fetchData();
}

pumpBtnEl.addEventListener('click', () => sendControl(!pumpOn));
refreshBtnEl.addEventListener('click', fetchData);
modeSelectEl.addEventListener('change', () => sendControl(pumpOn));

fetchData();

