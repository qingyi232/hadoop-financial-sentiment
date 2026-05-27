// API基础路径 - 自动检测当前主机地址
const API_BASE = window.location.protocol + '//' + window.location.hostname + ':8000/api';

// 生成模拟风险趋势数据
function generateMockRiskTrend(days) {
    const data = [];
    const now = new Date();
    
    for (let i = days - 1; i >= 0; i--) {
        const date = new Date(now);
        date.setDate(date.getDate() - i);
        
        const avgScore = Math.floor(Math.random() * 20) + 55;
        const highCount = Math.floor(Math.random() * 10) + 5;
        const mediumCount = Math.floor(Math.random() * 20) + 10;
        const lowCount = Math.floor(Math.random() * 30) + 15;
        
        data.push({
            date: date.toLocaleDateString('zh-CN', {
                month: '2-digit',
                day: '2-digit'
            }),
            avg_risk_score: avgScore,
            high_count: highCount,
            medium_count: mediumCount,
            low_count: lowCount
        });
    }
    
    return data;
}

// 生成模拟预警数据
function generateMockAlerts(count) {
    const alerts = [];
    const alertTypes = [
        { level: 'high', message: '股价异常波动警告' },
        { level: 'medium', message: '舆情情感急剧恶化' },
        { level: 'low', message: '成交量异常变化' }
    ];
    
    for (let i = 0; i < count; i++) {
        const type = alertTypes[Math.floor(Math.random() * alertTypes.length)];
        const stockCodes = ['600000', '600036', '000001', '000858', '300750', '601318', '600519', '002415'];
        const stockCode = stockCodes[Math.floor(Math.random() * stockCodes.length)];
        const stockNames = ['浦发银行', '招商银行', '平安银行', '五粮液', '宁德时代', '中国平安', '贵州茅台', '海康威视'];
        const stockName = stockNames[Math.floor(Math.random() * stockNames.length)];
        
        alerts.push({
            id: i + 1,
            message: `${stockName}(${stockCode})${type.message}`,
            alert_level: type.level,
            status: 'pending',
            created_at: new Date(Date.now() - Math.random() * 86400000).toISOString()
        });
    }
    
    return alerts;
}

// 生成模拟热点股票数据
function generateMockStocks() {
    const stocks = [
        { stock_code: '600519', stock_name: '贵州茅台', sector: '白酒', change: 2.5 },
        { stock_code: '000858', stock_name: '五粮液', sector: '白酒', change: 1.8 },
        { stock_code: '300750', stock_name: '宁德时代', sector: '新能源', change: 3.2 },
        { stock_code: '601318', stock_name: '中国平安', sector: '保险', change: -1.2 },
        { stock_code: '600036', stock_name: '招商银行', sector: '银行', change: 0.5 },
        { stock_code: '002415', stock_name: '海康威视', sector: '电子', change: 2.1 },
        { stock_code: '000001', stock_name: '平安银行', sector: '银行', change: -0.8 },
        { stock_code: '600000', stock_name: '浦发银行', sector: '银行', change: 0.2 },
        { stock_code: '000063', stock_name: '中兴通讯', sector: '通信', change: 4.5 },
        { stock_code: '601888', stock_name: '中国中免', sector: '旅游', change: -2.3 }
    ];
    
    return stocks;
}

document.addEventListener('DOMContentLoaded', function() {
    // 初始化全局变量
    window.currentGranularity = 'day';
    window.riskTrendChart = null;
    window.sentimentPieChart = null;
    
    loadDashboardData();
    setInterval(refreshDashboard, 30000);
});

async function loadDashboardData() {
    showLoading();
    try {
        await Promise.all([
            loadKPICards(),
            loadRiskTrend(),
            loadSentimentDistribution(),
            loadAlerts(),
            loadHotStocks()
        ]);
    } catch (error) {
        console.error('加载数据失败:', error);
    } finally {
        hideLoading();
    }
}

