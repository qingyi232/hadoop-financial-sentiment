let riskRadarChart = null;
let alertTimelineChart = null;
let correlationScatterChart = null;

document.addEventListener('DOMContentLoaded', function() {
    initCharts();
    loadData();
    setInterval(loadData, 30000);
});

function initCharts() {
    initRiskRadarChart();
    initAlertTimelineChart();
    initCorrelationScatterChart();
}

function initRiskRadarChart() {
    const ctx = document.getElementById('riskRadarChart');
    if (!ctx) return;

    riskRadarChart = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: ['市场风险', '信用风险', '流动性风险', '操作风险', '法律风险', '声誉风险'],
            datasets: [{
                label: '当前风险',
                data: [0.3, 0.4, 0.2, 0.3, 0.2, 0.3],
                backgroundColor: 'rgba(244, 67, 54, 0.2)',
                borderColor: '#f44336',
                borderWidth: 2
            }, {
                label: '历史平均',
                data: [0.25, 0.35, 0.25, 0.25, 0.2, 0.25],
                backgroundColor: 'rgba(76, 175, 80, 0.2)',
                borderColor: '#4CAF50',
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
                    beginAtZero: true,
                    max: 1,
                    ticks: {
                        stepSize: 0.2
                    }
                }
            }
        }
    });
}

function initAlertTimelineChart() {
    const ctx = document.getElementById('alertTimelineChart');
    if (!ctx) return;

    alertTimelineChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: '高风险预警',
                data: [],
                borderColor: '#f44336',
                backgroundColor: 'rgba(244, 67, 54, 0.3)',
                pointRadius: 6,
                pointHoverRadius: 8
            }, {
                label: '中风险预警',
                data: [],
                borderColor: '#FF9800',
                backgroundColor: 'rgba(255, 152, 0, 0.3)',
                pointRadius: 4,
                pointHoverRadius: 6
            }, {
                label: '低风险预警',
                data: [],
                borderColor: '#4CAF50',
                backgroundColor: 'rgba(76, 175, 80, 0.3)',
                pointRadius: 3,
                pointHoverRadius: 5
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
                    title: {
                        display: true,
                        text: '预警数量'
                    }
                }
            }
        }
    });
}

function initCorrelationScatterChart() {
    const ctx = document.getElementById('correlationScatterChart');
    if (!ctx) return;

    correlationScatterChart = new Chart(ctx, {
        type: 'scatter',
        data: {
            datasets: [{
                label: '风险-情绪关联',
                data: [],
                backgroundColor: 'rgba(102, 126, 234, 0.6)',
                borderColor: '#667eea',
                pointRadius: 6,
                pointHoverRadius: 8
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
                            const point = context.raw;
                            return `风险指数: ${point.x.toFixed(2)}, 情绪指数: ${point.y.toFixed(2)}`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    type: 'linear',
                    position: 'bottom',
                    title: {
                        display: true,
                        text: '风险指数'
                    },
                    min: 0,
                    max: 1
                },
                y: {
                    type: 'linear',
                    title: {
                        display: true,
                        text: '情绪指数'
                    },
                    min: 0,
                    max: 1
                }
            }
        }
    });
}

async function loadData() {
    try {
        await Promise.all([
            loadRiskRadar(),
            loadAlertTimeline(),
            loadCorrelationScatter(),
            loadRiskMetricsDetails(),
            loadLatestAlerts()
        ]);
    } catch (error) {
        console.error('加载数据失败:', error);
    }
}

async function loadRiskRadar() {
    try {
        const response = await fetch('/api/risk-metrics');
        const data = await response.json();
        
        if (Array.isArray(data) && data.length > 0) {
            const latest = data[data.length - 1];
            
            const currentRisks = [0.3, 0.4, 0.2, 0.3, 0.2, 0.3];
            
            if (latest.market_risks && latest.market_risks.length > 0) {
                currentRisks[0] = calculateRiskScore(latest.market_risks);
            }
            
            if (latest.credit_risk) {
                currentRisks[1] = calculateCreditRiskScore(latest.credit_risk);
            }
            
            if (latest.liquidity_risk) {
                currentRisks[2] = calculateLiquidityRiskScore(latest.liquidity_risk);
            }
            
            riskRadarChart.data.datasets[0].data = currentRisks;
            riskRadarChart.update();
        }
    } catch (error) {
        console.error('加载风险雷达图失败:', error);
    }
}

async function loadAlertTimeline() {
    try {
        const response = await fetch('/api/alerts');
        const alerts = await response.json();
        
        if (Array.isArray(alerts) && alerts.length > 0) {
            const timelineData = processAlertTimeline(alerts);
            
            alertTimelineChart.data.labels = timelineData.labels;
            alertTimelineChart.data.datasets[0].data = timelineData.high;
            alertTimelineChart.data.datasets[1].data = timelineData.medium;
            alertTimelineChart.data.datasets[2].data = timelineData.low;
            alertTimelineChart.update();
        }
    } catch (error) {
        console.error('加载预警时间轴失败:', error);
    }
}

async function loadCorrelationScatter() {
    try {
        const riskResponse = await fetch('/api/risk-metrics');
        const riskData = await riskResponse.json();
        
        const sentimentResponse = await fetch('/api/sentiment-trend');
        const sentimentData = await sentimentResponse.json();
        
        if (Array.isArray(riskData) && Array.isArray(sentimentData) && riskData.length > 0 && sentimentData.length > 0) {
            const scatterData = [];
            
            const minLength = Math.min(riskData.length, sentimentData.length);
            
            for (let i = 0; i < minLength; i++) {
                const riskIndex = calculateRiskIndex(riskData[i]);
                const sentimentIndex = calculateSentimentIndex(sentimentData[i]);
                
                scatterData.push({
                    x: riskIndex,
                    y: sentimentIndex
                });
            }
            
            correlationScatterChart.data.datasets[0].data = scatterData;
            correlationScatterChart.update();
        }
    } catch (error) {
        console.error('加载关联散点图失败:', error);
    }
}

