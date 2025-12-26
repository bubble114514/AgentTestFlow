from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.conf import settings
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from .models import TestCase, TestSuite, TestExecution, TestRun, TestRunExecution, TestType, TestStatus, TestPriority, Requirement, RequirementStatus
from .serializers import (
    TestCaseSerializer, TestSuiteSerializer, TestExecutionSerializer, TestRunSerializer, TestRunExecutionSerializer,
    TestTypeSerializer, TestStatusSerializer, TestPrioritySerializer, RequirementSerializer, RequirementDetailSerializer
)

class TestCaseViewSet(viewsets.ModelViewSet):
    queryset = TestCase.objects.all()
    serializer_class = TestCaseSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['post'], url_path='execute')
    def execute_test(self, request, pk=None):
        """执行测试用例"""
        test_case = self.get_object()
        
        # 这里可以集成测试执行引擎
        # 目前只是模拟执行
        test_execution = TestExecution.objects.create(
            test_case=test_case,
            status=TestStatus.RUNNING,
            executed_by=request.user
        )
        
        # 模拟执行完成
        test_execution.status = TestStatus.PASSED
        test_execution.duration = 1.5
        test_execution.save()
        
        # 更新测试用例的最后执行信息
        test_case.last_executed_at = test_execution.executed_at
        test_case.last_executed_by = request.user
        test_case.status = TestStatus.PASSED
        test_case.save()
        
        serializer = TestExecutionSerializer(test_execution)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class TestSuiteViewSet(viewsets.ModelViewSet):
    queryset = TestSuite.objects.all()
    serializer_class = TestSuiteSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class TestExecutionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TestExecution.objects.all()
    serializer_class = TestExecutionSerializer
    permission_classes = [IsAuthenticated]

class TestRunViewSet(viewsets.ModelViewSet):
    queryset = TestRun.objects.all()
    serializer_class = TestRunSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save(executed_by=self.request.user)
    
    @action(detail=True, methods=['post'], url_path='execute')
    def execute_test_run(self, request, pk=None):
        """执行测试批次"""
        test_run = self.get_object()
        test_cases = test_run.test_suite.test_cases.all() if test_run.test_suite else []
        
        test_executions = []
        passed_count = 0
        failed_count = 0
        
        for test_case in test_cases:
            test_execution = TestExecution.objects.create(
                test_case=test_case,
                status=TestStatus.RUNNING,
                executed_by=request.user
            )
            
            # 模拟执行完成
            import random
            status_choice = random.choice([TestStatus.PASSED, TestStatus.FAILED])
            test_execution.status = status_choice
            test_execution.duration = random.uniform(0.5, 5.0)
            
            if status_choice == TestStatus.FAILED:
                test_execution.error_message = "模拟测试失败"
                failed_count += 1
            else:
                passed_count += 1
            
            test_execution.save()
            test_executions.append(test_execution)
            
            # 更新测试用例信息
            test_case.last_executed_at = test_execution.executed_at
            test_case.last_executed_by = request.user
            test_case.status = status_choice
            test_case.save()
            
            # 创建执行批次与执行结果的关联
            TestRunExecution.objects.create(
                test_run=test_run,
                test_execution=test_execution
            )
        
        # 更新测试批次统计信息
        test_run.total_tests = len(test_cases)
        test_run.passed_tests = passed_count
        test_run.failed_tests = failed_count
        test_run.skipped_tests = len(test_cases) - passed_count - failed_count
        test_run.save()
        
        serializer = TestRunSerializer(test_run)
        return Response(serializer.data)

class TestRunExecutionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TestRunExecution.objects.all()
    serializer_class = TestRunExecutionSerializer
    permission_classes = [IsAuthenticated]

class TestTypeViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]
    
    def list(self, request):
        """获取测试类型列表"""
        test_types = [{'value': value, 'label': label} for value, label in TestType.choices]
        serializer = TestTypeSerializer(test_types, many=True)
        return Response(serializer.data)

class TestStatusViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]
    
    def list(self, request):
        """获取测试状态列表"""
        test_statuses = [{'value': value, 'label': label} for value, label in TestStatus.choices]
        serializer = TestStatusSerializer(test_statuses, many=True)
        return Response(serializer.data)

class TestPriorityViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]
    
    def list(self, request):
        """获取测试优先级列表"""
        test_priorities = [{'value': value, 'label': label} for value, label in TestPriority.choices]
        serializer = TestPrioritySerializer(test_priorities, many=True)
        return Response(serializer.data)

