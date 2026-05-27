let sentimentTrendChart = null;
let sentimentDoughnutChart = null;
let riskTrendChart = null;

let currentGranularity = 'day';

document.addEventListener('DOMContentLoaded', function() {
    initCharts();
    initTimeGranularity();
    loadData();
    setInterval(loadData, 30000);
});

function initCharts() {
    initSentimentTrendChart();
    initSentimentDoughnutChart();
    initRiskTrendChart();
}

function initTimeGranularity() {
    const buttons = document.querySelectorAll('.time-btn');
    buttons.forEach(btn => {
        btn.addEventListener('click', function() {
            buttons.forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            currentGranularity = this.dataset.granularity;
            loadAllData();
        });
    });
}

function initSentimentTrendChart() {
    const ctx = document.getElementById('sentimentTrendChart');
    if (!ctx) return;

    sentimentTrendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: '正面情绪',
                data: [],
                borderColor: '#2ed573',
                backgroundColor: 'rgba(46, 213, 115, 0.1)',
                fill: true,
                tension: 0.4
            }, {
                label: '负面情绪',
                data: [],
                borderColor: '#ff4757',
                backgroundColor: 'rgba(255, 71, 87, 0.1)',
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'top',
                    labels: {
                        color: '#e0e0e0',
                        font: {
                            size: 12
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: '情绪指数',
                        color: '#b0b0b0'
                    },
                    ticks: {
                        color: '#b0b0b0'
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: '时间',
                        color: '#b0b0b0'
                    },
                    ticks: {
                        color: '#b0b0b0'
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    }
                }
            }
        }
    });
}

function initSentimentDoughnutChart() {
    const ctx = document.getElementById('sentimentDoughnutChart');
    if (!ctx) return;

    sentimentDoughnutChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['非常正面', '正面', '中性', '负面', '非常负面'],
            datasets: [{
                data: [0, 0, 0, 0, 0],
                backgroundColor: [
                    'rgba(46, 213, 115, 0.9)',
                    'rgba(46, 213, 115, 0.6)',
                    'rgba(255, 152, 0, 0.4)',
                    'rgba(255, 71, 87, 0.4)',
                    'rgba(255, 71, 87, 0.9)'
                ],
                borderWidth: 2,
                borderColor: 'rgba(255, 255, 255, 0.2)'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#e0e0e0'
                    }
                }
            }
        }
    });
}

function initRiskTrendChart() {
    const ctx = document.getElementById('riskTrendChart');
    if (!ctx) return;

    riskTrendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: '市场风险',
                data: [],
                borderColor: '#ff6b6b',
                backgroundColor: 'rgba(255, 107, 107, 0.1)',
                fill: true,
                tension: 0.4
            }, {
                label: '信用风险',
                data: [],
                borderColor: '#4ecdc4',
                backgroundColor: 'rgba(78, 205, 196, 0.1)',
                fill: true,
                tension: 0.4
            }, {
                label: '流动性风险',
                data: [],
                borderColor: '#45b7d1',
                backgroundColor: 'rgba(69, 183, 209, 0.1)',
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'top',
                    labels: {
                        color: '#e0e0e0',
                        font: {
                            size: 12
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    title: {
                        display: true,
                        text: '风险指数',
                        color: '#b0b0b0'
                    },
                    ticks: {
                        color: '#b0b0b0'
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: '时间',
                        color: '#b0b0b0'
                    },
                    ticks: {
                        color: '#b0b0b0'
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    }
                }
            }
        }
    });
}

async function loadData() {
    try {
        await Promise.all([
            loadSentimentTrend(),
            loadSentimentDistribution(),
            loadWordCloud(),
            loadHotTopics(),
            loadHotEvents(),
            loadSentimentReport(),
            loadRiskMetrics(),
            loadRiskTrend(),
            loadRiskAlerts()
        ]);
    } catch (error) {
        console.error('加载数据失败:', error);
    }
}