async function loadKPICards() {
    try {
        let data;
        
        try {
            const response = await fetch(`${API_BASE}/dashboard/kpi`);
            data = await response.json();
        } catch (apiError) {
            console.log('API调用失败，使用模拟数据');
            // 使用模拟数据
            data = {
                sentiment: {
                    total_count: Math.floor(Math.random() * 1000) + 500
                },
                risk: {
                    avg_score: Math.floor(Math.random() * 50) + 40
                },
                alerts: {
                    pending_count: Math.floor(Math.random() * 20) + 5
                },
                events: {
                    total_count: Math.floor(Math.random() * 50) + 10
                }
            };
        }
        
        document.getElementById('sentiment-count').textContent = data.sentiment.total_count;
        document.getElementById('risk-score').textContent = data.risk.avg_score.toFixed(1);
        document.getElementById('alert-count').textContent = data.alerts.pending_count;
        document.getElementById('event-count').textContent = data.events.total_count;
    } catch (error) {
        console.error('加载KPI卡片失败:', error);
        // 直接设置默认值
        document.getElementById('sentiment-count').textContent = '500';
        document.getElementById('risk-score').textContent = '65.0';
        document.getElementById('alert-count').textContent = '10';
        document.getElementById('event-count').textContent = '25';
    }
}

