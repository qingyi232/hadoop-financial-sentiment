let riskHeatmapChart = null;
let sentimentRadarChart = null;

document.addEventListener('DOMContentLoaded', function() {
    initCharts();
    loadData();
    setInterval(loadData, 30000);
});

function initCharts() {
    initRiskHeatmap();
    initSentimentRadar();
}

function initRiskHeatmap() {
    const ctx = document.getElementById('riskHeatmapChart');
    if (!ctx) return;

    riskHeatmapChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: [],
            datasets: [{
                label: '风险等级',
                data: [],
                backgroundColor: [],
                borderColor: [],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const value = context.raw;
                            let riskLevel = '低风险';
                            if (value === 3) riskLevel = '高风险';
                            else if (value === 2) riskLevel = '中风险';
                            return `${context.label}: ${riskLevel}`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 3,
                    ticks: {
                        callback: function(value) {
                            if (value === 1) return '低';
                            if (value === 2) return '中';
                            if (value === 3) return '高';
                            return '';
                        }
                    }
                }
            }
        }
    });
}

function initSentimentRadar() {
    const ctx = document.getElementById('sentimentRadarChart');
    if (!ctx) return;

    sentimentRadarChart = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: [],
            datasets: [{
                label: '正面情绪',
                data: [],
                backgroundColor: 'rgba(76, 175, 80, 0.2)',
                borderColor: '#4CAF50',
                borderWidth: 2
            }, {
                label: '负面情绪',
                data: [],
                backgroundColor: 'rgba(244, 67, 54, 0.2)',
                borderColor: '#f44336',
                borderWidth: 2
            }, {
                label: '中性情绪',
                data: [],
                backgroundColor: 'rgba(255, 152, 0, 0.2)',
                borderColor: '#FF9800',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            },
            scales: {
                r: {
                    beginAtZero: true
                }
            }
        }
    });
}

async function loadData() {
    try {
        await Promise.all([
            loadRiskHeatmap(),
            loadSentimentRadar()
        ]);
    } catch (error) {
        console.error('加载数据失败:', error);
    }
}

async function loadRiskHeatmap() {
    try {
        const response = await fetch('/api/risk-heatmap');
        const data = await response.json();
        
        if (data.stocks && data.stocks.length > 0) {
            riskHeatmapChart.data.labels = data.stocks;
            riskHeatmapChart.data.datasets[0].data = data.risks;
            riskHeatmapChart.data.datasets[0].backgroundColor = data.risks.map(value => {
                if (value === 3) return 'rgba(244, 67, 54, 0.7)';
                if (value === 2) return 'rgba(255, 152, 0, 0.7)';
                return 'rgba(76, 175, 80, 0.7)';
            });
            riskHeatmapChart.data.datasets[0].borderColor = data.risks.map(value => {
                if (value === 3) return '#f44336';
                if (value === 2) return '#FF9800';
                return '#4CAF50';
            });
            riskHeatmapChart.update();
        }
    } catch (error) {
        console.error('加载风险热力图失败:', error);
    }
}

async function loadSentimentRadar() {
    try {
        const response = await fetch('/api/sentiment-radar');
        const data = await response.json();
        
        if (data.platforms && data.platforms.length > 0) {
            sentimentRadarChart.data.labels = data.platforms;
            sentimentRadarChart.data.datasets[0].data = data.positive;
            sentimentRadarChart.data.datasets[1].data = data.negative;
            sentimentRadarChart.data.datasets[2].data = data.neutral;
            sentimentRadarChart.update();
        }
    } catch (error) {
        console.error('加载舆情雷达图失败:', error);
    }
}