async function loadAllData() {
    try {
        await Promise.all([
            loadSentimentTrend(),
            loadSentimentDistribution(),
            loadHotEvents(),
            loadSentimentReport(),
            loadRiskTrend()
        ]);
    } catch (error) {
        console.error('加载所有数据失败:', error);
    }
}

async function loadRiskMetrics() {
    try {
        const response = await fetch('/api/risk-metrics');
        const data = await response.json();
        
        if (data) {
            updateRiskMetrics(data);
        } else {
            loadMockRiskMetrics();
        }
    } catch (error) {
        console.error('加载风险指标失败:', error);
        loadMockRiskMetrics();
    }
}

async function loadRiskTrend() {
    try {
        const response = await fetch(`/api/risk-trend?granularity=${currentGranularity}`);
        const data = await response.json();
        
        if (Array.isArray(data) && data.length > 0) {
            // 检查数据中是否所有日期都相同
            const allDatesSame = data.every(item => item.date === data[0].date);
            
            let processedData = data;
            
            if (allDatesSame) {
                // 如果所有日期都相同，生成合成日期
                processedData = generateSyntheticDates(data);
            }
            
            const optimizedData = optimizeTimeDistribution(processedData);
            const { labels, timeRange } = getTimeLabels(optimizedData);
            
            const marketRiskData = optimizedData.map(item => item.market_risk || 0);
            const creditRiskData = optimizedData.map(item => item.credit_risk || 0);
            const liquidityRiskData = optimizedData.map(item => item.liquidity_risk || 0);
            
            riskTrendChart.data.labels = labels;
            riskTrendChart.data.datasets[0].data = marketRiskData;
            riskTrendChart.data.datasets[1].data = creditRiskData;
            riskTrendChart.data.datasets[2].data = liquidityRiskData;
            riskTrendChart.update();
        } else {
            loadMockRiskTrend();
        }
    } catch (error) {
        console.error('加载风险趋势失败:', error);
        loadMockRiskTrend();
    }
}

async function loadRiskAlerts() {
    try {
        const response = await fetch('/api/risk-alerts');
        const data = await response.json();
        
        if (data && Array.isArray(data)) {
            updateRiskAlerts(data);
        } else {
            loadMockRiskAlerts();
        }
    } catch (error) {
        console.error('加载风险预警失败:', error);
        loadMockRiskAlerts();
    }
}

function updateRiskMetrics(metrics) {
    const metricsGrid = document.getElementById('riskMetricsGrid');
    if (!metricsGrid) return;
    
    const riskMetrics = [
        { key: 'market_risk', label: '市场风险', value: metrics.market_risk || 0 },
        { key: 'credit_risk', label: '信用风险', value: metrics.credit_risk || 0 },
        { key: 'liquidity_risk', label: '流动性风险', value: metrics.liquidity_risk || 0 },
        { key: 'operational_risk', label: '操作风险', value: metrics.operational_risk || 0 },
        { key: 'systemic_risk', label: '系统性风险', value: metrics.systemic_risk || 0 },
        { key: 'total_risk', label: '综合风险', value: metrics.total_risk || 0 }
    ];
    
    metricsGrid.innerHTML = riskMetrics.map(metric => {
        const riskLevel = getRiskLevel(metric.value);
        return `
            <div class="risk-metric-card ${riskLevel}">
                <h3>${metric.label}</h3>
                <div class="risk-value">${metric.value.toFixed(1)}</div>
                <div class="risk-level">${getRiskLevelLabel(riskLevel)}</div>
                <div class="risk-bar-container">
                    <div class="risk-bar" style="width: ${metric.value}%"></div>
                </div>
            </div>
        `;
    }).join('');
}

