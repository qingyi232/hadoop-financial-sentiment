let sentimentPieChart = null;
let sentimentTrendChart = null;
let platformChart = null;

document.addEventListener('DOMContentLoaded', function() {
    initCharts();
    loadData();
    setInterval(loadData, 30000);
});

function initCharts() {
    const pieCtx = document.getElementById('sentimentPieChart').getContext('2d');
    sentimentPieChart = new Chart(pieCtx, {
        type: 'doughnut',
        data: {
            labels: ['正面', '负面', '中性'],
            datasets: [{
                data: [45, 25, 30],
                backgroundColor: ['#4CAF50', '#f44336', '#FF9800'],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });

    const trendCtx = document.getElementById('sentimentTrendChart').getContext('2d');
    sentimentTrendChart = new Chart(trendCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: '正面情绪',
                data: [],
                borderColor: '#4CAF50',
                backgroundColor: 'rgba(76, 175, 80, 0.1)',
                fill: true,
                tension: 0.4
            }, {
                label: '负面情绪',
                data: [],
                borderColor: '#f44336',
                backgroundColor: 'rgba(244, 67, 54, 0.1)',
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
                    beginAtZero: true,
                    max: 100
                }
            }
        }
    });

    const platformCtx = document.getElementById('platformChart').getContext('2d');
    platformChart = new Chart(platformCtx, {
        type: 'bar',
        data: {
            labels: ['微博', '微信', '新闻', '论坛'],
            datasets: [{
                label: '正面情绪比例',
                data: [60, 55, 45, 50],
                backgroundColor: '#4CAF50'
            }, {
                label: '负面情绪比例',
                data: [20, 25, 30, 25],
                backgroundColor: '#f44336'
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
                    beginAtZero: true,
                    max: 100
                }
            }
        }
    });
}

async function loadData() {
    try {
        await Promise.all([
            loadSentimentDistribution(),
            loadSentimentTrend()
        ]);
    } catch (error) {
        console.error('加载数据失败:', error);
    }
}

async function loadSentimentDistribution() {
    try {
        const response = await fetch('/api/sentiment-distribution');
        const data = await response.json();
        
        if (data.positive !== undefined) {
            sentimentPieChart.data.datasets[0].data = [
                data.positive,
                data.negative,
                data.neutral
            ];
            sentimentPieChart.update();
        }
    } catch (error) {
        console.error('加载舆情分布失败:', error);
    }
}

async function loadSentimentTrend() {
    try {
        const response = await fetch('/api/sentiment-trend');
        const data = await response.json();
        
        if (Array.isArray(data) && data.length > 0) {
            const labels = data.map(item => {
                const date = new Date(item.date);
                return `${date.getMonth() + 1}/${date.getDate()}`;
            });
            
            const positiveData = data.map(item => item.positive);
            const negativeData = data.map(item => item.negative);
            
            sentimentTrendChart.data.labels = labels;
            sentimentTrendChart.data.datasets[0].data = positiveData;
            sentimentTrendChart.data.datasets[1].data = negativeData;
            sentimentTrendChart.update();
        }
    } catch (error) {
        console.error('加载舆情趋势失败:', error);
    }
}

async function analyzeSentiment() {
    const text = document.getElementById('sentimentInput').value;
    if (!text) {
        alert('请输入文本');
        return;
    }
    
    try {
        const response = await fetch('/api/sentiment/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ text: text })
        });
        
        const result = await response.json();
        
        const resultDiv = document.getElementById('sentimentResult');
        const sentimentClass = result.label === 'positive' ? 'positive' : 
                              result.label === 'negative' ? 'negative' : 'neutral';
        
        resultDiv.innerHTML = `
            <div class="sentiment-result ${sentimentClass}">
                <h3>分析结果</h3>
                <p>情绪: ${result.label === 'positive' ? '正面' : result.label === 'negative' ? '负面' : '中性'}</p>
                <p>得分: ${(result.score * 100).toFixed(2)}%</p>
            </div>
        `;
    } catch (error) {
        console.error('情感分析失败:', error);
        alert('分析失败，请稍后重试');
    }
}
