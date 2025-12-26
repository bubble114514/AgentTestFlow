from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    TestCaseViewSet, TestSuiteViewSet, TestExecutionViewSet, TestRunViewSet, TestRunExecutionViewSet,
    TestTypeViewSet, TestStatusViewSet, TestPriorityViewSet, RequirementViewSet, RequirementImportViewSet
)

router = DefaultRouter()
router.register(r'test-cases', TestCaseViewSet, basename='test-case')
router.register(r'test-suites', TestSuiteViewSet, basename='test-suite')
router.register(r'test-executions', TestExecutionViewSet, basename='test-execution')
router.register(r'test-runs', TestRunViewSet, basename='test-run')
router.register(r'test-run-executions', TestRunExecutionViewSet, basename='test-run-execution')
router.register(r'requirements', RequirementViewSet, basename='requirement')
router.register(r'requirements-import', RequirementImportViewSet, basename='requirement-import')

# 添加枚举视图
enum_router = DefaultRouter()
enum_router.register(r'test-types', TestTypeViewSet, basename='test-type')
enum_router.register(r'test-statuses', TestStatusViewSet, basename='test-status')
enum_router.register(r'test-priorities', TestPriorityViewSet, basename='test-priority')

urlpatterns = [
    path('', include(router.urls)),
    path('enums/', include(enum_router.urls)),
]