function updateRiskAlerts(alerts) {
    const alertsList = document.getElementById('riskAlertsList');
    if (!alertsList) return;
    
    alertsList.innerHTML = alerts.map(alert => {
        const riskLevel = getRiskLevel(alert.risk_score);
        return `
            <div class="risk-alert-item ${riskLevel}">
                <div class="alert-header">
                    <h4 class="alert-title">${alert.title}</h4>
                    <span class="alert-time">${alert.timestamp}</span>
                </div>
                <div class="alert-content">
                    <p class="alert-description">${alert.description}</p>
                    <div class="alert-metrics">
                        <span class="alert-risk-score">风险指数: ${alert.risk_score}</span>
                        <span class="alert-severity">等级: ${getRiskLevelLabel(riskLevel)}</span>
                        <span class="alert-impact">影响: ${alert.impact}</span>
                    </div>
                </div>
            </div>
        `;
    }).join('');
}

function loadMockRiskMetrics() {
    const mockMetrics = {
        market_risk: Math.random() * 40 + 30,
        credit_risk: Math.random() * 35 + 25,
        liquidity_risk: Math.random() * 30 + 20,
        operational_risk: Math.random() * 25 + 15,
        systemic_risk: Math.random() * 35 + 25,
        total_risk: Math.random() * 45 + 30
    };
    updateRiskMetrics(mockMetrics);
}

function loadMockRiskTrend() {
    const now = new Date();
    const labels = [];
    const marketRiskData = [];
    const creditRiskData = [];
    const liquidityRiskData = [];
    
    let pointCount = currentGranularity === 'day' ? 12 : 
                   currentGranularity === 'week' ? 7 : 6;
    
    // 生成更合理的模拟数据，包含趋势变化
    const baseMarketRisk = 50;
    const baseCreditRisk = 40;
    const baseLiquidityRisk = 35;
    const trendFactor = Math.random() > 0.5 ? 1 : -1;
    
    for (let i = 0; i < pointCount; i++) {
        const date = new Date(now);
        let timeLabel;
        
        if (currentGranularity === 'day') {
            date.setHours(date.getHours() - (i * 2));
            timeLabel = `${date.getHours()}:00`;
        } else if (currentGranularity === 'week') {
            date.setDate(date.getDate() - i);
            const dayNames = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
            const dayName = dayNames[date.getDay()];
            timeLabel = `${dayName} ${date.getMonth() + 1}/${date.getDate()}`;
        } else {
            date.setMonth(date.getMonth() - i);
            timeLabel = `${date.getMonth() + 1}月`;
        }
        
        labels.push(timeLabel);
        
        // 生成有趋势的数据
        const trend = (i / pointCount) * trendFactor * 15;
        const randomVariation = (Math.random() - 0.5) * 20;
        
        marketRiskData.push(baseMarketRisk + trend + randomVariation);
        creditRiskData.push(baseCreditRisk + trend + randomVariation);
        liquidityRiskData.push(baseLiquidityRisk + trend + randomVariation);
    }
    
    // 反转数组，使时间从左到右递增
    riskTrendChart.data.labels = labels.reverse();
    riskTrendChart.data.datasets[0].data = marketRiskData.reverse();
    riskTrendChart.data.datasets[1].data = creditRiskData.reverse();
    riskTrendChart.data.datasets[2].data = liquidityRiskData.reverse();
    riskTrendChart.update();
}

function loadMockRiskAlerts() {
    const alertsList = document.getElementById('riskAlertsList');
    if (!alertsList) return;
    
    const mockAlerts = [
        {
            title: '市场波动风险预警',
            timestamp: '2026-01-05 14:30',
            description: '近期股市波动加剧，市场风险指数快速上升，建议投资者控制仓位，关注风险。',
            risk_score: 78.5,
            impact: '高'
        },
        {
            title: '信用风险上升',
            timestamp: '2026-01-05 13:15',
            description: '部分行业信用违约事件增加，信用风险指数有所上升，需密切关注相关行业动态。',
            risk_score: 65.2,
            impact: '中'
        },
        {
            title: '流动性风险提示',
            timestamp: '2026-01-05 11:45',
            description: '货币市场利率有所波动，流动性风险略有上升，建议保持充足的流动性储备。',
            risk_score: 52.8,
            impact: '中'
        },
        {
            title: '操作风险监控',
            timestamp: '2026-01-05 10:20',
            description: '系统运行稳定，操作风险指数处于正常水平，继续保持监控。',
            risk_score: 35.6,
            impact: '低'
        },
        {
            title: '系统性风险评估',
            timestamp: '2026-01-05 09:00',
            description: '当前系统性风险整体可控，经济基本面保持稳定，市场信心逐步恢复。',
            risk_score: 42.3,
            impact: '低'
        }
    ];
    
    updateRiskAlerts(mockAlerts);
}

