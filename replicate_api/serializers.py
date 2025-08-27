from rest_framework import serializers
from django.contrib.auth.models import User
from .models import ReplicateRequest, UserProfile, CreditTransaction, MockupTemplate, MockupRequest, MockupGallery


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


class MockupTemplateSerializer(serializers.ModelSerializer):
    template_type_display = serializers.CharField(source='get_template_type_display', read_only=True)
    color_display = serializers.CharField(source='get_color_display', read_only=True)
    size_display = serializers.CharField(source='get_size_display', read_only=True)
    
    class Meta:
        model = MockupTemplate
        fields = ['id', 'name', 'template_type', 'template_type_display', 'color', 'color_display', 
                 'size', 'size_display', 'description', 'preview_image', 'is_active', 'credit_cost', 
                 'created_at', 'updated_at']
        read_only_fields = ['id', 'template_type_display', 'color_display', 'size_display', 
                           'created_at', 'updated_at']


class MockupRequestSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    template_details = MockupTemplateSerializer(source='template', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    generated_prompt = serializers.SerializerMethodField()
    
    class Meta:
        model = MockupRequest
        fields = ['id', 'username', 'template', 'template_details', 'artwork_url', 'artwork_description',
                 'custom_prompt_additions', 'mockup_url', 'b2_mockup_url', 'status', 'status_display',
                 'error_message', 'task_id', 'credit_cost', 'processing_time', 'generated_prompt',
                 'created_at', 'updated_at']
        read_only_fields = ['id', 'username', 'template_details', 'status_display', 'mockup_url', 
                           'b2_mockup_url', 'status', 'error_message', 'task_id', 'processing_time',
                           'generated_prompt', 'created_at', 'updated_at']
    
    def get_generated_prompt(self, obj):
        return obj.generate_prompt()


class MockupRequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = MockupRequest
        fields = ['template', 'artwork_url', 'artwork_description', 'custom_prompt_additions', 'credit_cost']
    
    def validate_artwork_url(self, value):
        if not value:
            raise serializers.ValidationError("Artwork URL is required")
        
        # Validate URL format
        import re
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
            r'localhost|'  # localhost...
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        
        if not url_pattern.match(value):
            raise serializers.ValidationError("Please provide a valid image URL")
        
        return value
    
    def validate_template(self, value):
        if not value.is_active:
            raise serializers.ValidationError("Selected template is not available")
        return value


class MockupGallerySerializer(serializers.ModelSerializer):
    mockup_details = MockupRequestSerializer(source='mockup_request', read_only=True)
    template_info = serializers.SerializerMethodField()
    
    class Meta:
        model = MockupGallery
        fields = ['id', 'mockup_request', 'mockup_details', 'template_info', 'is_featured', 
                 'is_public', 'likes_count', 'views_count', 'tags', 'created_at']
        read_only_fields = ['id', 'mockup_details', 'template_info', 'likes_count', 'views_count', 
                           'created_at']
    
    def get_template_info(self, obj):
        template = obj.mockup_request.template
        return {
            'type': template.get_template_type_display(),
            'color': template.get_color_display(),
            'size': template.get_size_display()
        }


class MockupGalleryPublicSerializer(serializers.ModelSerializer):
    mockup_url = serializers.CharField(source='mockup_request.mockup_url', read_only=True)
    b2_mockup_url = serializers.CharField(source='mockup_request.b2_mockup_url', read_only=True)
    artwork_description = serializers.CharField(source='mockup_request.artwork_description', read_only=True)
    template_info = serializers.SerializerMethodField()
    
    class Meta:
        model = MockupGallery
        fields = ['id', 'mockup_url', 'b2_mockup_url', 'artwork_description', 'template_info',
                 'is_featured', 'likes_count', 'views_count', 'tags', 'created_at']
        read_only_fields = ['id', 'mockup_url', 'b2_mockup_url', 'artwork_description', 'template_info',
                           'likes_count', 'views_count', 'created_at']
    
    def get_template_info(self, obj):
        template = obj.mockup_request.template
        return {
            'type': template.get_template_type_display(),
            'color': template.get_color_display(),
            'size': template.get_size_display()
        }


class MockupTemplateFilterSerializer(serializers.Serializer):
    template_type = serializers.ChoiceField(choices=MockupTemplate.TEMPLATE_TYPES, required=False)
    color = serializers.ChoiceField(choices=MockupTemplate.COLORS, required=False)
    size = serializers.ChoiceField(choices=MockupTemplate.SIZES, required=False)
    max_cost = serializers.DecimalField(max_digits=6, decimal_places=2, required=False)


class BulkMockupRequestSerializer(serializers.Serializer):
    templates = serializers.ListField(
        child=serializers.UUIDField(),
        min_length=1,
        max_length=10,
        help_text="List of template IDs (max 10)"
    )
    artwork_url = serializers.URLField()
    artwork_description = serializers.CharField(required=False, allow_blank=True)
    custom_prompt_additions = serializers.CharField(required=False, allow_blank=True)
    
    def validate_templates(self, value):
        # Check if all templates exist and are active
        templates = MockupTemplate.objects.filter(id__in=value, is_active=True)
        if len(templates) != len(value):
            raise serializers.ValidationError("One or more templates are invalid or inactive")
        return value