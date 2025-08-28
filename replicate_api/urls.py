from django.urls import path
from . import views, mockup_views, auth_views

urlpatterns = [
    # Authentication endpoints
    path('auth/login/', auth_views.login, name='login'),
    path('auth/register/', auth_views.register, name='register'),
    path('auth/logout/', auth_views.logout, name='logout'),
    path('auth/me/', auth_views.me, name='me'),
    
    # Replicate API endpoints
    path('requests/', views.ReplicateRequestListCreateView.as_view(), name='replicate-requests'),
    path('requests/<uuid:id>/', views.ReplicateRequestRetrieveView.as_view(), name='replicate-request-detail'),
    path('requests/<uuid:request_id>/download/', views.download_result, name='download-result'),
    path('tasks/<str:task_id>/', views.task_status, name='task-status'),
    path('requests/<uuid:request_id>/upload-b2/', views.upload_result_to_b2, name='upload-b2'),
    path('gallery/', views.GalleryListView.as_view(), name='gallery'),
    
    # Credit management endpoints
    path('profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('profile/<int:user_id>/', views.UserProfileView.as_view(), name='user-profile-by-id'),
    path('credits/check/', views.check_credits, name='check-credits'),
    path('credits/check/<int:user_id>/', views.check_credits, name='check-credits-by-id'),
    path('credits/add/', views.add_credits, name='add-credits'),
    path('credits/add/<int:user_id>/', views.add_credits, name='add-credits-by-id'),
    path('credits/deduct/', views.deduct_credits, name='deduct-credits'),
    path('credits/deduct/<int:user_id>/', views.deduct_credits, name='deduct-credits-by-id'),
    path('credits/transactions/', views.CreditTransactionListView.as_view(), name='credit-transactions'),
    path('credits/transactions/<int:user_id>/', views.CreditTransactionListView.as_view(), name='credit-transactions-by-id'),
    path('pricing/', views.pricing_info, name='pricing-info'),
    
    # T-Shirt Mockup URLs
    path('mockup/templates/', mockup_views.MockupTemplateListView.as_view(), name='mockup-templates'),
    path('mockup/templates/<uuid:pk>/', mockup_views.MockupTemplateDetailView.as_view(), name='mockup-template-detail'),
    path('mockup/templates/options/', mockup_views.mockup_template_options, name='mockup-template-options'),
    path('mockup/requests/', mockup_views.MockupRequestListCreateView.as_view(), name='mockup-requests'),
    path('mockup/requests/<uuid:pk>/', mockup_views.MockupRequestDetailView.as_view(), name='mockup-request-detail'),
    path('mockup/requests/bulk/', mockup_views.bulk_mockup_request, name='bulk-mockup-request'),
    path('mockup/gallery/', mockup_views.MockupGalleryListView.as_view(), name='mockup-gallery'),
    path('mockup/gallery/user/', mockup_views.UserMockupGalleryView.as_view(), name='user-mockup-gallery'),
    path('mockup/gallery/<uuid:mockup_id>/like/', mockup_views.like_mockup, name='like-mockup'),
    path('mockup/gallery/<uuid:mockup_id>/view/', mockup_views.view_mockup, name='view-mockup'),
    
    # Category-based mockup filtering
    path('mockup/categories/', mockup_views.mockup_categories_overview, name='mockup-categories-overview'),
    path('mockup/categories/<slug:parent_category_slug>/', mockup_views.mockups_by_parent_category, name='mockups-by-parent-category'),
    path('mockup/subcategories/<slug:subcategory_slug>/', mockup_views.mockups_by_subcategory, name='mockups-by-subcategory'),
]