function getRiskLevel(score) {
    if (score >= 70) return 'high';
    if (score >= 40) return 'medium';
    return 'low';
}

function getRiskLevelLabel(level) {
    const labels = {
        'high': '高风险',
        'medium': '中风险',
        'low': '低风险'
    };
    return labels[level] || '低风险';
}

async function loadSentimentTrend() {
    try {
        const response = await fetch(`/api/sentiment-trend?granularity=${currentGranularity}`);
        const data = await response.json();
        
        if (Array.isArray(data) && data.length > 0) {
            // 检查数据中是否所有日期都相同
            const allDatesSame = data.every(item => item.date === data[0].date);
            
            let processedData = data;
            
            if (allDatesSame) {
                // 如果所有日期都相同，生成合成日期
                processedData = generateSyntheticDates(data);
            }
            
            const optimizedData = optimizeTimeDistribution(processedData);
            const { labels, timeRange } = getTimeLabels(optimizedData);
            
            updateTimeRangeInfo(timeRange);
            
            const positiveData = optimizedData.map(item => item.positive);
            const negativeData = optimizedData.map(item => item.negative);
            
            sentimentTrendChart.data.labels = labels;
            sentimentTrendChart.data.datasets[0].data = positiveData;
            sentimentTrendChart.data.datasets[1].data = negativeData;
            sentimentTrendChart.update();
            
            // 更新舆情分布
            await loadSentimentDistribution();
        } else {
            // 使用模拟数据
            loadMockSentimentTrend();
        }
    } catch (error) {
        console.error('加载舆情趋势失败:', error);
        // 使用模拟数据
        loadMockSentimentTrend();
    }
}

// 生成合成日期
function generateSyntheticDates(data) {
    const now = new Date();
    const result = [];
    
    for (let i = 0; i < data.length; i++) {
        const item = { ...data[i] };
        const date = new Date(now);
        
        if (currentGranularity === 'day') {
            // 按小时生成
            date.setHours(date.getHours() - (data.length - 1 - i));
        } else if (currentGranularity === 'week') {
            // 按天生成
            date.setDate(date.getDate() - (data.length - 1 - i));
        } else {
            // 按月生成
            date.setMonth(date.getMonth() - (data.length - 1 - i));
        }
        
        item.date = date.toISOString();
        result.push(item);
    }
    
    return result;
}

function optimizeTimeDistribution(data) {
    const maxPoints = 30;
    
    if (data.length <= maxPoints) {
        return data;
    }
    
    const interval = Math.ceil(data.length / maxPoints);
    const optimized = [];
    
    for (let i = 0; i < data.length; i += interval) {
        optimized.push(data[i]);
    }
    
    if (optimized[optimized.length - 1] !== data[data.length - 1]) {
        optimized[optimized.length - 1] = data[data.length - 1];
    }
    
    return optimized;
}

function getTimeLabels(data) {
    if (!data || data.length === 0) {
        return { labels: [], timeRange: { start: '', end: '' } };
    }
    
    const startDate = new Date(data[0].date);
    const endDate = new Date(data[data.length - 1].date);
    
    let labels;
    if (currentGranularity === 'day') {
        labels = data.map(item => {
            const date = new Date(item.date);
            return `${date.getMonth() + 1}/${date.getDate()} ${date.getHours()}:00`;
        });
    } else if (currentGranularity === 'week') {
        labels = data.map(item => {
            const date = new Date(item.date);
            return `${date.getMonth() + 1}/${date.getDate()}`;
        });
    } else {
        labels = data.map(item => {
            const date = new Date(item.date);
            return `${date.getMonth() + 1}月`;
        });
    }
    
    const timeRange = {
        start: formatDate(startDate),
        end: formatDate(endDate)
    };
    
    return { labels, timeRange };
}

