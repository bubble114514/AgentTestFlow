import CONFIG from '../config/index.js';
import api from '../api/index.js';
import { showLoading, hideLoading, showSuccess, showError, formatDate, getStatusLabel, getStatusClass } from '../utils/index.js';

let requirements = [];

export async function renderRequirementsPage(container) {
    showLoading();

    try {
        const response = await api.requirements.list();
        requirements = response.results || response;

        container.innerHTML = `
            <div class="container">
                <div class="page-header" style="padding: 20px; text-align: center;">
                    <h1 style="font-size: 1.8em;">📝 需求管理</h1>
                    <p>提交需求文档，AI自动生成测试用例</p>
                </div>

                <div class="card">
                    <div class="card-header">
                        <h2>需求列表</h2>
                        <button class="btn btn-primary" onclick="showModal('requirementModal')">📤 提交需求</button>
                    </div>
                    <div class="card-body">
                        <div class="form-row" style="margin-bottom: 20px;">
                            <div class="form-group" style="margin-bottom: 0;">
                                <input type="text" id="reqSearch" placeholder="搜索需求标题..."
                                       oninput="filterRequirements()">
                            </div>
                            <div class="form-group" style="margin-bottom: 0;">
                                <select id="reqStatusFilter" onchange="filterRequirements()">
                                    <option value="">全部状态</option>
                                    <option value="PENDING">待分析</option>
                                    <option value="ANALYZING">分析中</option>
                                    <option value="ANALYZED">已分析</option>
                                    <option value="GENERATING">生成用例中</option>
                                    <option value="COMPLETED">已完成</option>
                                    <option value="FAILED">失败</option>
                                </select>
                            </div>
                        </div>

                        <div id="requirementsTable">
                            ${renderRequirementsTable(requirements)}
                        </div>
                    </div>
                </div>
            </div>
        `;

        window.handleRequirementSubmit = handleRequirementSubmit;
        window.filterRequirements = filterRequirements;
        window.viewRequirementDetail = viewRequirementDetail;
        window.analyzeRequirement = analyzeRequirement;
        window.generateTestCasesFromRequirement = generateTestCasesFromRequirement;
        window.deleteRequirement = deleteRequirement;

    } catch (error) {
        console.error('Requirements page error:', error);
        showError('加载需求列表失败');
        container.innerHTML = `<div class="container"><div class="empty-state"><h3>加载失败</h3><p>${error.message}</p></div></div>`;
    } finally {
        hideLoading();
    }
}

