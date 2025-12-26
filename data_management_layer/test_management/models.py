from django.db import models
from django.contrib.auth.models import User

# 测试类型枚举
class TestType(models.TextChoices):
    UI = 'UI', 'UI测试'
    API = 'API', 'API测试'
    UNIT = 'UNIT', '单元测试'

# 测试状态枚举
class TestStatus(models.TextChoices):
    CREATED = 'CREATED', '已创建'
    PENDING = 'PENDING', '待执行'
    RUNNING = 'RUNNING', '执行中'
    PASSED = 'PASSED', '通过'
    FAILED = 'FAILED', '失败'
    SKIPPED = 'SKIPPED', '跳过'
    BLOCKED = 'BLOCKED', '阻塞'

# 测试优先级枚举
class TestPriority(models.TextChoices):
    HIGH = 'HIGH', '高'
    MEDIUM = 'MEDIUM', '中'
    LOW = 'LOW', '低'

# 需求状态枚举
class RequirementStatus(models.TextChoices):
    PENDING = 'PENDING', '待分析'
    ANALYZING = 'ANALYZING', '分析中'
    ANALYZED = 'ANALYZED', '已分析'
    GENERATING = 'GENERATING', '生成用例中'
    COMPLETED = 'COMPLETED', '已完成'
    FAILED = 'FAILED', '失败'

# 需求文档模型
class Requirement(models.Model):
    title = models.CharField(max_length=500, verbose_name='需求标题')
    description = models.TextField(verbose_name='需求描述', blank=True)
    content = models.TextField(verbose_name='需求内容', help_text='完整的需求文档内容')
    
    # 分析结果
    analysis_result = models.JSONField(verbose_name='分析结果', null=True, blank=True)
    generated_test_cases = models.JSONField(verbose_name='生成的测试用例', null=True, blank=True)
    
    # 状态跟踪
    status = models.CharField(max_length=20, choices=RequirementStatus.choices, default=RequirementStatus.PENDING, verbose_name='处理状态')
    error_message = models.TextField(verbose_name='错误信息', blank=True)
    
    # 元数据
    created_by = models.ForeignKey(User, related_name='requirements', on_delete=models.SET_NULL, null=True, verbose_name='创建人')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    # 分析信息
    analyzed_at = models.DateTimeField(null=True, blank=True, verbose_name='分析完成时间')
    
    class Meta:
        verbose_name = '需求文档'
        verbose_name_plural = '需求文档'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title

# 测试用例模型
class TestCase(models.Model):
    name = models.CharField(max_length=200, verbose_name='测试用例名称')
    description = models.TextField(verbose_name='测试用例描述', blank=True)
    test_type = models.CharField(max_length=10, choices=TestType.choices, verbose_name='测试类型')
    priority = models.CharField(max_length=10, choices=TestPriority.choices, verbose_name='优先级', default=TestPriority.MEDIUM)
    status = models.CharField(max_length=20, choices=TestStatus.choices, verbose_name='状态', default=TestStatus.CREATED)
    
    # 测试内容
    steps = models.TextField(verbose_name='测试步骤', blank=True)  # JSON格式存储测试步骤
    expected_result = models.TextField(verbose_name='预期结果', blank=True)
    actual_result = models.TextField(verbose_name='实际结果', blank=True)
    
    # 元数据
    created_by = models.ForeignKey(User, related_name='created_test_cases', on_delete=models.SET_NULL, null=True, verbose_name='创建人')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    # 执行信息
    last_executed_at = models.DateTimeField(null=True, blank=True, verbose_name='最后执行时间')
    last_executed_by = models.ForeignKey(User, related_name='executed_test_cases', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='最后执行人')
    
    class Meta:
        verbose_name = '测试用例'
        verbose_name_plural = '测试用例'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name

# 测试套件模型
class TestSuite(models.Model):
    name = models.CharField(max_length=200, verbose_name='测试套件名称')
    description = models.TextField(verbose_name='测试套件描述', blank=True)
    test_cases = models.ManyToManyField(TestCase, related_name='test_suites', verbose_name='包含测试用例')
    
    # 元数据
    created_by = models.ForeignKey(User, related_name='created_test_suites', on_delete=models.SET_NULL, null=True, verbose_name='创建人')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '测试套件'
        verbose_name_plural = '测试套件'
    
    def __str__(self):
        return self.name

# 测试执行结果模型
class TestExecution(models.Model):
    test_case = models.ForeignKey(TestCase, related_name='executions', on_delete=models.CASCADE, verbose_name='测试用例')
    status = models.CharField(max_length=20, choices=TestStatus.choices, verbose_name='执行状态')
    
    # 执行信息
    executed_by = models.ForeignKey(User, related_name='test_executions', on_delete=models.SET_NULL, null=True, verbose_name='执行人')
    executed_at = models.DateTimeField(auto_now_add=True, verbose_name='执行时间')
    duration = models.FloatField(verbose_name='执行时长(秒)', default=0.0)
    
    # 结果信息
    error_message = models.TextField(verbose_name='错误信息', blank=True)
    stack_trace = models.TextField(verbose_name='堆栈跟踪', blank=True)
    
    # 报告链接
    allure_report_url = models.URLField(verbose_name='Allure报告链接', blank=True)
    
    class Meta:
        verbose_name = '测试执行结果'
        verbose_name_plural = '测试执行结果'
        ordering = ['-executed_at']
    
    def __str__(self):
        return f'{self.test_case.name} - {self.status} - {self.executed_at}'

# 测试执行批次模型
class TestRun(models.Model):
    name = models.CharField(max_length=200, verbose_name='执行批次名称')
    description = models.TextField(verbose_name='执行批次描述', blank=True)
    test_suite = models.ForeignKey(TestSuite, related_name='test_runs', on_delete=models.SET_NULL, null=True, verbose_name='测试套件')
    
    # 执行信息
    executed_by = models.ForeignKey(User, related_name='test_runs', on_delete=models.SET_NULL, null=True, verbose_name='执行人')
    executed_at = models.DateTimeField(auto_now_add=True, verbose_name='执行时间')
    
    # 统计信息
    total_tests = models.IntegerField(default=0, verbose_name='总测试数')
    passed_tests = models.IntegerField(default=0, verbose_name='通过测试数')
    failed_tests = models.IntegerField(default=0, verbose_name='失败测试数')
    skipped_tests = models.IntegerField(default=0, verbose_name='跳过测试数')
    
    # 报告信息
    allure_report_url = models.URLField(verbose_name='Allure报告链接', blank=True)
    
    class Meta:
        verbose_name = '测试执行批次'
        verbose_name_plural = '测试执行批次'
    
    def __str__(self):
        return self.name

# 测试执行批次与执行结果的关联模型
class TestRunExecution(models.Model):
    test_run = models.ForeignKey(TestRun, related_name='executions', on_delete=models.CASCADE, verbose_name='执行批次')
    test_execution = models.ForeignKey(TestExecution, related_name='test_runs', on_delete=models.CASCADE, verbose_name='执行结果')
    
    class Meta:
        verbose_name = '执行批次-执行结果关联'
        verbose_name_plural = '执行批次-执行结果关联'
    
    def __str__(self):
        return f'{self.test_run.name} - {self.test_execution}'
