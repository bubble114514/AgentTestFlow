export function createStatCard(stats) {
    return `
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-icon">📋</div>
                <h3 id="totalCases">${stats.totalCases || 0}</h3>
                <p>测试用例</p>
            </div>
            <div class="stat-card">
                <div class="stat-icon">📁</div>
                <h3 id="totalSuites">${stats.totalSuites || 0}</h3>
                <p>测试套件</p>
            </div>
            <div class="stat-card stat-success">
                <div class="stat-icon">✅</div>
                <h3 id="passedTests">${stats.passedTests || 0}</h3>
                <p>已通过</p>
            </div>
            <div class="stat-card stat-danger">
                <div class="stat-icon">❌</div>
                <h3 id="failedTests">${stats.failedTests || 0}</h3>
                <p>已失败</p>
            </div>
        </div>
    `;
}

export function createHeader(activePage = 'dashboard') {
    const pages = [
        { path: '/', label: '仪表盘', icon: '📊' },
        { path: '/test-cases', label: '测试用例', icon: '📋' },
        { path: '/test-suites', label: '测试套件', icon: '📁' },
        { path: '/executions', label: '执行记录', icon: '▶️' },
        { path: '/test-runs', label: '测试批次', icon: '🚀' },
        { path: '/requirements', label: '需求管理', icon: '📝' }
    ];

    const navLinks = pages.map(page => `
        <a href="${page.path}"
           data-route="${page.path}"
           class="nav-link ${activePage === page.path ? 'active' : ''}">
            <span>${page.icon}</span>
            <span>${page.label}</span>
        </a>
    `).join('');

    return `
        <header class="page-header">
            <h1>🤖 AI 自动化测试平台</h1>
            <p>智能生成测试用例，自动执行测试任务</p>
        </header>
        <nav class="main-nav">
            ${navLinks}
        </nav>
    `;
}

export function createFooter() {
    const currentYear = new Date().getFullYear();
    return `
        <footer class="main-footer">
            <p>&copy; ${currentYear} AI 自动化测试平台. 技术支持: AgentTestFlow Team</p>
        </footer>
    `;
}

export function createModal(id, title, content, actions = '') {
    return `
        <div class="modal" id="${id}">
            <div class="modal-content">
                <div class="modal-header">
                    <h3>${title}</h3>
                    <button class="modal-close" onclick="closeModal('${id}')">&times;</button>
                </div>
                <div class="modal-body">
                    ${content}
                </div>
                ${actions ? `<div class="modal-footer">${actions}</div>` : ''}
            </div>
        </div>
    `;
}

export function createTestCaseModal(suites = []) {
    const suiteOptions = suites.map(s => `<option value="${s.id}">${s.name}</option>`).join('');

    return createModal('testCaseModal', '创建测试用例', `
        <form id="testCaseForm" onsubmit="handleTestCaseSubmit(event)">
            <div class="form-group">
                <label for="caseName">用例名称 *</label>
                <input type="text" id="caseName" name="name" required minlength="2" maxlength="100"
                       placeholder="请输入测试用例名称">
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label for="caseType">测试类型 *</label>
                    <select id="caseType" name="test_type" required>
                        <option value="">请选择</option>
                        <option value="UI">UI测试</option>
                        <option value="API">API测试</option>
                        <option value="UNIT">单元测试</option>
                    </select>
                </div>
                <div class="form-group">
                    <label for="casePriority">优先级 *</label>
                    <select id="casePriority" name="priority" required>
                        <option value="">请选择</option>
                        <option value="HIGH">高</option>
                        <option value="MEDIUM">中</option>
                        <option value="LOW">低</option>
                    </select>
                </div>
            </div>
            <div class="form-group">
                <label for="caseDescription">描述</label>
                <textarea id="caseDescription" name="description" rows="3"
                          placeholder="请输入测试用例描述"></textarea>
            </div>
            <div class="form-group">
                <label for="caseSuite">所属套件</label>
                <select id="caseSuite" name="test_suite">
                    <option value="">无</option>
                    ${suiteOptions}
                </select>
            </div>
            <div class="form-group">
                <label for="caseSteps">测试步骤 (JSON)</label>
                <textarea id="caseSteps" name="test_steps" rows="4"
                          placeholder='[{"step": 1, "action": "打开页面", "expected": "页面正常显示"}]'
                          style="font-family: monospace;"></textarea>
            </div>
            <div class="form-actions">
                <button type="button" class="btn btn-secondary" onclick="closeModal('testCaseModal')">取消</button>
                <button type="submit" class="btn btn-primary">创建</button>
            </div>
        </form>
    `);
}

