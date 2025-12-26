import CONFIG from '../config/index.js';
import api from '../api/index.js';
import { showLoading, hideLoading, showSuccess, showError, formatDate, getStatusLabel, getTypeLabel, getPriorityClass, getStatusClass } from '../utils/index.js';

export async function renderDashboard(container) {
    showLoading();

    try {
        const [cases, suites, executions] = await Promise.all([
            api.testCases.list(),
            api.testSuites.list(),
            api.testExecutions.list()
        ]);

        const testCases = cases.results || cases;
        const testSuites = suites.results || suites;
        const testExecutions = executions.results || executions;

        const stats = {
            totalCases: testCases.length,
            totalSuites: testSuites.length,
            passedTests: testExecutions.filter(e => e.status === 'PASSED').length,
            failedTests: testExecutions.filter(e => e.status === 'FAILED').length
        };

        container.innerHTML = `
            <div class="container">
                <div class="stats-grid">
                    <div class="stat-card" onclick="navigateTo('/test-cases')" style="cursor: pointer;">
                        <div class="stat-icon">📋</div>
                        <h3>${stats.totalCases}</h3>
                        <p>测试用例</p>
                    </div>
                    <div class="stat-card" onclick="navigateTo('/test-suites')" style="cursor: pointer;">
                        <div class="stat-icon">📁</div>
                        <h3>${stats.totalSuites}</h3>
                        <p>测试套件</p>
                    </div>
                    <div class="stat-card stat-success">
                        <div class="stat-icon">✅</div>
                        <h3>${stats.passedTests}</h3>
                        <p>已通过</p>
                    </div>
                    <div class="stat-card stat-danger">
                        <div class="stat-icon">❌</div>
                        <h3>${stats.failedTests}</h3>
                        <p>已失败</p>
                    </div>
                </div>

                <div class="grid grid-2">
                    <div class="card">
                        <div class="card-header">
                            <h2>📋 最新测试用例</h2>
                            <button class="btn btn-sm btn-primary" onclick="showModal('testCaseModal')">创建用例</button>
                        </div>
                        <div class="card-body">
                            ${renderRecentTestCases(testCases.slice(0, 5))}
                        </div>
                    </div>

                    <div class="card">
                        <div class="card-header">
                            <h2>📁 测试套件</h2>
                            <button class="btn btn-sm btn-primary" onclick="showModal('testSuiteModal')">创建套件</button>
                        </div>
                        <div class="card-body">
                            ${renderTestSuitesList(testSuites.slice(0, 5))}
                        </div>
                    </div>
                </div>

                <div class="card">
                    <div class="card-header">
                        <h2>📊 执行概览</h2>
                    </div>
                    <div class="card-body">
                        ${renderExecutionOverview(testExecutions.slice(0, 10))}
                    </div>
                </div>

                <div class="card">
                    <div class="card-header">
                        <h2>📝 快速开始</h2>
                    </div>
                    <div class="card-body">
                        <div class="grid grid-3">
                            <div class="quick-action" onclick="navigateTo('/test-cases'); showModal('testCaseModal')">
                                <div class="quick-action-icon">➕</div>
                                <h4>创建测试用例</h4>
                                <p>编写新的自动化测试脚本</p>
                            </div>
                            <div class="quick-action" onclick="navigateTo('/requirements')">
                                <div class="quick-action-icon">📤</div>
                                <h4>提交需求文档</h4>
                                <p>AI自动生成测试用例</p>
                            </div>
                            <div class="quick-action" onclick="navigateTo('/executions')">
                                <div class="quick-action-icon">▶️</div>
                                <h4>查看执行记录</h4>
                                <p>追踪测试执行结果</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;

        window.loadDashboardData = loadDashboardData;

    } catch (error) {
        console.error('Dashboard error:', error);
        showError('加载仪表盘数据失败');
        container.innerHTML = `<div class="container"><div class="empty-state"><h3>加载失败</h3><p>${error.message}</p></div></div>`;
    } finally {
        hideLoading();
    }
}

function renderRecentTestCases(cases) {
    if (!cases || cases.length === 0) {
        return '<div class="empty-state"><p>暂无测试用例</p></div>';
    }

    let html = '<table><thead><tr><th>名称</th><th>类型</th><th>优先级</th><th>状态</th><th>创建时间</th></tr></thead><tbody>';

    cases.forEach(testCase => {
        html += `
            <tr>
                <td><strong>${testCase.name}</strong></td>
                <td>${getTypeLabel(testCase.test_type)}</td>
                <td class="${getPriorityClass(testCase.priority)}">${testCase.priority}</td>
                <td><span class="status-badge ${getStatusClass(testCase.status)}">${getStatusLabel(testCase.status)}</span></td>
                <td>${formatDate(testCase.created_at)}</td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    return html;
}

function renderTestSuitesList(suites) {
    if (!suites || suites.length === 0) {
        return '<div class="empty-state"><p>暂无测试套件</p></div>';
    }

    let html = '<table><thead><tr><th>套件名称</th><th>用例数量</th><th>创建时间</th></tr></thead><tbody>';

    suites.forEach(suite => {
        const caseCount = suite.test_cases ? suite.test_cases.length : 0;
        html += `
            <tr>
                <td><strong>${suite.name}</strong></td>
                <td><span class="status-badge status-pending">${caseCount} 个用例</span></td>
                <td>${formatDate(suite.created_at)}</td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    return html;
}

function renderExecutionOverview(executions) {
    if (!executions || executions.length === 0) {
        return '<div class="empty-state"><p>暂无执行记录</p></div>';
    }

    let html = '<table><thead><tr><th>测试用例</th><th>状态</th><th>执行时长</th><th>执行人</th><th>执行时间</th></tr></thead><tbody>';

    executions.forEach(exec => {
        html += `
            <tr>
                <td>${exec.test_case?.name || '未知'}</td>
                <td><span class="status-badge ${getStatusClass(exec.status)}">${getStatusLabel(exec.status)}</span></td>
                <td>${exec.duration ? exec.duration.toFixed(2) + 's' : '-'}</td>
                <td>${exec.executed_by?.username || '-'}</td>
                <td>${formatDate(exec.executed_at)}</td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    return html;
}

async function loadDashboardData() {
    try {
        const [cases, suites, executions] = await Promise.all([
            api.testCases.list(),
            api.testSuites.list(),
            api.testExecutions.list()
        ]);

        const testCases = cases.results || cases;
        const testSuites = suites.results || suites;
        const testExecutions = executions.results || executions;

        const stats = {
            totalCases: testCases.length,
            totalSuites: testSuites.length,
            passedTests: testExecutions.filter(e => e.status === 'PASSED').length,
            failedTests: testExecutions.filter(e => e.status === 'FAILED').length
        };

        document.getElementById('totalCases').textContent = stats.totalCases;
        document.getElementById('totalSuites').textContent = stats.totalSuites;
        document.getElementById('passedTests').textContent = stats.passedTests;
        document.getElementById('failedTests').textContent = stats.failedTests;

    } catch (error) {
        console.error('Failed to load dashboard data:', error);
    }
}

export default renderDashboard;