function renderRequirementsTable(reqs) {
    if (!reqs || reqs.length === 0) {
        return `
            <div class="empty-state">
                <div class="empty-state-icon">📝</div>
                <h3>暂无需求文档</h3>
                <p>提交需求文档，AI将自动为您生成测试用例</p>
                <button class="btn btn-primary" onclick="showModal('requirementModal')">提交第一个需求</button>
            </div>
        `;
    }

    let html = `
        <table>
            <thead>
                <tr>
                    <th>需求标题</th>
                    <th>状态</th>
                    <th>关联用例</th>
                    <th>创建人</th>
                    <th>创建时间</th>
                    <th>操作</th>
                </tr>
            </thead>
            <tbody>
    `;

    reqs.forEach(req => {
        const statusClass = getStatusClass(req.status);
        const statusLabel = getStatusLabel(req.status);
        const caseCount = req.generated_cases ? req.generated_cases.length : 0;

        html += `
            <tr>
                <td>
                    <strong>${req.title}</strong>
                    ${req.description ? `<br><small style="color: #999;">${req.description.substring(0, 50)}...</small>` : ''}
                </td>
                <td><span class="status-badge ${statusClass}">${statusLabel}</span></td>
                <td><span class="status-badge status-pending">${caseCount} 个用例</span></td>
                <td>${req.created_by?.username || '-'}</td>
                <td>${formatDate(req.created_at)}</td>
                <td>
                    <button class="btn btn-primary btn-sm" onclick="viewRequirementDetail(${req.id})">查看详情</button>
                    ${req.status === 'PENDING' ? `
                        <button class="btn btn-success btn-sm" onclick="analyzeRequirement(${req.id})">分析</button>
                    ` : ''}
                    ${req.status === 'ANALYZED' ? `
                        <button class="btn btn-warning btn-sm" onclick="generateTestCasesFromRequirement(${req.id})">生成用例</button>
                    ` : ''}
                    <button class="btn btn-danger btn-sm" onclick="deleteRequirement(${req.id})">🗑️ 删除</button>
                </td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    return html;
}

function filterRequirements() {
    const searchTerm = document.getElementById('reqSearch').value.toLowerCase();
    const statusFilter = document.getElementById('reqStatusFilter').value;

    const filtered = requirements.filter(req => {
        const matchesSearch = req.title.toLowerCase().includes(searchTerm) ||
                             (req.description && req.description.toLowerCase().includes(searchTerm));
        const matchesStatus = !statusFilter || req.status === statusFilter;

        return matchesSearch && matchesStatus;
    });

    document.getElementById('requirementsTable').innerHTML = renderRequirementsTable(filtered);
}

async function handleRequirementSubmit(event) {
    event.preventDefault();
    const form = event.target;
    const formData = new FormData(form);

    const data = {
        title: formData.get('title'),
        description: formData.get('description') || ''
    };

    const fileInput = document.getElementById('reqFile');
    if (fileInput && fileInput.files.length > 0) {
        showError('文件上传功能需要在服务端配置，暂支持文本输入');
        return;
    }

    showLoading();

    try {
        await api.requirements.create(data);
        showSuccess('需求提交成功，AI将自动分析并生成测试用例');
        closeModal('requirementModal');
        form.reset();

        const response = await api.requirements.list();
        requirements = response.results || response;
        document.getElementById('requirementsTable').innerHTML = renderRequirementsTable(requirements);

    } catch (error) {
        console.error('Create requirement error:', error);
        showError(`提交失败: ${error.message}`);
    } finally {
        hideLoading();
    }
}

async function viewRequirementDetail(id) {
    showLoading();

    try {
        const req = await api.requirements.get(id);

        const modalContent = `
            <div class="requirement-detail">
                <div class="form-group">
                    <label>需求标题</label>
                    <p><strong>${req.title}</strong></p>
                </div>
                <div class="form-group">
                    <label>需求描述</label>
                    <p>${req.description || '无描述'}</p>
                </div>
                <div class="form-row">
                    <div class="form-group">
                        <label>状态</label>
                        <p><span class="status-badge ${getStatusClass(req.status)}">${getStatusLabel(req.status)}</span></p>
                    </div>
                    <div class="form-group">
                        <label>创建人</label>
                        <p>${req.created_by?.username || '-'}</p>
                    </div>
                </div>
                <div class="form-row">
                    <div class="form-group">
                        <label>创建时间</label>
                        <p>${formatDate(req.created_at)}</p>
                    </div>
                    <div class="form-group">
                        <label>完成时间</label>
                        <p>${req.completed_at ? formatDate(req.completed_at) : '-'}</p>
                    </div>
                </div>
                ${req.analysis_result ? `
                    <div class="form-group">
                        <label>AI分析结果</label>
                        <pre style="background: #f8f9fa; padding: 15px; border-radius: 8px; overflow-x: auto; max-height: 200px;">${JSON.stringify(req.analysis_result, null, 2)}</pre>
                    </div>
                ` : ''}
                ${req.generated_cases && req.generated_cases.length > 0 ? `
                    <div class="form-group">
                        <label>生成的测试用例 (${req.generated_cases.length}个)</label>
                        <ul style="padding-left: 20px;">
                            ${req.generated_cases.map(c => `<li>${c.name} (${c.test_type})</li>`).join('')}
                        </ul>
                    </div>
                ` : ''}
                ${req.error_message ? `
                    <div class="form-group">
                        <label>错误信息</label>
                        <pre style="background: #f8d7da; padding: 15px; border-radius: 8px; color: #721c24;">${req.error_message}</pre>
                    </div>
                ` : ''}
            </div>
        `;

        const modal = document.createElement('div');
        modal.className = 'modal active';
        modal.innerHTML = `
            <div class="modal-content modal-lg">
                <div class="modal-header">
                    <h3>需求详情</h3>
                    <button class="modal-close" onclick="this.closest('.modal').remove()">&times;</button>
                </div>
                <div class="modal-body">
                    ${modalContent}
                </div>
                <div class="modal-footer">
                    ${req.status === 'PENDING' ? `
                        <button class="btn btn-success" onclick="analyzeRequirement(${req.id}); this.closest('.modal').remove();">开始分析</button>
                    ` : ''}
                    ${req.status === 'ANALYZED' ? `
                        <button class="btn btn-warning" onclick="generateTestCasesFromRequirement(${req.id}); this.closest('.modal').remove();">生成用例</button>
                    ` : ''}
                    <button class="btn btn-secondary" onclick="this.closest('.modal').remove()">关闭</button>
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
        console.error('View requirement detail error:', error);
        showError(`加载详情失败: ${error.message}`);
    } finally {
        hideLoading();
    }
}

async function analyzeRequirement(id) {
    showLoading();

    try {
        await api.requirements.analyze(id);
        showSuccess('需求分析已开始，请稍候查看结果');

        setTimeout(async () => {
            const response = await api.requirements.list();
            requirements = response.results || requirements;
            document.getElementById('requirementsTable').innerHTML = renderRequirementsTable(requirements);
        }, 3000);

    } catch (error) {
        console.error('Analyze requirement error:', error);
        showError(`分析失败: ${error.message}`);
    } finally {
        hideLoading();
    }
}

async function generateTestCasesFromRequirement(id) {
    showLoading();

    try {
        await api.requirements.generateCases(id);
        showSuccess('测试用例生成已开始，请稍候查看结果');

        setTimeout(async () => {
            const response = await api.requirements.list();
            requirements = response.results || requirements;
            document.getElementById('requirementsTable').innerHTML = renderRequirementsTable(requirements);
        }, 3000);

    } catch (error) {
        console.error('Generate test cases error:', error);
        showError(`生成失败: ${error.message}`);
    } finally {
        hideLoading();
    }
}

async function deleteRequirement(id) {
    if (!confirm('确定要删除此需求吗？已生成的测试用例不会被删除。')) {
        return;
    }

    showLoading();

    try {
        await api.requirements.delete(id);
        showSuccess('需求已删除');

        requirements = requirements.filter(r => r.id !== id);
        document.getElementById('requirementsTable').innerHTML = renderRequirementsTable(requirements);

    } catch (error) {
        console.error('Delete requirement error:', error);
        showError(`删除失败: ${error.message}`);
    } finally {
        hideLoading();
    }
}

export default renderRequirementsPage;