async function loadRiskMetricsDetails() {
    try {
        const response = await fetch('/api/risk-metrics');
        const data = await response.json();
        
        const detailsDiv = document.getElementById('riskMetricsDetails');
        
        if (Array.isArray(data) && data.length > 0) {
            const latest = data[data.length - 1];
            
            let detailsHTML = '<div class="risk-detail-item">';
            
            if (latest.market_risks && latest.market_risks.length > 0) {
                detailsHTML += `
                    <div class="detail-row">
                        <span class="detail-label">市场风险:</span>
                        <span class="detail-value">${getRiskLabel(latest.overall_risk)}</span>
                    </div>
                `;
            }
            
            if (latest.credit_risk) {
                detailsHTML += `
                    <div class="detail-row">
                        <span class="detail-label">信用风险:</span>
                        <span class="detail-value">${getRiskLabel(latest.credit_risk.risk_level)}</span>
                    </div>
                `;
            }
            
            if (latest.liquidity_risk) {
                detailsHTML += `
                    <div class="detail-row">
                        <span class="detail-label">流动性风险:</span>
                        <span class="detail-value">${getRiskLabel(latest.liquidity_risk.risk_level)}</span>
                    </div>
                `;
            }
            
            detailsHTML += '</div>';
            detailsDiv.innerHTML = detailsHTML;
        } else {
            detailsDiv.innerHTML = '<div class="no-data">暂无数据</div>';
        }
    } catch (error) {
        console.error('加载风险指标详情失败:', error);
    }
}

async function loadLatestAlerts() {
    try {
        const response = await fetch('/api/alerts');
        const alerts = await response.json();
        
        const latestAlertsDiv = document.getElementById('latestAlerts');
        
        if (Array.isArray(alerts) && alerts.length > 0) {
            latestAlertsDiv.innerHTML = alerts.slice(0, 5).map(alert => `
                <div class="alert-detail-item ${alert.severity}">
                    <span class="alert-type">${alert.type}</span>
                    <span class="alert-message">${alert.message}</span>
                    <span class="alert-time">${formatTime(alert.timestamp)}</span>
                </div>
            `).join('');
        } else {
            latestAlertsDiv.innerHTML = '<div class="no-data">暂无预警</div>';
        }
    } catch (error) {
        console.error('加载最新预警失败:', error);
    }
}

function processAlertTimeline(alerts) {
    const timeline = {
        labels: [],
        high: [],
        medium: [],
        low: []
    };
    
    const alertCounts = {};
    
    alerts.forEach(alert => {
        const date = new Date(alert.timestamp);
        const dateKey = `${date.getMonth() + 1}/${date.getDate()}`;
        
        if (!alertCounts[dateKey]) {
            alertCounts[dateKey] = { high: 0, medium: 0, low: 0 };
        }
        
        if (alert.severity === 'high') {
            alertCounts[dateKey].high++;
        } else if (alert.severity === 'medium') {
            alertCounts[dateKey].medium++;
        } else {
            alertCounts[dateKey].low++;
        }
    });
    
    const sortedDates = Object.keys(alertCounts).sort((a, b) => {
        const dateA = new Date(`2026/${a}`);
        const dateB = new Date(`2026/${b}`);
        return dateA - dateB;
    });
    
    timeline.labels = sortedDates.slice(-7);
    timeline.high = timeline.labels.map(date => alertCounts[date]?.high || 0);
    timeline.medium = timeline.labels.map(date => alertCounts[date]?.medium || 0);
    timeline.low = timeline.labels.map(date => alertCounts[date]?.low || 0);
    
    return timeline;
}

function calculateRiskScore(data) {
    let score = 0;
    
    data.forEach(risk => {
        if (risk.risk_level === 'high') score += 0.3;
        else if (risk.risk_level === 'medium') score += 0.15;
        else score += 0.05;
    });
    
    return Math.min(score / data.length, 1.0);
}

function calculateCreditRiskScore(creditRisk) {
    if (creditRisk.risk_level === 'high') return 0.6;
    if (creditRisk.risk_level === 'medium') return 0.4;
    return 0.2;
}

function calculateLiquidityRiskScore(liquidityRisk) {
    if (liquidityRisk.risk_level === 'high') return 0.6;
    if (liquidityRisk.risk_level === 'medium') return 0.4;
    return 0.2;
}

function calculateRiskIndex(data) {
    let riskIndex = 0.5;
    
    if (data.overall_risk === 'high') {
        riskIndex += 0.3;
    } else if (data.overall_risk === 'medium') {
        riskIndex += 0.15;
    }
    
    if (data.market_risks && data.market_risks.length > 0) {
        const highRiskCount = data.market_risks.filter(r => r.risk_level === 'high').length;
        riskIndex += highRiskCount * 0.05;
    }
    
    return Math.min(riskIndex, 1.0);
}

function calculateSentimentIndex(data) {
    const total = data.positive + data.negative + data.neutral;
    if (total === 0) return 0.5;
    
    return data.positive / total;
}

function getRiskLabel(level) {
    const labels = {
        'high': '高风险',
        'medium': '中风险',
        'low': '低风险',
        'unknown': '未知'
    };
    return labels[level] || '未知';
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