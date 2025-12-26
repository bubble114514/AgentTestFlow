import CONFIG from '../config/index.js';
import api from '../api/index.js';
import { showLoading, hideLoading, showSuccess, showError, formatDate } from '../utils/index.js';

let testSuites = [];

export async function renderTestSuitesPage(container) {
    showLoading();

    try {
        const response = await api.testSuites.list();
        testSuites = response.results || response;

        container.innerHTML = `
            <div class="container">
                <div class="page-header" style="padding: 20px; text-align: center;">
                    <h1 style="font-size: 1.8em;">📁 测试套件管理</h1>
                    <p>组织和管理您的测试套件</p>
                </div>

                <div class="card">
                    <div class="card-header">
                        <h2>测试套件列表</h2>
                        <button class="btn btn-primary" onclick="showModal('testSuiteModal')">➕ 创建套件</button>
                    </div>
                    <div class="card-body">
                        <div id="testSuitesTable">
                            ${renderTestSuitesTable(testSuites)}
                        </div>
                    </div>
                </div>
            </div>
        `;

        window.handleTestSuiteSubmit = handleTestSuiteSubmit;
        window.deleteTestSuite = deleteTestSuite;
        window.executeTestSuite = executeTestSuite;

    } catch (error) {
        console.error('Test suites page error:', error);
        showError('加载测试套件失败');
        container.innerHTML = `<div class="container"><div class="empty-state"><h3>加载失败</h3><p>${error.message}</p></div></div>`;
    } finally {
        hideLoading();
    }
}

function renderTestSuitesTable(suites) {
    if (!suites || suites.length === 0) {
        return `
            <div class="empty-state">
                <div class="empty-state-icon">📁</div>
                <h3>暂无测试套件</h3>
                <p>创建您的第一个测试套件来组织测试用例</p>
                <button class="btn btn-primary" onclick="showModal('testSuiteModal')">创建第一个套件</button>
            </div>
        `;
    }

    let html = `
        <table>
            <thead>
                <tr>
                    <th>套件名称</th>
                    <th>描述</th>
                    <th>用例数量</th>
                    <th>创建时间</th>
                    <th>操作</th>
                </tr>
            </thead>
            <tbody>
    `;

    suites.forEach(suite => {
        const caseCount = suite.test_cases ? suite.test_cases.length : 0;
        html += `
            <tr>
                <td><strong>${suite.name}</strong></td>
                <td>${suite.description || '-'}</td>
                <td><span class="status-badge status-pending">${caseCount} 个用例</span></td>
                <td>${formatDate(suite.created_at)}</td>
                <td>
                    <button class="btn btn-success btn-sm" onclick="executeTestSuite(${suite.id})">▶️ 执行</button>
                    <button class="btn btn-danger btn-sm" onclick="deleteTestSuite(${suite.id})">🗑️ 删除</button>
                </td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    return html;
}

async function handleTestSuiteSubmit(event) {
    event.preventDefault();
    const form = event.target;
    const formData = new FormData(form);

    const data = {
        name: formData.get('name'),
        description: formData.get('description') || ''
    };

    showLoading();

    try {
        await api.testSuites.create(data);
        showSuccess('测试套件创建成功');
        closeModal('testSuiteModal');
        form.reset();

        const response = await api.testSuites.list();
        testSuites = response.results || response;
        document.getElementById('testSuitesTable').innerHTML = renderTestSuitesTable(testSuites);

        if (typeof window.loadDashboardData === 'function') {
            window.loadDashboardData();
        }

    } catch (error) {
        console.error('Create test suite error:', error);
        showError(`创建失败: ${error.message}`);
    } finally {
        hideLoading();
    }
}

async function deleteTestSuite(id) {
    if (!confirm('确定要删除此测试套件吗？套件内的用例不会被删除。')) {
        return;
    }

    showLoading();

    try {
        await api.testSuites.delete(id);
        showSuccess('测试套件已删除');

        testSuites = testSuites.filter(s => s.id !== id);
        document.getElementById('testSuitesTable').innerHTML = renderTestSuitesTable(testSuites);

        if (typeof window.loadDashboardData === 'function') {
            window.loadDashboardData();
        }

    } catch (error) {
        console.error('Delete test suite error:', error);
        showError(`删除失败: ${error.message}`);
    } finally {
        hideLoading();
    }
}

async function executeTestSuite(id) {
    showLoading();

    try {
        await api.testSuites.execute(id);
        showSuccess('测试套件执行已启动');

        setTimeout(async () => {
            const response = await api.testSuites.list();
            testSuites = response.results || response;
            document.getElementById('testSuitesTable').innerHTML = renderTestSuitesTable(testSuites);
        }, 2000);

    } catch (error) {
        console.error('Execute test suite error:', error);
        showError(`执行失败: ${error.message}`);
    } finally {
        hideLoading();
    }
}

export default renderTestSuitesPage;
