from django.contrib import admin
from .models import ReplicateRequest, UserProfile, CreditTransaction, MockupTemplate, MockupRequest, MockupGallery


@admin.register(ReplicateRequest)
class ReplicateRequestAdmin(admin.ModelAdmin):
    list_display = ['id', 'prompt', 'model_name', 'status', 'created_at', 'updated_at']
    list_filter = ['status', 'model_name', 'created_at']
    search_fields = ['prompt', 'id']
    readonly_fields = ['id', 'created_at', 'updated_at', 'result_url', 'error_message']
    list_per_page = 25
    
    fieldsets = (
        ('Request Info', {
            'fields': ('id', 'prompt', 'image_urls', 'model_name')
        }),
        ('Status', {
            'fields': ('status', 'result_url', 'error_message')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'credit_balance', 'created_at', 'updated_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(CreditTransaction)
class CreditTransactionAdmin(admin.ModelAdmin):
    list_display = ['user_profile', 'transaction_type', 'amount', 'balance_after', 'created_at']
    list_filter = ['transaction_type', 'created_at']
    search_fields = ['user_profile__user__username', 'description']
    readonly_fields = ['created_at']
    list_per_page = 50


@admin.register(MockupTemplate)
class MockupTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'template_type', 'color', 'size', 'credit_cost', 'is_active', 'created_at']
    list_filter = ['template_type', 'color', 'size', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 25
    
    fieldsets = (
        ('Template Info', {
            'fields': ('name', 'template_type', 'color', 'size', 'description')
        }),
        ('Media', {
            'fields': ('preview_image',)
        }),
        ('Pricing', {
            'fields': ('credit_cost',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(MockupRequest)
class MockupRequestAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'template', 'status', 'credit_cost', 'created_at']
    list_filter = ['status', 'template__template_type', 'created_at']
    search_fields = ['user__username', 'artwork_description', 'id']
    readonly_fields = ['id', 'mockup_url', 'b2_mockup_url', 'error_message', 'task_id', 'processing_time', 'created_at', 'updated_at']
    list_per_page = 25
    
    fieldsets = (
        ('Request Info', {
            'fields': ('id', 'user', 'template', 'artwork_url', 'artwork_description', 'custom_prompt_additions')
        }),
        ('Processing', {
            'fields': ('status', 'credit_cost', 'task_id', 'processing_time', 'error_message')
        }),
        ('Results', {
            'fields': ('mockup_url', 'b2_mockup_url', 'replicate_request')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(MockupGallery)
class MockupGalleryAdmin(admin.ModelAdmin):
    list_display = ['id', 'mockup_request', 'is_featured', 'is_public', 'likes_count', 'views_count', 'created_at']
    list_filter = ['is_featured', 'is_public', 'created_at']
    search_fields = ['mockup_request__artwork_description', 'tags']
    readonly_fields = ['likes_count', 'views_count', 'created_at']
    list_per_page = 25
    
    fieldsets = (
        ('Gallery Info', {
            'fields': ('mockup_request', 'is_featured', 'is_public', 'tags')
        }),
        ('Stats', {
            'fields': ('likes_count', 'views_count')
        }),
        ('Timestamps', {
            'fields': ('created_at',)
        }),
    )
