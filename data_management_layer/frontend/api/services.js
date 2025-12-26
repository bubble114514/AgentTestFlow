export const testCasesAPI = {
    list: (params = {}) => {
        const queryString = new URLSearchParams(params).toString();
        return api.get(`/test-cases/${queryString ? `?${queryString}` : ''}`);
    },
    get: (id) => api.get(`/test-cases/${id}/`),
    create: (data) => api.post('/test-cases/', data),
    update: (id, data) => api.put(`/test-cases/${id}/`, data),
    delete: (id) => api.delete(`/test-cases/${id}/`),
    execute: (id) => api.post(`/test-cases/${id}/execute/`),
    bulkDelete: (ids) => api.post('/test-cases/bulk-delete/', { ids })
};

export const testSuitesAPI = {
    list: (params = {}) => {
        const queryString = new URLSearchParams(params).toString();
        return api.get(`/test-suites/${queryString ? `?${queryString}` : ''}`);
    },
    get: (id) => api.get(`/test-suites/${id}/`),
    create: (data) => api.post('/test-suites/', data),
    update: (id, data) => api.put(`/test-suites/${id}/`, data),
    delete: (id) => api.delete(`/test-suites/${id}/`),
    execute: (id) => api.post(`/test-suites/${id}/execute/`)
};

export const testExecutionsAPI = {
    list: (params = {}) => {
        const queryString = new URLSearchParams(params).toString();
        return api.get(`/test-executions/${queryString ? `?${queryString}` : ''}`);
    },
    get: (id) => api.get(`/test-executions/${id}/`),
    logs: (id) => api.get(`/test-executions/${id}/logs/`)
};

export const testRunsAPI = {
    list: (params = {}) => {
        const queryString = new URLSearchParams(params).toString();
        return api.get(`/test-runs/${queryString ? `?${queryString}` : ''}`);
    },
    get: (id) => api.get(`/test-runs/${id}/`),
    create: (data) => api.post('/test-runs/', data),
    execute: (id) => api.post(`/test-runs/${id}/execute/`),
    report: (id) => api.get(`/test-runs/${id}/report/`)
};

export const requirementsAPI = {
    list: (params = {}) => {
        const queryString = new URLSearchParams(params).toString();
        return api.get(`/requirements/${queryString ? `?${queryString}` : ''}`);
    },
    get: (id) => api.get(`/requirements/${id}/`),
    create: (data) => api.post('/requirements/', data),
    update: (id, data) => api.put(`/requirements/${id}/`, data),
    delete: (id) => api.delete(`/requirements/${id}/`),
    analyze: (id) => api.post(`/requirements/${id}/analyze/`),
    generateCases: (id) => api.post(`/requirements/${id}/generate-cases/`)
};

export default {
    testCases: testCasesAPI,
    testSuites: testSuitesAPI,
    testExecutions: testExecutionsAPI,
    testRuns: testRunsAPI,
    requirements: requirementsAPI
};
