import CONFIG from '../config/index.js';
import api from '../api/index.js';
import { showLoading, hideLoading, showSuccess, showError, formatDate, getStatusLabel, getTypeLabel, getPriorityClass, getStatusClass } from '../utils/index.js';

let testCases = [];
let testSuites = [];

export async function renderTestCasesPage(container) {
    showLoading();

    try {
        const [casesResponse, suitesResponse] = await Promise.all([
            api.testCases.list(),
            api.testSuites.list()
        ]);

        testCases = casesResponse.results || casesResponse;
        testSuites = suitesResponse.results || suitesResponse;

        container.innerHTML = `
            <div class="container">
                <div class="page-header" style="padding: 20px; text-align: center;">
                    <h1 style="font-size: 1.8em;">📋 测试用例管理</h1>
                    <p>管理您的自动化测试用例</p>
                </div>

                <div class="card">
                    <div class="card-header">
                        <h2>测试用例列表</h2>
                        <button class="btn btn-primary" onclick="showModal('testCaseModal')">➕ 创建用例</button>
                    </div>
                    <div class="card-body">
                        <div class="form-row" style="margin-bottom: 20px;">
                            <div class="form-group" style="margin-bottom: 0;">
                                <input type="text" id="caseSearch" placeholder="搜索用例名称..."
                                       oninput="filterTestCases()">
                            </div>
                            <div class="form-group" style="margin-bottom: 0;">
                                <select id="caseTypeFilter" onchange="filterTestCases()">
                                    <option value="">全部类型</option>
                                    <option value="UI">UI测试</option>
                                    <option value="API">API测试</option>
                                    <option value="UNIT">单元测试</option>
                                </select>
                            </div>
                            <div class="form-group" style="margin-bottom: 0;">
                                <select id="casePriorityFilter" onchange="filterTestCases()">
                                    <option value="">全部优先级</option>
                                    <option value="HIGH">高</option>
                                    <option value="MEDIUM">中</option>
                                    <option value="LOW">低</option>
                                </select>
                            </div>
                        </div>

                        <div id="testCasesTable">
                            ${renderTestCasesTable(testCases)}
                        </div>
                    </div>
                </div>
            </div>
        `;

        window.filterTestCases = filterTestCases;
        window.handleTestCaseSubmit = handleTestCaseSubmit;
        window.executeTestCase = executeTestCase;
        window.deleteTestCase = deleteTestCase;

    } catch (error) {
        console.error('Test cases page error:', error);
        showError('加载测试用例失败');
        container.innerHTML = `<div class="container"><div class="empty-state"><h3>加载失败</h3><p>${error.message}</p></div></div>`;
    } finally {
        hideLoading();
    }
}

function renderTestCasesTable(cases) {
    if (!cases || cases.length === 0) {
        return `
            <div class="empty-state">
                <div class="empty-state-icon">📋</div>
                <h3>暂无测试用例</h3>
                <p>创建您的第一个测试用例开始自动化测试之旅</p>
                <button class="btn btn-primary" onclick="showModal('testCaseModal')">创建第一个用例</button>
            </div>
        `;
    }

    let html = `
        <table>
            <thead>
                <tr>
                    <th>名称</th>
                    <th>类型</th>
                    <th>优先级</th>
                    <th>状态</th>
                    <th>所属套件</th>
                    <th>创建时间</th>
                    <th>操作</th>
                </tr>
            </thead>
            <tbody>
    `;

    cases.forEach(testCase => {
        const priorityClass = getPriorityClass(testCase.priority);
        const statusClass = getStatusClass(testCase.status);
        const statusLabel = getStatusLabel(testCase.status);
        const typeLabel = getTypeLabel(testCase.test_type);
        const suiteName = testCase.test_suite?.name || '-';

        html += `
            <tr>
                <td>
                    <strong>${testCase.name}</strong>
                    ${testCase.description ? `<br><small style="color: #999;">${testCase.description}</small>` : ''}
                </td>
                <td>${typeLabel}</td>
                <td class="${priorityClass}">${testCase.priority}</td>
                <td><span class="status-badge ${statusClass}">${statusLabel}</span></td>
                <td>${suiteName}</td>
                <td>${formatDate(testCase.created_at)}</td>
                <td>
                    <button class="btn btn-success btn-sm" onclick="executeTestCase(${testCase.id})">▶️ 执行</button>
                    <button class="btn btn-danger btn-sm" onclick="deleteTestCase(${testCase.id})">🗑️ 删除</button>
                </td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    return html;
}

function filterTestCases() {
    const searchTerm = document.getElementById('caseSearch').value.toLowerCase();
    const typeFilter = document.getElementById('caseTypeFilter').value;
    const priorityFilter = document.getElementById('casePriorityFilter').value;

    const filtered = testCases.filter(testCase => {
        const matchesSearch = testCase.name.toLowerCase().includes(searchTerm) ||
                             (testCase.description && testCase.description.toLowerCase().includes(searchTerm));
        const matchesType = !typeFilter || testCase.test_type === typeFilter;
        const matchesPriority = !priorityFilter || testCase.priority === priorityFilter;

        return matchesSearch && matchesType && matchesPriority;
    });

    document.getElementById('testCasesTable').innerHTML = renderTestCasesTable(filtered);
}

async function handleTestCaseSubmit(event) {
    event.preventDefault();
    const form = event.target;
    const formData = new FormData(form);

    const data = {
        name: formData.get('name'),
        test_type: formData.get('test_type'),
        priority: formData.get('priority'),
        description: formData.get('description') || '',
        test_suite: formData.get('test_suite') || null
    };

    const testSteps = formData.get('test_steps');
    if (testSteps && testSteps.trim()) {
        try {
            data.test_steps = JSON.parse(testSteps);
        } catch (e) {
            showError('测试步骤必须是有效的JSON格式');
            return;
        }
    }

    showLoading();

    try {
        await api.testCases.create(data);
        showSuccess('测试用例创建成功');
        closeModal('testCaseModal');
        form.reset();

        const [casesResponse] = await Promise.all([api.testCases.list()]);
        testCases = casesResponse.results || casesResponse;
        document.getElementById('testCasesTable').innerHTML = renderTestCasesTable(testCases);

        if (typeof window.loadDashboardData === 'function') {
            window.loadDashboardData();
        }

    } catch (error) {
        console.error('Create test case error:', error);
        showError(`创建失败: ${error.message}`);
    } finally {
        hideLoading();
    }
}

async function executeTestCase(id) {
    showLoading();

    try {
        await api.testCases.execute(id);
        showSuccess('测试执行已启动');

        setTimeout(async () => {
            const [casesResponse] = await Promise.all([api.testCases.list()]);
            testCases = casesResponse.results || casesResponse;
            document.getElementById('testCasesTable').innerHTML = renderTestCasesTable(testCases);
        }, 2000);

    } catch (error) {
        console.error('Execute test case error:', error);
        showError(`执行失败: ${error.message}`);
    } finally {
        hideLoading();
    }
}

async function deleteTestCase(id) {
    if (!confirm('确定要删除此测试用例吗？此操作不可撤销。')) {
        return;
    }

    showLoading();

    try {
        await api.testCases.delete(id);
        showSuccess('测试用例已删除');

        testCases = testCases.filter(c => c.id !== id);
        document.getElementById('testCasesTable').innerHTML = renderTestCasesTable(testCases);

        if (typeof window.loadDashboardData === 'function') {
            window.loadDashboardData();
        }

    } catch (error) {
        console.error('Delete test case error:', error);
        showError(`删除失败: ${error.message}`);
    } finally {
        hideLoading();
    }
}

export default renderTestCasesPage;
