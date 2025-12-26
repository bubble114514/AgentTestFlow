class Store {
    constructor() {
        this.state = {};
        this.listeners = new Set();
        this.storageKey = null;
    }

    init(initialState = {}, storageKey = null) {
        this.state = { ...initialState };
        this.storageKey = storageKey;

        if (storageKey) {
            const savedState = localStorage.getItem(storageKey);
            if (savedState) {
                try {
                    this.state = { ...this.state, ...JSON.parse(savedState) };
                } catch (e) {
                    console.error('Failed to parse stored state:', e);
                }
            }
        }
    }

    getState() {
        return { ...this.state };
    }

    setState(partialState) {
        this.state = { ...this.state, ...partialState };

        if (this.storageKey) {
            localStorage.setItem(this.storageKey, JSON.stringify(this.state));
        }

        this.notify();
    }

    subscribe(listener) {
        this.listeners.add(listener);
        return () => this.listeners.delete(listener);
    }

    notify() {
        this.listeners.forEach(listener => listener(this.state));
    }

    reset() {
        this.state = {};
        if (this.storageKey) {
            localStorage.removeItem(this.storageKey);
        }
        this.notify();
    }
}

export const appStore = new Store();
appStore.init({
    user: null,
    isAuthenticated: false,
    theme: 'light',
    sidebarCollapsed: false
}, 'app_state');

export const testCasesStore = new Store();
testCasesStore.init({
    cases: [],
    selectedCase: null,
    filters: {},
    pagination: {
        page: 1,
        pageSize: 20,
        total: 0
    }
}, 'test_cases_state');

export const testSuitesStore = new Store();
testSuitesStore.init({
    suites: [],
    selectedSuite: null,
    filters: {},
    pagination: {
        page: 1,
        pageSize: 20,
        total: 0
    }
}, 'test_suites_state');

export const executionsStore = new Store();
executionsStore.init({
    executions: [],
    currentExecution: null,
    filters: {},
    pagination: {
        page: 1,
        pageSize: 20,
        total: 0
    }
}, 'executions_state');

export const requirementsStore = new Store();
requirementsStore.init({
    requirements: [],
    selectedRequirement: null,
    filters: {},
    pagination: {
        page: 1,
        pageSize: 20,
        total: 0
    }
}, 'requirements_state');

export default {
    app: appStore,
    testCases: testCasesStore,
    testSuites: testSuitesStore,
    executions: executionsStore,
    requirements: requirementsStore
};
