import CONFIG from '../config/index.js';
import api from '../api/index.js';
import { showLoading, hideLoading, showSuccess, showError, formatDate, getStatusLabel, getStatusClass } from '../utils/index.js';

let testExecutions = [];

export async function renderExecutionsPage(container) {
    showLoading();

    try {
        const response = await api.testExecutions.list();
        testExecutions = response.results || response;

        container.innerHTML = `
            <div class="container">
                <div class="page-header" style="padding: 20px; text-align: center;">
                    <h1 style="font-size: 1.8em;">▶️ 执行记录</h1>
                    <p>查看测试执行历史和结果</p>
                </div>

                <div class="card">
                    <div class="card-header">
                        <h2>执行记录列表</h2>
                    </div>
                    <div class="card-body">
                        <div class="form-row" style="margin-bottom: 20px;">
                            <div class="form-group" style="margin-bottom: 0;">
                                <select id="executionStatusFilter" onchange="filterExecutions()">
                                    <option value="">全部状态</option>
                                    <option value="PASSED">通过</option>
                                    <option value="FAILED">失败</option>
                                    <option value="RUNNING">执行中</option>
                                    <option value="PENDING">待执行</option>
                                </select>
                            </div>
                            <div class="form-group" style="margin-bottom: 0;">
                                <input type="date" id="executionDateFilter" onchange="filterExecutions()">
                            </div>
                        </div>

                        <div id="executionsTable">
                            ${renderExecutionsTable(testExecutions)}
                        </div>
                    </div>
                </div>
            </div>
        `;

        window.filterExecutions = filterExecutions;
        window.viewExecutionDetail = viewExecutionDetail;

    } catch (error) {
        console.error('Executions page error:', error);
        showError('加载执行记录失败');
        container.innerHTML = `<div class="container"><div class="empty-state"><h3>加载失败</h3><p>${error.message}</p></div></div>`;
    } finally {
        hideLoading();
    }
}

function renderExecutionsTable(executions) {
    if (!executions || executions.length === 0) {
        return `
            <div class="empty-state">
                <div class="empty-state-icon">▶️</div>
                <h3>暂无执行记录</h3>
                <p>执行测试用例后将在此显示记录</p>
            </div>
        `;
    }

    let html = `
        <table>
            <thead>
                <tr>
                    <th>测试用例</th>
                    <th>状态</th>
                    <th>执行时长</th>
                    <th>执行人</th>
                    <th>执行时间</th>
                    <th>操作</th>
                </tr>
            </thead>
            <tbody>
    `;

    executions.forEach(exec => {
        const statusClass = getStatusClass(exec.status);
        const statusLabel = getStatusLabel(exec.status);

        html += `
            <tr>
                <td>${exec.test_case?.name || '未知'}</td>
                <td><span class="status-badge ${statusClass}">${statusLabel}</span></td>
                <td>${exec.duration ? exec.duration.toFixed(2) + 's' : '-'}</td>
                <td>${exec.executed_by?.username || '-'}</td>
                <td>${formatDate(exec.executed_at)}</td>
                <td>
                    <button class="btn btn-primary btn-sm" onclick="viewExecutionDetail(${exec.id})">查看详情</button>
                </td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    return html;
}

function filterExecutions() {
    const statusFilter = document.getElementById('executionStatusFilter').value;
    const dateFilter = document.getElementById('executionDateFilter').value;

    const filtered = testExecutions.filter(exec => {
        const matchesStatus = !statusFilter || exec.status === statusFilter;
        let matchesDate = true;

        if (dateFilter) {
            const execDate = new Date(exec.executed_at).toISOString().split('T')[0];
            matchesDate = execDate === dateFilter;
        }

        return matchesStatus && matchesDate;
    });

    document.getElementById('executionsTable').innerHTML = renderExecutionsTable(filtered);
}

async function viewExecutionDetail(id) {
    showLoading();

    try {
        const execution = await api.testExecutions.get(id);

        const modalContent = `
            <div class="execution-detail">
                <div class="form-group">
                    <label>测试用例</label>
                    <p>${execution.test_case?.name || '未知'}</p>
                </div>
                <div class="form-row">
                    <div class="form-group">
                        <label>状态</label>
                        <p><span class="status-badge ${getStatusClass(execution.status)}">${getStatusLabel(execution.status)}</span></p>
                    </div>
                    <div class="form-group">
                        <label>执行时长</label>
                        <p>${execution.duration ? execution.duration.toFixed(2) + 's' : '-'}</p>
                    </div>
                </div>
                <div class="form-row">
                    <div class="form-group">
                        <label>执行人</label>
                        <p>${execution.executed_by?.username || '-'}</p>
                    </div>
                    <div class="form-group">
                        <label>执行时间</label>
                        <p>${formatDate(execution.executed_at)}</p>
                    </div>
                </div>
                ${execution.error_message ? `
                    <div class="form-group">
                        <label>错误信息</label>
                        <pre style="background: #f8f9fa; padding: 15px; border-radius: 8px; overflow-x: auto;">${execution.error_message}</pre>
                    </div>
                ` : ''}
                ${execution.logs ? `
                    <div class="form-group">
                        <label>执行日志</label>
                        <pre style="background: #f8f9fa; padding: 15px; border-radius: 8px; overflow-x: auto; max-height: 300px;">${execution.logs}</pre>
                    </div>
                ` : ''}
            </div>
        `;

        const modal = document.createElement('div');
        modal.className = 'modal active';
        modal.innerHTML = `
            <div class="modal-content modal-lg">
                <div class="modal-header">
                    <h3>执行详情</h3>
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
        console.error('View execution detail error:', error);
        showError(`加载详情失败: ${error.message}`);
    } finally {
        hideLoading();
    }
}

export default renderExecutionsPage;
