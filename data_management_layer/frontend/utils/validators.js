export function isEmpty(value) {
    if (value === null || value === undefined) return true;
    if (typeof value === 'string') return value.trim() === '';
    if (Array.isArray(value)) return value.length === 0;
    if (typeof value === 'object') return Object.keys(value).length === 0;
    return false;
}

export function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

export function isValidUrl(url) {
    try {
        new URL(url);
        return true;
    } catch {
        return false;
    }
}

export function isValidName(name) {
    return name && name.trim().length >= 2 && name.trim().length <= 100;
}

export function isValidDescription(description) {
    return !description || description.length <= 1000;
}

export function isValidPriority(priority) {
    return ['HIGH', 'MEDIUM', 'LOW'].includes(priority);
}

export function isValidTestType(type) {
    return ['UI', 'API', 'UNIT'].includes(type);
}

export function isValidStatus(status) {
    const validStatuses = [
        'CREATED', 'PENDING', 'RUNNING', 'PASSED',
        'FAILED', 'SKIPPED', 'BLOCKED', 'ANALYZING',
        'ANALYZED', 'GENERATING', 'COMPLETED'
    ];
    return validStatuses.includes(status);
}

export function isPositiveInteger(value) {
    return Number.isInteger(value) && value > 0;
}

export function isNonNegativeNumber(value) {
    return typeof value === 'number' && value >= 0;
}

export function validateTestCase(data) {
    const errors = [];

    if (!isValidName(data.name)) {
        errors.push('用例名称必须为2-100个字符');
    }

    if (!isValidTestType(data.test_type)) {
        errors.push('测试类型必须是 UI、API 或 UNIT');
    }

    if (!isValidPriority(data.priority)) {
        errors.push('优先级必须是 HIGH、MEDIUM 或 LOW');
    }

    if (!isValidDescription(data.description)) {
        errors.push('描述不能超过1000个字符');
    }

    if (data.test_data && typeof data.test_data !== 'object') {
        errors.push('测试数据必须是对象格式');
    }

    return {
        isValid: errors.length === 0,
        errors
    };
}

export function validateTestSuite(data) {
    const errors = [];

    if (!isValidName(data.name)) {
        errors.push('套件名称必须为2-100个字符');
    }

    if (!isValidDescription(data.description)) {
        errors.push('描述不能超过1000个字符');
    }

    if (data.test_cases && !Array.isArray(data.test_cases)) {
        errors.push('测试用例列表必须是数组格式');
    }

    return {
        isValid: errors.length === 0,
        errors
    };
}

export function validateRequirement(data) {
    const errors = [];

    if (!isValidName(data.title)) {
        errors.push('需求标题必须为2-100个字符');
    }

    if (!isValidDescription(data.description)) {
        errors.push('描述不能超过1000个字符');
    }

    if (data.file && data.file.size > 10 * 1024 * 1024) {
        errors.push('文件大小不能超过10MB');
    }

    return {
        isValid: errors.length === 0,
        errors
    };
}

export function sanitizeInput(input) {
    if (typeof input !== 'string') return input;

    return input
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#x27;')
        .trim();
}

export function escapeHtml(html) {
    const div = document.createElement('div');
    div.textContent = html;
    return div.innerHTML;
}