export function createTestSuiteModal() {
    return createModal('testSuiteModal', '创建测试套件', `
        <form id="testSuiteForm" onsubmit="handleTestSuiteSubmit(event)">
            <div class="form-group">
                <label for="suiteName">套件名称 *</label>
                <input type="text" id="suiteName" name="name" required minlength="2" maxlength="100"
                       placeholder="请输入测试套件名称">
            </div>
            <div class="form-group">
                <label for="suiteDescription">描述</label>
                <textarea id="suiteDescription" name="description" rows="3"
                          placeholder="请输入测试套件描述"></textarea>
            </div>
            <div class="form-actions">
                <button type="button" class="btn btn-secondary" onclick="closeModal('testSuiteModal')">取消</button>
                <button type="submit" class="btn btn-primary">创建</button>
            </div>
        </form>
    `);
}

export function createRequirementModal() {
    return createModal('requirementModal', '提交需求文档', `
        <form id="requirementForm" onsubmit="handleRequirementSubmit(event)">
            <div class="form-group">
                <label for="reqTitle">需求标题 *</label>
                <input type="text" id="reqTitle" name="title" required minlength="2" maxlength="100"
                       placeholder="请输入需求标题">
            </div>
            <div class="form-group">
                <label for="reqDescription">需求描述</label>
                <textarea id="reqDescription" name="description" rows="4"
                          placeholder="请详细描述需求内容"></textarea>
            </div>
            <div class="form-group">
                <label for="reqFile">需求文档 (支持 .txt, .md, .pdf)</label>
                <input type="file" id="reqFile" name="file" accept=".txt,.md,.pdf">
            </div>
            <div class="form-actions">
                <button type="button" class="btn btn-secondary" onclick="closeModal('requirementModal')">取消</button>
                <button type="submit" class="btn btn-primary">提交</button>
            </div>
        </form>
    `);
}

export function createLoadingSpinner() {
    return `<div id="loadingSpinner" class="loading-spinner"></div>`;
}

export function createToastContainer() {
    return `<div id="toastContainer" class="toast-container"></div>`;
}

export function createEmptyState(message, actionLabel, actionHandler) {
    if (actionLabel && actionHandler) {
        return `
            <div class="empty-state">
                <div class="empty-state-icon">📭</div>
                <h3>暂无数据</h3>
                <p>${message}</p>
                <button class="btn btn-primary" onclick="${actionHandler}">${actionLabel}</button>
            </div>
        `;
    }
    return `
        <div class="empty-state">
            <div class="empty-state-icon">📭</div>
            <h3>暂无数据</h3>
            <p>${message}</p>
        </div>
    `;
}

export function createProgressBar(value, max = 100, showLabel = true) {
    const percentage = Math.min(100, Math.max(0, (value / max) * 100));
    return `
        <div class="progress-bar">
            <div class="progress-bar-fill" style="width: ${percentage}%"></div>
        </div>
        ${showLabel ? `<small>${value}/${max} (${percentage.toFixed(1)}%)</small>` : ''}
    `;
}

export function createBadge(text, type = 'default') {
    return `<span class="status-badge status-${type}">${text}</span>`;
}