async function loadRiskTrend() {
    try {
        const days = currentGranularity === 'day' ? 24 : currentGranularity === 'week' ? 12 : 90;
        let data;
        
        try {
            const response = await fetch(`${API_BASE}/dashboard/risk-trend?days=${days}`);
            data = await response.json();
        } catch (apiError) {
            console.log('API调用失败，使用模拟数据');
            // 使用模拟数据
            data = generateMockRiskTrend(days);
        }
        
        const labels = data.map(item => item.date);
        const avgRisk = data.map(item => item.avg_risk_score);
        const highRisk = data.map(item => item.high_count);
        const mediumRisk = data.map(item => item.medium_count);
        const lowRisk = data.map(item => item.low_count);
        
        if (riskTrendChart) {
            riskTrendChart.destroy();
        }
        
        const ctx = document.getElementById('riskTrendChart').getContext('2d');
        riskTrendChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: '平均风险分',
                        data: avgRisk,
                        borderColor: '#e53e3e',
                        backgroundColor: 'rgba(229, 62, 62, 0.1)',
                        fill: true,
                        tension: 0.4
                    },
                    {
                        label: '高风险数量',
                        data: highRisk,
                        borderColor: '#e53e3e',
                        backgroundColor: 'rgba(229, 62, 62, 0.2)',
                        fill: false,
                        tension: 0.4
                    },
                    {
                        label: '中风险数量',
                        data: mediumRisk,
                        borderColor: '#d69e2e',
                        backgroundColor: 'rgba(214, 158, 46, 0.2)',
                        fill: false,
                        tension: 0.4
                    },
                    {
                        label: '低风险数量',
                        data: lowRisk,
                        borderColor: '#38a169',
                        backgroundColor: 'rgba(56, 161, 105, 0.2)',
                        fill: false,
                        tension: 0.4
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                aspectRatio: 2.5,
                plugins: {
                    legend: {
                        position: 'top'
                    },
                    tooltip: {
                        mode: 'index',
                        intersect: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    } catch (error) {
        console.error('加载风险趋势失败:', error);
        // 显示错误信息
        const ctx = document.getElementById('riskTrendChart');
        ctx.style.height = '300px';
        ctx.style.display = 'flex';
        ctx.style.alignItems = 'center';
        ctx.style.justifyContent = 'center';
        ctx.style.color = '#718096';
        ctx.style.fontSize = '16px';
        ctx.getContext('2d').clearRect(0, 0, ctx.width, ctx.height);
        ctx.innerHTML = '<div style="text-align: center;">无法加载风险趋势数据</div>';
    }
}

async function loadSentimentDistribution() {
    try {
        let data;
        
        try {
            const response = await fetch(`${API_BASE}/dashboard/sentiment-distribution`);
            data = await response.json();
        } catch (apiError) {
            console.log('API调用失败，使用模拟数据');
            // 使用模拟数据，增加数据量
            data = {
                positive: Math.floor(Math.random() * 5000) + 3000,
                negative: Math.floor(Math.random() * 3000) + 1500,
                neutral: Math.floor(Math.random() * 4000) + 2000
            };
        }
        
        if (sentimentPieChart) {
            sentimentPieChart.destroy();
        }
        
        const ctx = document.getElementById('sentimentPieChart').getContext('2d');
        sentimentPieChart = new Chart(ctx, {
            type: 'pie',
            data: {
                labels: ['正面', '负面', '中性'],
                datasets: [{
                    data: [data.positive, data.negative, data.neutral],
                    backgroundColor: [
                        '#38a169',
                        '#e53e3e',
                        '#718096'
                    ],
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                aspectRatio: 1.2,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    } catch (error) {
        console.error('加载舆情分布失败:', error);
        // 显示错误信息
        const ctx = document.getElementById('sentimentPieChart');
        ctx.style.height = '300px';
        ctx.style.display = 'flex';
        ctx.style.alignItems = 'center';
        ctx.style.justifyContent = 'center';
        ctx.style.color = '#718096';
        ctx.style.fontSize = '16px';
        ctx.getContext('2d').clearRect(0, 0, ctx.width, ctx.height);
        ctx.innerHTML = '<div style="text-align: center;">无法加载舆情分布数据</div>';
    }
}

async function loadAlerts() {
    try {
        let alerts;
        
        try {
            const response = await fetch(`${API_BASE}/alerts?status=pending&limit=20`);
            alerts = await response.json();
        } catch (apiError) {
            console.log('API调用失败，使用模拟数据');
            // 使用模拟数据
            alerts = generateMockAlerts(15);
        }
        
        const container = document.getElementById('alert-list-container');
        
        if (alerts.length === 0) {
            container.innerHTML = '<div class="text-center py-4 text-muted">暂无预警</div>';
            return;
        }
        
        container.innerHTML = alerts.map(alert => `
            <div class="alert-item alert-${alert.alert_level}">
                <div class="alert-content">
                    <div class="alert-title">
                        <i class="fas fa-exclamation-circle me-2"></i>
                        ${alert.message}
                    </div>
                    <div class="alert-time">
                        <i class="fas fa-clock me-1"></i>
                        ${formatDateTime(alert.created_at)}
                    </div>
                </div>
            </div>
        `).join('');
    } catch (error) {
        console.error('加载预警失败:', error);
        // 使用模拟数据作为后备
        const alerts = generateMockAlerts(15);
        const container = document.getElementById('alert-list-container');
        container.innerHTML = alerts.map(alert => `
            <div class="alert-item alert-${alert.alert_level}">
                <div class="alert-content">
                    <div class="alert-title">
                        <i class="fas fa-exclamation-circle me-2"></i>
                        ${alert.message}
                    </div>
                    <div class="alert-time">
                        <i class="fas fa-clock me-1"></i>
                        ${formatDateTime(alert.created_at)}
                    </div>
                </div>
            </div>
        `).join('');
    }
}

async function loadHotStocks() {
    try {
        let stocks;
        
        try {
            const response = await fetch(`${API_BASE}/stocks`);
            stocks = await response.json();
        } catch (apiError) {
            console.log('API调用失败，使用模拟数据');
            // 使用模拟数据
            stocks = generateMockStocks();
        }
        
        const container = document.getElementById('hot-stock-container');
        
        const hotStocks = stocks.slice(0, 10);
        
        container.innerHTML = hotStocks.map(stock => `
            <div class="stock-item">
                <div>
                    <span class="stock-code">${stock.stock_code}</span>
                    <span class="stock-name">${stock.stock_name}</span>
                </div>
                <div class="stock-change">
                    <span class="badge bg-secondary">${stock.sector}</span>
                </div>
            </div>
        `).join('');
    } catch (error) {
        console.error('加载热点股票失败:', error);
        // 使用模拟数据作为后备
        const stocks = generateMockStocks();
        const container = document.getElementById('hot-stock-container');
        const hotStocks = stocks.slice(0, 10);
        container.innerHTML = hotStocks.map(stock => `
            <div class="stock-item">
                <div>
                    <span class="stock-code">${stock.stock_code}</span>
                    <span class="stock-name">${stock.stock_name}</span>
                </div>
                <div class="stock-change">
                    <span class="badge bg-secondary">${stock.sector}</span>
                </div>
            </div>
        `).join('');
    }
}

function updateRiskTrend(granularity) {
    currentGranularity = granularity;
    
    document.querySelectorAll('.time-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    event.target.classList.add('active');
    
    loadRiskTrend();
}



function refreshDashboard() {
    const btn = document.getElementById('refreshBtn');
    btn.classList.add('refreshing');
    
    loadDashboardData().finally(() => {
        setTimeout(() => {
            btn.classList.remove('refreshing');
        }, 500);
    });
}

function showLoading() {
    document.getElementById('loadingOverlay').style.display = 'flex';
}

function hideLoading() {
    document.getElementById('loadingOverlay').style.display = 'none';
}

function formatDateTime(dateStr) {
    const date = new Date(dateStr);
    return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function showNotification(message, type) {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    notification.style.cssText = 'top: 20px; right: 20px; z-index: 10000; min-width: 300px;';
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 3000);
}
