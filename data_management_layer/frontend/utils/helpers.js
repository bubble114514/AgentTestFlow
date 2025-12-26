export function showLoading() {
    const spinner = document.getElementById('loadingSpinner');
    if (spinner) spinner.classList.add('active');
}

export function hideLoading() {
    const spinner = document.getElementById('loadingSpinner');
    if (spinner) spinner.classList.remove('active');
}

export function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    container.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 3000);
}

export function showSuccess(message) {
    showToast(message, 'success');
}

export function showError(message) {
    showToast(message, 'error');
}

export function showWarning(message) {
    showToast(message, 'warning');
}

export function formatDate(dateString) {
    if (!dateString) return '-';
    const date = new Date(dateString);
    return date.toLocaleString('zh-CN');
}

export function formatDuration(seconds) {
    if (!seconds) return '-';
    if (seconds < 60) return `${seconds.toFixed(2)}s`;
    const minutes = Math.floor(seconds / 60);
    const secs = (seconds % 60).toFixed(0);
    return `${minutes}m ${secs}s`;
}

export function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

export function formatFileSize(bytes) {
    if (!bytes) return '-';
    const units = ['B', 'KB', 'MB', 'GB'];
    let unitIndex = 0;
    let size = bytes;

    while (size >= 1024 && unitIndex < units.length - 1) {
        size /= 1024;
        unitIndex++;
    }

    return `${size.toFixed(2)} ${units[unitIndex]}`;
}

export function generateId() {
    return Date.now().toString(36) + Math.random().toString(36).substr(2);
}

export function copyToClipboard(text) {
    if (navigator.clipboard) {
        return navigator.clipboard.writeText(text);
    }
    return Promise.reject(new Error('Clipboard API not available'));
}

export function downloadFile(blob, filename) {
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
}

export function getStatusLabel(status) {
    const statusMap = {
        'CREATED': '已创建',
        'PENDING': '待执行',
        'RUNNING': '执行中',
        'PASSED': '通过',
        'FAILED': '失败',
        'SKIPPED': '跳过',
        'BLOCKED': '阻塞',
        'ANALYZING': '分析中',
        'ANALYZED': '已分析',
        'GENERATING': '生成用例中',
        'COMPLETED': '已完成'
    };
    return statusMap[status] || status;
}

export function getTypeLabel(type) {
    const typeMap = {
        'UI': 'UI测试',
        'API': 'API测试',
        'UNIT': '单元测试'
    };
    return typeMap[type] || type;
}

export function getPriorityClass(priority) {
    const classMap = {
        'HIGH': 'priority-high',
        'MEDIUM': 'priority-medium',
        'LOW': 'priority-low'
    };
    return classMap[priority] || '';
}

export function getStatusClass(status) {
    const classMap = {
        'PASSED': 'status-passed',
        'FAILED': 'status-failed',
        'RUNNING': 'status-running',
        'PENDING': 'status-pending',
        'CREATED': 'status-created',
        'SKIPPED': 'status-skipped',
        'BLOCKED': 'status-failed',
        'ANALYZING': 'status-running',
        'ANALYZED': 'status-passed',
        'GENERATING': 'status-running',
        'COMPLETED': 'status-passed'
    };
    return classMap[status] || 'status-pending';
}

export function calculatePassRate(passed, total) {
    if (!total) return 0;
    return ((passed / total) * 100).toFixed(1);
}

export function safeJSONParse(str, defaultValue = null) {
    try {
        return JSON.parse(str);
    } catch {
        return defaultValue;
    }
}

export function getUrlParams() {
    return new URLSearchParams(window.location.search);
}

export function setUrlParam(key, value) {
    const params = getUrlParams();
    params.set(key, value);
    window.history.replaceState({}, '', `${window.location.pathname}?${params}`);
}

export function removeUrlParam(key) {
    const params = getUrlParams();
    params.delete(key);
    window.history.replaceState({}, '', `${window.location.pathname}?${params}`);
}
