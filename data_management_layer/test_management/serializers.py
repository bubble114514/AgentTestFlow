from rest_framework import serializers
from .models import TestCase, TestSuite, TestExecution, TestRun, TestRunExecution, TestType, TestStatus, TestPriority, Requirement, RequirementStatus

class TestCaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestCase
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'last_executed_at', 'last_executed_by']

class TestSuiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestSuite
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by']

class TestExecutionSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestExecution
        fields = '__all__'
        read_only_fields = ['id', 'executed_at', 'executed_by']

class TestRunSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestRun
        fields = '__all__'
        read_only_fields = ['id', 'executed_at', 'executed_by']

class TestRunExecutionSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestRunExecution
        fields = '__all__'
        read_only_fields = ['id']

class TestTypeSerializer(serializers.Serializer):
    value = serializers.CharField()
    label = serializers.CharField()

class TestStatusSerializer(serializers.Serializer):
    value = serializers.CharField()
    label = serializers.CharField()

class TestPrioritySerializer(serializers.Serializer):
    value = serializers.CharField()
    label = serializers.CharField()

class RequirementSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Requirement
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'analyzed_at', 'status', 'analysis_result', 'generated_test_cases', 'error_message']

class RequirementDetailSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Requirement
        fields = '__all__'
        read_only_fields = ['id']
