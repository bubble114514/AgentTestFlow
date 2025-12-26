import CONFIG from '../config/index.js';
import { showLoading, hideLoading, showError, showSuccess } from '../utils/helpers.js';

let routerInstance = null;

const routes = {
    '/': {
        title: '仪表盘',
        render: () => import('../pages/dashboard.js')
    },
    '/test-cases': {
        title: '测试用例',
        render: () => import('../pages/testCases.js')
    },
    '/test-suites': {
        title: '测试套件',
        render: () => import('../pages/testSuites.js')
    },
    '/executions': {
        title: '执行记录',
        render: () => import('../pages/executions.js')
    },
    '/test-runs': {
        title: '测试批次',
        render: () => import('../pages/testRuns.js')
    },
    '/requirements': {
        title: '需求管理',
        render: () => import('../pages/requirements.js')
    }
};

class Router {
    constructor() {
        this.currentRoute = null;
        this.routes = routes;
        this.init();
    }

    init() {
        window.addEventListener('popstate', () => this.handleRoute());

        document.addEventListener('click', (e) => {
            const link = e.target.closest('[data-route]');
            if (link) {
                e.preventDefault();
                const path = link.getAttribute('data-route');
                this.navigateTo(path);
            }
        });

        this.handleRoute();
    }

    navigateTo(path) {
        if (path === this.currentRoute) return;

        window.history.pushState({}, '', path);
        this.handleRoute();
    }

    async handleRoute() {
        const path = window.location.pathname;
        const route = this.routes[path];

        if (!route) {
            this.navigateTo('/');
            return;
        }

        showLoading();

        try {
            document.title = `${route.title} - ${CONFIG.APP_NAME}`;

            if (this.currentRoute) {
                const prevContent = document.getElementById('mainContent');
                if (prevContent) {
                    prevContent.innerHTML = '';
                }
            }

            const module = await route.render();
            if (module && module.default) {
                await module.default(document.getElementById('mainContent'));
            }

            this.currentRoute = path;

            const navLinks = document.querySelectorAll('[data-route]');
            navLinks.forEach(link => {
                if (link.getAttribute('data-route') === path) {
                    link.classList.add('active');
                } else {
                    link.classList.remove('active');
                }
            });

        } catch (error) {
            console.error('Route error:', error);
            showError(`页面加载失败: ${error.message}`);
        } finally {
            hideLoading();
        }
    }

    getCurrentRoute() {
        return this.currentRoute;
    }

    isActive(path) {
        return this.currentRoute === path;
    }
}

export function getRouter() {
    if (!routerInstance) {
        routerInstance = new Router();
    }
    return routerInstance;
}

export function navigateTo(path) {
    getRouter().navigateTo(path);
}

export default Router;
