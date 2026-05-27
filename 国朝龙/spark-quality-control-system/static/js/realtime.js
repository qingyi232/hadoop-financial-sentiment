let priceChart = null;
let volumeChart = null;
let anomalyChart = null;

document.addEventListener('DOMContentLoaded', function() {
    initCharts();
    loadData();
    setInterval(loadData, 10000);
});

function initCharts() {
    const priceCtx = document.getElementById('priceChart').getContext('2d');
    priceChart = new Chart(priceCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: []
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'top'
                }
            },
            scales: {
                y: {
                    beginAtZero: false
                }
            }
        }
    });

    const volumeCtx = document.getElementById('volumeChart').getContext('2d');
    volumeChart = new Chart(volumeCtx, {
        type: 'bar',
        data: {
            labels: [],
            datasets: []
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'top'
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });

    const anomalyCtx = document.getElementById('anomalyChart').getContext('2d');
    anomalyChart = new Chart(anomalyCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: '价格波动',
                data: [],
                borderColor: '#2196F3',
                backgroundColor: 'rgba(33, 150, 243, 0.1)',
                fill: true,
                tension: 0.4
            }, {
                label: '异常阈值',
                data: [],
                borderColor: '#f44336',
                borderDash: [5, 5],
                fill: false
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'top'
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

async function loadData() {
    try {
        await Promise.all([
            loadRealtimeMarket(),
            loadRealtimeAlerts(),
            loadAnomalyData()
        ]);
    } catch (error) {
        console.error('加载数据失败:', error);
    }
}

async function loadRealtimeMarket() {
    try {
        const response = await fetch('/api/realtime-prices');
        const data = await response.json();
        
        const marketDiv = document.getElementById('realtimeMarket');
        if (Array.isArray(data) && data.length > 0) {
            marketDiv.innerHTML = data.map(item => `
                <div class="stock-item">
                    <span class="stock-code">${item.stock_code}</span>
                    <span class="stock-price">${item.price.toFixed(2)}</span>
                    <span class="stock-change ${item.change_percent >= 0 ? 'positive' : 'negative'}">
                        ${item.change_percent >= 0 ? '+' : ''}${item.change_percent.toFixed(2)}%
                    </span>
                    <span class="stock-volume">${(item.volume / 10000).toFixed(2)}万</span>
                </div>
            `).join('');
            
            updatePriceChart(data);
            updateVolumeChart(data);
        }
    } catch (error) {
        console.error('加载实时行情失败:', error);
    }
}

async function loadRealtimeAlerts() {
    try {
        const response = await fetch('/api/alerts');
        const alerts = await response.json();
        
        const alertsDiv = document.getElementById('realtimeAlerts');
        if (alerts.length > 0) {
            alertsDiv.innerHTML = alerts.slice(0, 20).map(alert => `
                <div class="alert-item ${alert.severity}">
                    <span class="alert-type">${alert.type}</span>
                    <span class="alert-message">${alert.message}</span>
                    <span class="alert-time">${formatTime(alert.timestamp)}</span>
                </div>
            `).join('');
        } else {
            alertsDiv.innerHTML = '<p>暂无实时预警</p>';
        }
    } catch (error) {
        console.error('加载实时预警失败:', error);
    }
}

async function loadAnomalyData() {
    try {
        const response = await fetch('/api/realtime/alerts');
        const alerts = await response.json();
        
        const priceAlerts = alerts.filter(a => a.type === 'price_anomaly');
        
        if (priceAlerts.length > 0) {
            const labels = priceAlerts.map(a => {
                const date = new Date(a.timestamp);
                return `${date.getHours()}:${date.getMinutes().toString().padStart(2, '0')}`;
            });
            
            const changePercents = priceAlerts.map(a => a.change_percent);
            const threshold = priceAlerts.map(() => 2.0);
            
            anomalyChart.data.labels = labels;
            anomalyChart.data.datasets[0].data = changePercents;
            anomalyChart.data.datasets[1].data = threshold;
            anomalyChart.update();
        }
    } catch (error) {
        console.error('加载异常数据失败:', error);
    }
}

function updatePriceChart(data) {
    const stockCodes = [...new Set(data.map(item => item.stock_code))];
    const colors = ['#2196F3', '#4CAF50', '#FF9800', '#f44336', '#9C27B0'];
    
    priceChart.data.labels = stockCodes;
    priceChart.data.datasets = stockCodes.map((code, index) => ({
        label: code,
        data: data.filter(item => item.stock_code === code).map(item => item.price),
        borderColor: colors[index % colors.length],
        backgroundColor: 'transparent',
        tension: 0.4
    }));
    
    priceChart.update();
}

function updateVolumeChart(data) {
    const stockCodes = [...new Set(data.map(item => item.stock_code))];
    const colors = ['#2196F3', '#4CAF50', '#FF9800', '#f44336', '#9C27B0'];
    
    volumeChart.data.labels = stockCodes;
    volumeChart.data.datasets = stockCodes.map((code, index) => ({
        label: code,
        data: data.filter(item => item.stock_code === code).map(item => item.volume / 10000),
        backgroundColor: colors[index % colors.length]
    }));
    
    volumeChart.update();
}

function formatTime(timestamp) {
    const date = new Date(timestamp);
    const now = new Date();
    const diff = Math.floor((now - date) / 1000);
    
    if (diff < 60) {
        return '刚刚';
    } else if (diff < 3600) {
        return `${Math.floor(diff / 60)}分钟前`;
    } else if (diff < 86400) {
        return `${Math.floor(diff / 3600)}小时前`;
    } else {
        return `${Math.floor(diff / 86400)}天前`;
    }
}