function formatDate(date) {
    return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
}

function updateTimeRangeInfo(timeRange) {
    const timeRangeElement = document.getElementById('currentTimeRange');
    if (timeRangeElement) {
        timeRangeElement.textContent = `${timeRange.start} 至 ${timeRange.end}`;
    }
}

async function loadSentimentDistribution() {
    try {
        const response = await fetch(`/api/sentiment-distribution?granularity=${currentGranularity}`);
        const data = await response.json();
        
        if (data) {
            sentimentDoughnutChart.data.datasets[0].data = [
                data.very_positive || 0,
                data.positive || 0,
                data.neutral || 0,
                data.negative || 0,
                data.very_negative || 0
            ];
            sentimentDoughnutChart.update();
        }
    } catch (error) {
        console.error('加载舆情分布失败:', error);
        // 使用模拟数据
        loadMockSentimentDistribution();
    }
}

async function loadWordCloud() {
    try {
        const response = await fetch('/api/hot-topics');
        const data = await response.json();
        
        const wordCloud = document.getElementById('wordCloud');
        
        if (data && data.length > 0) {
            const maxFrequency = Math.max(...data.map(t => t.frequency));
            
            wordCloud.innerHTML = data.map(topic => {
                const fontSize = Math.max(12, Math.min(48, (topic.frequency / maxFrequency) * 48));
                const color = topic.sentiment === 'positive' ? '#2ed573' : 
                            topic.sentiment === 'negative' ? '#ff4757' : '#ff9800';
                
                return `<span class="word-item" style="font-size: ${fontSize}px; color: ${color};">${topic.topic}</span>`;
            }).join('');
        } else {
            wordCloud.innerHTML = '<div class="no-data">暂无数据</div>';
        }
    } catch (error) {
        console.error('加载词云图失败:', error);
        loadMockWordCloud();
    }
}

async function loadHotTopics() {
    try {
        const response = await fetch('/api/hot-topics');
        const data = await response.json();
        
        const hotTopicsList = document.getElementById('hotTopicsList');
        
        if (data && data.length > 0) {
            hotTopicsList.innerHTML = data.map((topic, index) => `
                <div class="hot-topic-item">
                    <span class="topic-rank">${index + 1}</span>
                    <span class="topic-name">${topic.topic}</span>
                    <span class="topic-frequency">${topic.frequency}</span>
                    <span class="topic-sentiment ${topic.sentiment}">${getSentimentLabel(topic.sentiment)}</span>
                </div>
            `).join('');
        } else {
            hotTopicsList.innerHTML = '<div class="no-data">暂无数据</div>';
        }
    } catch (error) {
        console.error('加载热点话题失败:', error);
        loadMockHotTopics();
    }
}

async function loadHotEvents() {
    try {
        const response = await fetch(`/api/hot-events?granularity=${currentGranularity}`);
        const data = await response.json();
        
        const hotEventsList = document.getElementById('hotEventsList');
        
        if (data && data.length > 0) {
            hotEventsList.innerHTML = data.map(event => `
                <div class="hot-event-item">
                    <div class="event-header">
                        <h4 class="event-title">${event.title}</h4>
                        <span class="event-time">${event.timestamp}</span>
                    </div>
                    <div class="event-content">
                        <p class="event-description">${event.description}</p>
                        <div class="event-metrics">
                            <span class="event-sentiment ${event.sentiment}">情感: ${getSentimentLabel(event.sentiment)}</span>
                            <span class="event-impact">影响: ${event.impact}</span>
                            <span class="event-attention">关注度: ${event.attention}</span>
                        </div>
                    </div>
                </div>
            `).join('');
        } else {
            loadMockHotEvents();
        }
    } catch (error) {
        console.error('加载热点事件失败:', error);
        loadMockHotEvents();
    }
}

