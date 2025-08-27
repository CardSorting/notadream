from django.urls import path
from . import views

urlpatterns = [
    path('requests/', views.ReplicateRequestListCreateView.as_view(), name='replicate-requests'),
    path('requests/<uuid:id>/', views.ReplicateRequestRetrieveView.as_view(), name='replicate-request-detail'),
    path('requests/<uuid:request_id>/download/', views.download_result, name='download-result'),
    path('tasks/<str:task_id>/', views.task_status, name='task-status'),
]