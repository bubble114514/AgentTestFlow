const CONFIG = {
    API_BASE_URL: '/api/v1',
    APP_NAME: 'AI 自动化测试平台',
    VERSION: '1.0.0',
    DEFAULT_PAGE_SIZE: 20,
    MAX_PAGE_SIZE: 100,
    DATE_FORMAT: 'YYYY-MM-DD HH:mm:ss',
    STORAGE_KEYS: {
        TOKEN: 'ai_test_token',
        USER: 'ai_test_user',
        THEME: 'ai_test_theme'
    }
};

Object.freeze(CONFIG);
export default CONFIG;