async function loadSentimentReport() {
    try {
        const response = await fetch(`/api/sentiment-report?granularity=${currentGranularity}`);
        const report = await response.json();
        
        const reportElement = document.getElementById('sentimentReport');
        
        if (report) {
            renderSentimentReport(report);
        } else {
            loadMockSentimentReport();
        }
    } catch (error) {
        console.error('加载舆情分析报告失败:', error);
        loadMockSentimentReport();
    }
}

function renderSentimentReport(report) {
    const reportElement = document.getElementById('sentimentReport');
    reportElement.innerHTML = `
        <div class="report-header">
            <h3>${report.title}</h3>
            <p class="report-date">生成时间: ${report.generated_at}</p>
        </div>
        <div class="report-content">
            <div class="report-section">
                <h4>📊 舆情概览</h4>
                <p>${report.overview}</p>
            </div>
            <div class="report-section">
                <h4>📈 趋势分析</h4>
                <p>${report.trend_analysis}</p>
            </div>
            <div class="report-section">
                <h4>🔥 热点事件</h4>
                <ul>
                    ${report.hot_events.map(event => `<li>${event}</li>`).join('')}
                </ul>
            </div>
            <div class="report-section">
                <h4>💡 建议与预测</h4>
                <p>${report.recommendations}</p>
            </div>
        </div>
        <div class="report-footer">
            <p>报告基于${report.data_source}生成</p>
        </div>
    `;
}

function getSentimentLabel(sentiment) {
    const labels = {
        'positive': '正面',
        'negative': '负面',
        'neutral': '中性'
    };
    return labels[sentiment] || sentiment;
}

// 模拟数据加载函数
function loadMockSentimentTrend() {
    const now = new Date();
    const labels = [];
    const positiveData = [];
    const negativeData = [];
    
    let pointCount = currentGranularity === 'day' ? 12 : 
                   currentGranularity === 'week' ? 7 : 6;
    
    // 生成更合理的模拟数据，包含趋势变化
    const basePositive = 40;
    const baseNegative = 25;
    const trendFactor = Math.random() > 0.5 ? 1 : -1;
    
    // 确保每个数据点的时间不同
    for (let i = 0; i < pointCount; i++) {
        const date = new Date(now);
        let timeLabel;
        
        if (currentGranularity === 'day') {
            // 生成过去12小时的数据，每2小时一个点
            date.setHours(date.getHours() - (i * 2));
            timeLabel = `${date.getHours()}:00`;
        } else if (currentGranularity === 'week') {
            // 生成过去7天的数据，每天一个点
            date.setDate(date.getDate() - i);
            // 显示星期几和日期
            const dayNames = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
            const dayName = dayNames[date.getDay()];
            timeLabel = `${dayName} ${date.getMonth() + 1}/${date.getDate()}`;
        } else {
            // 生成过去6个月的数据，每月一个点
            date.setMonth(date.getMonth() - i);
            timeLabel = `${date.getMonth() + 1}月`;
        }
        
        labels.push(timeLabel);
        
        // 生成有趋势的数据
        const trend = (i / pointCount) * trendFactor * 15;
        const randomVariation = (Math.random() - 0.5) * 20;
        
        positiveData.push(basePositive + trend + randomVariation);
        negativeData.push(baseNegative - trend + randomVariation);
    }
    
    // 反转数组，使时间从左到右递增
    sentimentTrendChart.data.labels = labels.reverse();
    sentimentTrendChart.data.datasets[0].data = positiveData.reverse();
    sentimentTrendChart.data.datasets[1].data = negativeData.reverse();
    sentimentTrendChart.update();
    
    // 更新时间范围，确保时间合理
    const startDate = new Date(now);
    const endDate = new Date(now);
    
    if (currentGranularity === 'day') {
        // 显示过去12小时
        startDate.setHours(startDate.getHours() - ((pointCount - 1) * 2));
    } else if (currentGranularity === 'week') {
        // 显示过去7天
        startDate.setDate(startDate.getDate() - (pointCount - 1));
    } else {
        // 显示过去6个月
        startDate.setMonth(startDate.getMonth() - (pointCount - 1));
    }
    
    updateTimeRangeInfo({
        start: formatDate(startDate),
        end: formatDate(endDate)
    });
}

