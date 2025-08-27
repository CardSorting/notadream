from rest_framework import serializers
from django.contrib.auth.models import User
from .models import ReplicateRequest, UserProfile, CreditTransaction


class ReplicateRequestSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = ReplicateRequest
        fields = ['id', 'username', 'prompt', 'image_urls', 'model_name', 'credit_cost', 'status', 'result_url', 'b2_file_url', 'error_message', 'task_id', 'created_at', 'updated_at']
        read_only_fields = ['id', 'username', 'status', 'result_url', 'b2_file_url', 'error_message', 'task_id', 'created_at', 'updated_at']

    def validate_image_urls(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("image_urls must be a list")
        
        if len(value) == 0:
            raise serializers.ValidationError("At least one image URL is required")
        
        for url in value:
            if not isinstance(url, str):
                raise serializers.ValidationError("All image URLs must be strings")
        
        return value


class ReplicateRequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReplicateRequest
        fields = ['prompt', 'image_urls', 'model_name', 'credit_cost']
        
    def validate_image_urls(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("image_urls must be a list")
        
        if len(value) == 0:
            raise serializers.ValidationError("At least one image URL is required")
        
        for url in value:
            if not isinstance(url, str):
                raise serializers.ValidationError("All image URLs must be strings")
        
        return value


class GalleryItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReplicateRequest
        fields = ['id', 'prompt', 'result_url', 'b2_file_url', 'model_name', 'created_at']


class UserProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = UserProfile
        fields = ['username', 'email', 'credit_balance', 'created_at', 'updated_at']
        read_only_fields = ['credit_balance', 'created_at', 'updated_at']


class CreditTransactionSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user_profile.user.username', read_only=True)
    
    class Meta:
        model = CreditTransaction
        fields = ['id', 'username', 'transaction_type', 'amount', 'balance_after', 'description', 'created_at']
        read_only_fields = ['id', 'username', 'balance_after', 'created_at']


class AddCreditsSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0.01)
    description = serializers.CharField(max_length=255, required=False, default="Manual credit addition")
    
    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than 0")
        return value


class DeductCreditsSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0.01)
    description = serializers.CharField(max_length=255, required=False, default="Manual credit deduction")
    
    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than 0")
        return value