/**
 * 报告导出功能模块
 */

// API基础路径 - 自动检测当前主机地址
const API_BASE_URL = window.location.protocol + '//' + window.location.hostname + ':8000';

// 当前报告数据
let currentReportData = null;

/**
 * 导出报告
 * @param {string} format - 导出格式 ('pdf' 或 'excel')
 */
async function exportReport(format) {
    const loadingOverlay = document.getElementById('loadingOverlay');
    loadingOverlay.style.display = 'flex';
    
    try {
        // 构建报告数据
        const reportData = buildReportData();
        
        let endpoint, filename, mimeType;
        
        if (format === 'pdf') {
            endpoint = '/api/reports/export/pdf';
            filename = `report_${new Date().toISOString().slice(0,10)}.pdf`;
            mimeType = 'application/pdf';
        } else if (format === 'excel' || format === 'word') {
            endpoint = '/api/reports/export/excel';
            filename = `report_${new Date().toISOString().slice(0,10)}.xlsx`;
            mimeType = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
        } else {
            throw new Error('不支持的导出格式');
        }
        
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ report_data: reportData })
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || '导出失败');
        }
        
        // 下载文件
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
        
        showToast('success', '导出成功', `报告已成功导出为${format.toUpperCase()}格式`);
        
    } catch (error) {
        console.error('导出失败:', error);
        showToast('error', '导出失败', error.message);
    } finally {
        loadingOverlay.style.display = 'none';
    }
}

/**
 * 构建报告数据
 */
function buildReportData() {
    const reportTitle = document.querySelector('.report-title')?.textContent || '市场分析报告';
    const reportDate = document.getElementById('reportDate')?.textContent || new Date().toLocaleDateString('zh-CN');
    
    const summaryContent = document.getElementById('summaryContent')?.innerText || '';
    const marketContent = document.getElementById('marketContent')?.innerText || '';
    const stocksContent = document.getElementById('stocksContent')?.innerText || '';
    const industryContent = document.getElementById('industryContent')?.innerText || '';
    const outlookContent = document.getElementById('outlookContent')?.innerText || '';
    
    return {
        title: reportTitle,
        date: reportDate,
        content: {
            executive_summary: summaryContent,
            market_overview: {
                sentiment: {
                    total_count: 1250,
                    avg_sentiment_score: 0.65,
                    positive_count: 812,
                    negative_count: 125,
                    neutral_count: 313
                },
                risk: {
                    avg_risk_score: 52.3,
                    high_count: 15,
                    medium_count: 45,
                    low_count: 120
                }
            },
            high_risk_stocks: [
                { stock_code: '000002', alert_type: '舆情风险', alert_level: 'high', trigger_condition: '负面舆情激增' },
                { stock_code: '002594', alert_type: '波动风险', alert_level: 'high', trigger_condition: '价格波动超阈值' }
            ],
            hot_events: [
                { event_title: '新能源政策利好', keywords: ['新能源', '政策', '补贴'], heat_score: 95.5 },
                { event_title: '银行板块业绩预告', keywords: ['银行', '业绩', '增长'], heat_score: 88.2 }
            ]
        },
        generated_at: new Date().toISOString()
    };
}

/**
 * 显示提示消息
 */
function showToast(type, title, message) {
    // 创建toast元素
    const toastContainer = document.getElementById('toastContainer') || createToastContainer();
    
    const toast = document.createElement('div');
    toast.className = `toast show align-items-center text-white bg-${type === 'success' ? 'success' : 'danger'} border-0`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                <strong>${title}</strong><br>${message}
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    toastContainer.appendChild(toast);
    
    // 3秒后自动移除
    setTimeout(() => {
        toast.remove();
    }, 3000);
}

/**
 * 创建toast容器
 */
function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toastContainer';
    container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
    container.style.zIndex = '9999';
    document.body.appendChild(container);
    return container;
}

/**
 * 刷新数据
 */
function refreshData() {
    const refreshBtn = document.getElementById('refreshBtn');
    const icon = refreshBtn.querySelector('i');
    icon.classList.add('refreshing');
    
    // 重新获取数据
    fetchReportHistory();
    
    setTimeout(() => {
        icon.classList.remove('refreshing');
    }, 1000);
}