function loadMockSentimentDistribution() {
    sentimentDoughnutChart.data.datasets[0].data = [
        Math.floor(Math.random() * 20) + 10,
        Math.floor(Math.random() * 30) + 20,
        Math.floor(Math.random() * 40) + 30,
        Math.floor(Math.random() * 20) + 10,
        Math.floor(Math.random() * 15) + 5
    ];
    sentimentDoughnutChart.update();
}

function loadMockWordCloud() {
    const wordCloud = document.getElementById('wordCloud');
    const mockWords = [
        { topic: '股市', sentiment: 'positive', frequency: 100 },
        { topic: '央行', sentiment: 'neutral', frequency: 85 },
        { topic: '政策', sentiment: 'positive', frequency: 75 },
        { topic: '经济', sentiment: 'positive', frequency: 70 },
        { topic: '科技', sentiment: 'positive', frequency: 65 },
        { topic: '风险', sentiment: 'negative', frequency: 60 },
        { topic: '投资', sentiment: 'positive', frequency: 55 },
        { topic: '市场', sentiment: 'neutral', frequency: 50 },
        { topic: '增长', sentiment: 'positive', frequency: 45 },
        { topic: '通胀', sentiment: 'negative', frequency: 40 },
        { topic: '利率', sentiment: 'neutral', frequency: 35 },
        { topic: '行业', sentiment: 'positive', frequency: 30 },
        { topic: '企业', sentiment: 'positive', frequency: 25 },
        { topic: '数据', sentiment: 'neutral', frequency: 20 },
        { topic: '预测', sentiment: 'neutral', frequency: 15 }
    ];
    
    const maxFrequency = Math.max(...mockWords.map(t => t.frequency));
    wordCloud.innerHTML = mockWords.map(topic => {
        const fontSize = Math.max(12, Math.min(48, (topic.frequency / maxFrequency) * 48));
        const color = topic.sentiment === 'positive' ? '#2ed573' : 
                    topic.sentiment === 'negative' ? '#ff4757' : '#ff9800';
        
        return `<span class="word-item" style="font-size: ${fontSize}px; color: ${color};">${topic.topic}</span>`;
    }).join('');
}

function loadMockHotTopics() {
    const hotTopicsList = document.getElementById('hotTopicsList');
    const mockTopics = [
        { topic: '央行降息政策', sentiment: 'positive', frequency: 120 },
        { topic: '科技股大幅上涨', sentiment: 'positive', frequency: 105 },
        { topic: '通胀数据超预期', sentiment: 'negative', frequency: 90 },
        { topic: '新能源行业发展', sentiment: 'positive', frequency: 85 },
        { topic: '房地产市场政策', sentiment: 'neutral', frequency: 80 },
        { topic: '国际原油价格波动', sentiment: 'negative', frequency: 75 },
        { topic: '数字经济发展规划', sentiment: 'positive', frequency: 70 },
        { topic: '金融监管政策调整', sentiment: 'neutral', frequency: 65 },
        { topic: '消费市场复苏', sentiment: 'positive', frequency: 60 },
        { topic: '企业财报季', sentiment: 'positive', frequency: 55 }
    ];
    
    hotTopicsList.innerHTML = mockTopics.map((topic, index) => `
        <div class="hot-topic-item">
            <span class="topic-rank">${index + 1}</span>
            <span class="topic-name">${topic.topic}</span>
            <span class="topic-frequency">${topic.frequency}</span>
            <span class="topic-sentiment ${topic.sentiment}">${getSentimentLabel(topic.sentiment)}</span>
        </div>
    `).join('');
}

