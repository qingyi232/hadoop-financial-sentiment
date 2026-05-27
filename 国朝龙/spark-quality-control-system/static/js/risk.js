let riskTrendChart = null;
let stockRiskChart = null;

document.addEventListener('DOMContentLoaded', function() {
    initCharts();
    loadData();
    setInterval(loadData, 60000);
});

function initCharts() {
    const trendCtx = document.getElementById('riskTrendChart').getContext('2d');
    riskTrendChart = new Chart(trendCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'VaR',
                data: [],
                borderColor: '#f44336',
                backgroundColor: 'rgba(244, 67, 54, 0.1)',
                fill: true,
                tension: 0.4
            }, {
                label: '波动率',
                data: [],
                borderColor: '#FF9800',
                backgroundColor: 'rgba(255, 152, 0, 0.1)',
                fill: true,
                tension: 0.4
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

    const stockCtx = document.getElementById('stockRiskChart').getContext('2d');
    stockRiskChart = new Chart(stockCtx, {
        type: 'bar',
        data: {
            labels: [],
            datasets: [{
                label: 'VaR',
                data: [],
                backgroundColor: '#f44336'
            }, {
                label: '波动率',
                data: [],
                backgroundColor: '#FF9800'
            }, {
                label: 'Beta',
                data: [],
                backgroundColor: '#2196F3'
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
            loadRiskMetrics(),
            loadRiskAlerts()
        ]);
    } catch (error) {
        console.error('加载数据失败:', error);
    }
}

async function loadRiskMetrics() {
    try {
        const response = await fetch('/api/risk/metrics');
        const data = await response.json();
        
        if (Array.isArray(data) && data.length > 0) {
            const labels = data.map(item => {
                const date = new Date(item.date);
                return `${date.getMonth() + 1}/${date.getDate()}`;
            });
            
            const varData = data.map(item => {
                const marketRisks = item.market_risks || [];
                return marketRisks.length > 0 ? marketRisks[0].var : 0;
            });
            
            const volatilityData = data.map(item => {
                const marketRisks = item.market_risks || [];
                return marketRisks.length > 0 ? marketRisks[0].volatility : 0;
            });
            
            riskTrendChart.data.labels = labels;
            riskTrendChart.data.datasets[0].data = varData;
            riskTrendChart.data.datasets[1].data = volatilityData;
            riskTrendChart.update();
            
            const overallRisk = data[data.length - 1].overall_risk;
            const riskBadge = document.getElementById('overallRisk');
            riskBadge.className = `risk-badge ${overallRisk}`;
            riskBadge.textContent = overallRisk === 'high' ? '高风险' : 
                                   overallRisk === 'medium' ? '中风险' : '低风险';
        }
    } catch (error) {
        console.error('加载风险指标失败:', error);
    }
}

async function loadRiskAlerts() {
    try {
        const response = await fetch('/api/risk/alerts');
        const alerts = await response.json();
        
        const alertsDiv = document.getElementById('riskAlerts');
        if (alerts.length > 0) {
            alertsDiv.innerHTML = alerts.map(alert => `
                <div class="alert-item ${alert.severity}">
                    <span class="alert-type">${alert.type}</span>
                    <span class="alert-message">${alert.message}</span>
                    <span class="alert-time">${formatTime(alert.timestamp)}</span>
                </div>
            `).join('');
        } else {
            alertsDiv.innerHTML = '<p>暂无风险预警</p>';
        }
    } catch (error) {
        console.error('加载风险预警失败:', error);
    }
}

async function loadStockRisk() {
    const stockCode = document.getElementById('stockCodeInput').value;
    if (!stockCode) {
        alert('请输入股票代码');
        return;
    }
    
    try {
        const response = await fetch(`/api/risk/calculate?stock_code=${stockCode}`);
        const data = await response.json();
        
        if (Array.isArray(data) && data.length > 0) {
            const labels = data.map(item => {
                const date = new Date(item.timestamp);
                return `${date.getMonth() + 1}/${date.getDate()}`;
            });
            
            const varData = data.map(item => item.var);
            const volatilityData = data.map(item => item.volatility);
            const betaData = data.map(item => item.beta);
            
            stockRiskChart.data.labels = labels;
            stockRiskChart.data.datasets[0].data = varData;
            stockRiskChart.data.datasets[1].data = volatilityData;
            stockRiskChart.data.datasets[2].data = betaData;
            stockRiskChart.update();
            
            const latest = data[0];
            document.getElementById('varValue').textContent = `${(latest.var * 100).toFixed(2)}%`;
            document.getElementById('volatilityValue').textContent = `${(latest.volatility * 100).toFixed(2)}%`;
            document.getElementById('betaValue').textContent = latest.beta.toFixed(2);
            document.getElementById('drawdownValue').textContent = `${(latest.max_drawdown * 100).toFixed(2)}%`;
        } else {
            alert('未找到该股票的风险数据');
        }
    } catch (error) {
        console.error('加载个股风险失败:', error);
        alert('加载失败，请稍后重试');
    }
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
