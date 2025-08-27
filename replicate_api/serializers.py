from rest_framework import serializers
from .models import ReplicateRequest


class ReplicateRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReplicateRequest
        fields = ['id', 'prompt', 'image_urls', 'model_name', 'status', 'result_url', 'error_message', 'task_id', 'created_at', 'updated_at']
        read_only_fields = ['id', 'status', 'result_url', 'error_message', 'task_id', 'created_at', 'updated_at']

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
        fields = ['prompt', 'image_urls', 'model_name']
        
    def validate_image_urls(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("image_urls must be a list")
        
        if len(value) == 0:
            raise serializers.ValidationError("At least one image URL is required")
        
        for url in value:
            if not isinstance(url, str):
                raise serializers.ValidationError("All image URLs must be strings")
        
        return value