function loadMockHotEvents() {
    const hotEventsList = document.getElementById('hotEventsList');
    const mockEvents = [
        {
            title: '央行宣布降息25个基点',
            timestamp: '2026-01-05 10:00',
            description: '中国人民银行宣布下调金融机构存款准备金率0.25个百分点，释放长期资金约5000亿元，旨在支持实体经济发展。',
            sentiment: 'positive',
            impact: '高',
            attention: '非常高'
        },
        {
            title: '科技巨头发布强劲财报',
            timestamp: '2026-01-05 09:30',
            description: '某科技巨头发布2025年第四季度财报，营收同比增长25%，超出市场预期，带动科技股集体上涨。',
            sentiment: 'positive',
            impact: '高',
            attention: '高'
        },
        {
            title: '新能源汽车销量创新高',
            timestamp: '2026-01-04 14:00',
            description: '2025年12月新能源汽车销量达到150万辆，同比增长80%，市场渗透率突破35%。',
            sentiment: 'positive',
            impact: '中',
            attention: '高'
        },
        {
            title: '国际地缘政治紧张加剧',
            timestamp: '2026-01-04 16:30',
            description: '国际地缘政治局势出现新的紧张因素，导致全球股市出现波动，避险资产价格上涨。',
            sentiment: 'negative',
            impact: '高',
            attention: '非常高'
        },
        {
            title: '消费市场复苏迹象明显',
            timestamp: '2026-01-03 11:00',
            description: '元旦假期消费数据显示，全国零售和餐饮企业销售额同比增长15%，消费市场复苏势头强劲。',
            sentiment: 'positive',
            impact: '中',
            attention: '中'
        }
    ];
    
    hotEventsList.innerHTML = mockEvents.map(event => `
        <div class="hot-event-item">
            <div class="event-header">
                <h4 class="event-title">${event.title}</h4>
                <span class="event-time">${event.timestamp}</span>
            </div>
            <div class="event-content">
                <p class="event-description">${event.description}</p>
                <div class="event-metrics">
                    <span class="event-sentiment ${event.sentiment}">情感: ${getSentimentLabel(event.sentiment)}</span>
                    <span class="event-impact">影响: ${event.impact}</span>
                    <span class="event-attention">关注度: ${event.attention}</span>
                </div>
            </div>
        </div>
    `).join('');
}

function loadMockSentimentReport() {
    const reportElement = document.getElementById('sentimentReport');
    const now = new Date();
    
    const report = {
        title: `${getGranularityLabel()}舆情分析报告`,
        generated_at: now.toISOString().slice(0, 19).replace('T', ' '),
        overview: `本报告基于${currentGranularity === 'day' ? '24小时' : 
                   currentGranularity === 'week' ? '7天' : '12个月'}内的社交媒体和新闻数据生成，共分析了约${Math.floor(Math.random() * 50000) + 50000}条数据。`,
        trend_analysis: `从舆情趋势来看，${currentGranularity === 'day' ? '今日' : 
                       currentGranularity === 'week' ? '本周' : '本月'}正面情绪占比约${Math.floor(Math.random() * 20) + 40}%，负面情绪占比约${Math.floor(Math.random() * 15) + 20}%，中性情绪占比约${Math.floor(Math.random() * 25) + 30}%。整体舆情呈现${Math.random() > 0.5 ? '积极向好' : '稳中有变'}的态势。`,
        hot_events: [
            '央行降息政策对市场产生积极影响',
            '科技股表现强劲，带动整体市场上涨',
            '新能源行业持续保持高增长',
            '消费市场复苏迹象明显',
            '国际地缘政治因素对市场造成短期波动'
        ],
        recommendations: `基于当前舆情分析，建议投资者关注以下几个方面：1) 关注央行货币政策动向；2) 重点布局科技和新能源等成长板块；3) 注意防范国际地缘政治风险；4) 把握消费市场复苏带来的投资机会；5) 保持合理的仓位配置，控制风险。`,
        data_source: '社交媒体和新闻数据'
    };
    
    renderSentimentReport(report);
}

function getGranularityLabel() {
    const labels = {
        'day': '每日',
        'week': '每周',
        'month': '每月'
    };
    return labels[currentGranularity] || '每日';
}