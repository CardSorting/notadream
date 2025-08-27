from django.urls import path
from . import views

urlpatterns = [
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
]