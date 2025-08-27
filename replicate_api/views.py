from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.decorators import api_view
from django.conf import settings
from celery.result import AsyncResult
import replicate
import os
from .models import ReplicateRequest
from .serializers import ReplicateRequestSerializer, ReplicateRequestCreateSerializer
from .tasks import process_replicate_request, download_replicate_result


class ReplicateRequestListCreateView(generics.ListCreateAPIView):
    queryset = ReplicateRequest.objects.all()
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ReplicateRequestCreateSerializer
        return ReplicateRequestSerializer
    
    def perform_create(self, serializer):
        request_obj = serializer.save()
        
        task = process_replicate_request.delay(str(request_obj.id))
        request_obj.task_id = task.id
        request_obj.save()


class ReplicateRequestRetrieveView(generics.RetrieveAPIView):
    queryset = ReplicateRequest.objects.all()
    serializer_class = ReplicateRequestSerializer
    lookup_field = 'id'


@api_view(['POST'])
def download_result(request, request_id):
    try:
        replicate_request = ReplicateRequest.objects.get(id=request_id)
        
        if replicate_request.status != 'completed' or not replicate_request.result_url:
            return Response(
                {'error': 'Request not completed or no result available'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        task = download_replicate_result.delay(str(request_id))
        
        return Response({
            'message': 'Download started',
            'task_id': task.id,
            'request_id': request_id
        })
        
    except ReplicateRequest.DoesNotExist:
        return Response(
            {'error': 'Request not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def task_status(request, task_id):
    try:
        task = AsyncResult(task_id)
        
        response_data = {
            'task_id': task_id,
            'status': task.status,
        }
        
        if task.status == 'SUCCESS':
            response_data['result'] = task.result
        elif task.status == 'FAILURE':
            response_data['error'] = str(task.info)
        
        return Response(response_data)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
