import CONFIG from '../config/index.js';
import api from '../api/index.js';
import { showLoading, hideLoading, showSuccess, showError, formatDate, getStatusLabel, getStatusClass, calculatePassRate } from '../utils/index.js';

let testRuns = [];

export async function renderTestRunsPage(container) {
    showLoading();

    try {
        const response = await api.testRuns.list();
        testRuns = response.results || response;

        container.innerHTML = `
            <div class="container">
                <div class="page-header" style="padding: 20px; text-align: center;">
                    <h1 style="font-size: 1.8em;">🚀 测试批次</h1>
                    <p>管理测试批次和批量执行任务</p>
                </div>

                <div class="card">
                    <div class="card-header">
                        <h2>测试批次列表</h2>
                        <button class="btn btn-primary" onclick="showCreateRunModal()">➕ 创建批次</button>
                    </div>
                    <div class="card-body">
                        <div id="testRunsTable">
                            ${renderTestRunsTable(testRuns)}
                        </div>
                    </div>
                </div>
            </div>
        `;

        window.filterTestRuns = filterTestRuns;
        window.viewRunDetail = viewRunDetail;
        window.executeTestRun = executeTestRun;

    } catch (error) {
        console.error('Test runs page error:', error);
        showError('加载测试批次失败');
        container.innerHTML = `<div class="container"><div class="empty-state"><h3>加载失败</h3><p>${error.message}</p></div></div>`;
    } finally {
        hideLoading();
    }
}

function renderTestRunsTable(runs) {
    if (!runs || runs.length === 0) {
        return `
            <div class="empty-state">
                <div class="empty-state-icon">🚀</div>
                <h3>暂无测试批次</h3>
                <p>创建测试批次来批量执行测试任务</p>
            </div>
        `;
    }

    let html = `
        <table>
            <thead>
                <tr>
                    <th>批次名称</th>
                    <th>测试套件</th>
                    <th>执行进度</th>
                    <th>通过率</th>
                    <th>执行人</th>
                    <th>执行时间</th>
                    <th>操作</th>
                </tr>
            </thead>
            <tbody>
    `;

    runs.forEach(run => {
        const passRate = calculatePassRate(run.passed_tests, run.total_tests);
        const statusClass = run.failed_tests > 0 ? 'status-failed' : 'status-passed';

        html += `
            <tr>
                <td><strong>${run.name}</strong></td>
                <td>${run.test_suite?.name || '-'}</td>
                <td>
                    <div class="progress-bar">
                        <div class="progress-bar-fill" style="width: ${passRate}%"></div>
                    </div>
                    <small>${run.total_tests} / ${run.passed_tests} / ${run.failed_tests}</small>
                </td>
                <td><span class="status-badge ${statusClass}">${passRate}%</span></td>
                <td>${run.executed_by?.username || '-'}</td>
                <td>${formatDate(run.executed_at)}</td>
                <td>
                    <button class="btn btn-primary btn-sm" onclick="viewRunDetail(${run.id})">查看详情</button>
                    <button class="btn btn-success btn-sm" onclick="executeTestRun(${run.id})">▶️ 重新执行</button>
                </td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    return html;
}

function filterTestRuns() {
    const searchTerm = document.getElementById('runSearch').value.toLowerCase();

    const filtered = testRuns.filter(run => {
        return run.name.toLowerCase().includes(searchTerm) ||
               (run.test_suite?.name && run.test_suite.name.toLowerCase().includes(searchTerm));
    });

    document.getElementById('testRunsTable').innerHTML = renderTestRunsTable(filtered);
}

function showCreateRunModal() {
    showToast('创建测试批次功能开发中', 'info');
}

async function viewRunDetail(id) {
    showLoading();

    try {
        const run = await api.testRuns.get(id);

        const passRate = calculatePassRate(run.passed_tests, run.total_tests);

        const modalContent = `
            <div class="run-detail">
                <div class="form-group">
                    <label>批次名称</label>
                    <p><strong>${run.name}</strong></p>
                </div>
                <div class="form-group">
                    <label>测试套件</label>
                    <p>${run.test_suite?.name || '-'}</p>
                </div>
                <div class="stats-grid">
                    <div class="stat-card">
                        <h3>${run.total_tests}</h3>
                        <p>总数</p>
                    </div>
                    <div class="stat-card stat-success">
                        <h3>${run.passed_tests}</h3>
                        <p>通过</p>
                    </div>
                    <div class="stat-card stat-danger">
                        <h3>${run.failed_tests}</h3>
                        <p>失败</p>
                    </div>
                    <div class="stat-card">
                        <h3>${passRate}%</h3>
                        <p>通过率</p>
                    </div>
                </div>
                <div class="form-row">
                    <div class="form-group">
                        <label>执行人</label>
                        <p>${run.executed_by?.username || '-'}</p>
                    </div>
                    <div class="form-group">
                        <label>执行时间</label>
                        <p>${formatDate(run.executed_at)}</p>
                    </div>
                </div>
                ${run.started_at ? `
                    <div class="form-row">
                        <div class="form-group">
                            <label>开始时间</label>
                            <p>${formatDate(run.started_at)}</p>
                        </div>
                        <div class="form-group">
                            <label>结束时间</label>
                            <p>${formatDate(run.completed_at)}</p>
                        </div>
                    </div>
                ` : ''}
            </div>
        `;

        const modal = document.createElement('div');
        modal.className = 'modal active';
        modal.innerHTML = `
            <div class="modal-content modal-lg">
                <div class="modal-header">
                    <h3>批次详情</h3>
                    <button class="modal-close" onclick="this.closest('.modal').remove()">&times;</button>
                </div>
                <div class="modal-body">
                    ${modalContent}
                </div>
            </div>
        `;

        document.body.appendChild(modal);

        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.remove();
            }
        });

    } catch (error) {
        console.error('View run detail error:', error);
        showError(`加载详情失败: ${error.message}`);
    } finally {
        hideLoading();
    }
}

async function executeTestRun(id) {
    showLoading();

    try {
        await api.testRuns.execute(id);
        showSuccess('测试批次执行已启动');

        setTimeout(async () => {
            const response = await api.testRuns.list();
            testRuns = response.results || response;
            document.getElementById('testRunsTable').innerHTML = renderTestRunsTable(testRuns);
        }, 2000);

    } catch (error) {
        console.error('Execute test run error:', error);
        showError(`执行失败: ${error.message}`);
    } finally {
        hideLoading();
    }
}

export default renderTestRunsPage;
