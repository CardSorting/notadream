from django.contrib import admin
from .models import ReplicateRequest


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