class RequirementViewSet(viewsets.ModelViewSet):
    queryset = Requirement.objects.all()
    serializer_class = RequirementSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return RequirementDetailSerializer
        return RequirementSerializer
    
    @action(detail=True, methods=['post'], url_path='analyze')
    def analyze_requirement(self, request, pk=None):
        """分析需求文档，生成测试用例"""
        import traceback
        import logging
        logger = logging.getLogger(__name__)
        
        requirement = self.get_object()
        
        if not requirement.content or len(requirement.content.strip()) < 10:
            return Response({
                'error': '需求文档内容为空或内容过短，无法进行分析。请确保已正确导入需求文档内容。'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if '[需要安装' in requirement.content or '[不支持' in requirement.content:
            return Response({
                'error': '需求文档未能正确解析。请重新导入文件，确保使用支持的文件格式（txt, md, docx, json, yaml, yml）。'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        requirement.status = RequirementStatus.ANALYZING
        requirement.save()
        
        try:
            from intelligent_decision_layer.agent_engine.requirement_agent import RequirementAgent
            agent = RequirementAgent()
            result = agent.analyze_requirement(requirement.content)
            
            import json
            try:
                analysis_result = json.loads(result) if isinstance(result, str) else result
            except:
                analysis_result = {"raw_result": result}
            
            requirement.analysis_result = analysis_result
            requirement.status = RequirementStatus.ANALYZED
            requirement.analyzed_at = timezone.now()
            requirement.save()
            
            return Response({
                'message': '需求分析完成',
                'analysis_result': analysis_result
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            error_detail = traceback.format_exc()
            logger.error(f"需求分析失败: {error_detail}")
            requirement.status = RequirementStatus.FAILED
            requirement.error_message = f"{type(e).__name__}: {str(e)}"
            requirement.save()
            return Response({
                'error': f"分析失败: {type(e).__name__}: {str(e)}",
                'detail': error_detail if settings.DEBUG else None
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['post'], url_path='generate')
    def generate_test_cases(self, request, pk=None):
        """根据分析结果生成测试用例"""
        import json as json_module
        requirement = self.get_object()
        
        if requirement.status != RequirementStatus.ANALYZED:
            return Response({
                'error': '请先完成需求分析'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        requirement.status = RequirementStatus.GENERATING
        requirement.save()
        
        try:
            analysis_result = requirement.analysis_result
            generated_cases = []
            
            if analysis_result:
                features = analysis_result.get('features') or analysis_result.get('功能点列表') or []
                
                if not features:
                    summary = analysis_result.get('analysis_summary', '') or analysis_result.get('analysis_summary', '')
                    if summary:
                        import re
                        lines = summary.split('\n')
                        for line in lines:
                            line = line.strip()
                            if line and (line.startswith('## ') or line.startswith('### ') or line.startswith('- ') or line.startswith('* ')):
                                feature_name = re.sub(r'^##+\s*|^[-*]\s*', '', line).strip()
                                if feature_name and len(feature_name) < 100:
                                    test_case = TestCase.objects.create(
                                        name=f"[{requirement.title}] {feature_name}",
                                        description=summary[:200],
                                        test_type=TestType.API,
                                        priority=TestPriority.MEDIUM,
                                        status=TestStatus.CREATED,
                                        steps='["根据需求文档分析生成"]',
                                        expected_result='符合需求文档描述的功能要求',
                                        created_by=request.user
                                    )
                                    generated_cases.append(TestCaseSerializer(test_case).data)
                
                for i, feature in enumerate(features):
                    if isinstance(feature, dict):
                        test_case = TestCase.objects.create(
                            name=f"[{requirement.title}] {feature.get('名称', feature.get('name', f'功能点{i+1}'))}",
                            description=feature.get('描述', feature.get('description', '')),
                            test_type=TestType.API,
                            priority=TestPriority.MEDIUM,
                            status=TestStatus.CREATED,
                            steps=json_module.dumps(feature.get('测试要点', feature.get('test_points', []))),
                            expected_result=feature.get('预期结果', feature.get('expected_result', '')),
                            created_by=request.user
                        )
                    else:
                        test_case = TestCase.objects.create(
                            name=f"[{requirement.title}] {feature}",
                            description='',
                            test_type=TestType.API,
                            priority=TestPriority.MEDIUM,
                            status=TestStatus.CREATED,
                            steps='[]',
                            expected_result='',
                            created_by=request.user
                        )
                    generated_cases.append(TestCaseSerializer(test_case).data)
            
            requirement.generated_test_cases = generated_cases
            requirement.status = RequirementStatus.COMPLETED
            requirement.save()
            
            return Response({
                'message': f'成功生成 {len(generated_cases)} 个测试用例',
                'test_cases': generated_cases
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            error_detail = traceback.format_exc()
            requirement.status = RequirementStatus.FAILED
            requirement.error_message = f"{type(e).__name__}: {str(e)}"
            requirement.save()
            return Response({
                'error': f"生成失败: {type(e).__name__}: {str(e)}",
                'detail': error_detail if settings.DEBUG else None
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@method_decorator(csrf_exempt, name='dispatch')
class RequirementImportViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]
    
    def list(self, request):
        return Response({'message': '需求文档导入API'})
    
    @method_decorator(csrf_exempt)
    def create(self, request):
        """导入并解析需求文档文件"""
        try:
            title = request.data.get('title', '').strip()
            description = request.data.get('description', '').strip()
            file_obj = request.FILES.get('file')
            
            if not file_obj:
                return Response({'error': '请上传文件'}, status=status.HTTP_400_BAD_REQUEST)
            
            if not title:
                title = file_obj.name
            
            content = self.parse_file(file_obj)
            
            requirement = Requirement.objects.create(
                title=title,
                description=description,
                content=content,
                status=RequirementStatus.PENDING,
                created_by=request.user
            )
            
            return Response(
                RequirementSerializer(requirement).data,
                status=status.HTTP_201_CREATED
            )
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def parse_file(self, file_obj):
        """解析不同格式的文件"""
        filename = file_obj.name.lower()
        
        if filename.endswith('.json'):
            content = file_obj.read().decode('utf-8')
            import json
            data = json.loads(content)
            if isinstance(data, dict):
                return json.dumps(data, ensure_ascii=False, indent=2)
            return content
        
        elif filename.endswith(('.yaml', '.yml')):
            content = file_obj.read().decode('utf-8')
            try:
                import yaml
                data = yaml.safe_load(content)
                return json.dumps(data, ensure_ascii=False, indent=2)
            except:
                return content
        
        elif filename.endswith('.md'):
            try:
                return file_obj.read().decode('utf-8')
            except UnicodeDecodeError:
                return '[Markdown文件编码错误，无法解析]'
        
        elif filename.endswith('.txt'):
            try:
                return file_obj.read().decode('utf-8')
            except UnicodeDecodeError:
                try:
                    return file_obj.read().decode('gbk')
                except UnicodeDecodeError:
                    return '[文本文件编码错误，无法解析]'
        
        elif filename.endswith('.docx'):
            try:
                from docx import Document
                doc = Document(file_obj)
                paragraphs = []
                for para in doc.paragraphs:
                    if para.text.strip():
                        paragraphs.append(para.text)
                return '\n'.join(paragraphs)
            except ImportError:
                return '[需要安装 python-docx 库才能解析 docx 文件]'
        
        elif filename.endswith('.doc'):
            try:
                import mammoth
                result = mammoth.extract_raw_text(file_obj)
                return result.value if result.value else '[doc文件内容为空]'
            except ImportError:
                return '[需要安装 mammoth 库才能解析 doc 文件: pip install mammoth]'
        
        elif filename.endswith('.pdf'):
            return '[PDF文件解析需要额外配置，请转换为文本格式后导入]'
        
        return '[不支持的文件格式]'
    
    @action(detail=True, methods=['post'], url_path='generate')
    def generate_test_cases(self, request, pk=None):
        """根据分析结果生成测试用例"""
        requirement = self.get_object()
        
        if requirement.status != RequirementStatus.ANALYZED:
            return Response({
                'error': '请先完成需求分析'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        requirement.status = RequirementStatus.GENERATING
        requirement.save()
        
        try:
            analysis_result = requirement.analysis_result
            generated_cases = []
            
            if analysis_result and '功能点列表' in analysis_result:
                for i, feature in enumerate(analysis_result['功能点列表']):
                    test_case = TestCase.objects.create(
                        name=f"[{requirement.title}] {feature.get('名称', f'功能点{i+1}')}",
                        description=feature.get('描述', ''),
                        test_type=TestType.API,
                        priority=TestPriority.MEDIUM,
                        status=TestStatus.CREATED,
                        steps=json.dumps(feature.get('测试要点', [])),
                        expected_result=feature.get('预期结果', ''),
                        created_by=request.user
                    )
                    generated_cases.append(TestCaseSerializer(test_case).data)
            
            requirement.generated_test_cases = generated_cases
            requirement.status = RequirementStatus.COMPLETED
            requirement.save()
            
            return Response({
                'message': f'成功生成 {len(generated_cases)} 个测试用例',
                'test_cases': generated_cases
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            requirement.status = RequirementStatus.FAILED
            requirement.error_message = str(e)
            requirement.save()
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
