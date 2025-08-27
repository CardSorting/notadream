from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.decorators import api_view
from django.conf import settings
from celery.result import AsyncResult
import replicate
import os
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import ReplicateRequest, UserProfile, CreditTransaction, MockupTemplate, MockupRequest, MockupGallery
from .serializers import (
    ReplicateRequestSerializer, ReplicateRequestCreateSerializer, GalleryItemSerializer,
    UserProfileSerializer, CreditTransactionSerializer, AddCreditsSerializer, DeductCreditsSerializer,
    MockupTemplateSerializer, MockupRequestSerializer, MockupRequestCreateSerializer, MockupGallerySerializer,
    MockupGalleryPublicSerializer, BulkMockupRequestSerializer
)
from .tasks import process_replicate_request, download_replicate_result, upload_to_b2


class ReplicateRequestListCreateView(generics.ListCreateAPIView):
    queryset = ReplicateRequest.objects.all()
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ReplicateRequestCreateSerializer
        return ReplicateRequestSerializer
    
    def perform_create(self, serializer):
        user = self.request.user if hasattr(self.request, 'user') and self.request.user.is_authenticated else None
        
        if user:
            profile, created = UserProfile.objects.get_or_create(user=user)
            
            credit_cost = serializer.validated_data.get('credit_cost', 25.00)
            
            if not profile.has_sufficient_credits(credit_cost):
                request_obj = serializer.save(
                    user=user,
                    status='insufficient_credits',
                    error_message=f"Insufficient credits. Required: {credit_cost}, Available: {profile.credit_balance}"
                )
                return
            
            try:
                profile.deduct_credits(
                    credit_cost, 
                    f"Processing request: {serializer.validated_data.get('prompt', 'No prompt')[:50]}"
                )
                request_obj = serializer.save(user=user)
                
                latest_transaction = CreditTransaction.objects.filter(
                    user_profile=profile,
                    related_request__isnull=True,
                    description__contains="Processing request"
                ).order_by('-created_at').first()
                
                if latest_transaction:
                    latest_transaction.related_request = request_obj
                    latest_transaction.save()
                
            except ValidationError as e:
                request_obj = serializer.save(
                    user=user,
                    status='insufficient_credits',
                    error_message=str(e)
                )
                return
        else:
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


class GalleryListView(generics.ListAPIView):
    serializer_class = GalleryItemSerializer
    
    def get_queryset(self):
        return ReplicateRequest.objects.filter(
            status='completed'
        ).exclude(
            result_url__isnull=True
        ).exclude(
            result_url__exact=''
        ).order_by('-created_at')


class UserProfileView(generics.RetrieveAPIView):
    serializer_class = UserProfileSerializer
    
    def get_object(self):
        user = self.request.user if hasattr(self.request, 'user') and self.request.user.is_authenticated else None
        if not user:
            user_id = self.kwargs.get('user_id')
            if user_id:
                user = User.objects.get(id=user_id)
            else:
                raise ValidationError("User not found")
        
        profile, created = UserProfile.objects.get_or_create(user=user)
        return profile


class CreditTransactionListView(generics.ListAPIView):
    serializer_class = CreditTransactionSerializer
    
    def get_queryset(self):
        user = self.request.user if hasattr(self.request, 'user') and self.request.user.is_authenticated else None
        if not user:
            user_id = self.kwargs.get('user_id')
            if user_id:
                user = User.objects.get(id=user_id)
            else:
                return CreditTransaction.objects.none()
        
        profile, _ = UserProfile.objects.get_or_create(user=user)
        return CreditTransaction.objects.filter(user_profile=profile)


@api_view(['POST'])
def add_credits(request, user_id=None):
    try:
        if user_id:
            user = User.objects.get(id=user_id)
        elif hasattr(request, 'user') and request.user.is_authenticated:
            user = request.user
        else:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = AddCreditsSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        profile, created = UserProfile.objects.get_or_create(user=user)
        
        amount = serializer.validated_data['amount']
        description = serializer.validated_data['description']
        
        new_balance = profile.add_credits(amount, description)
        
        return Response({
            'message': 'Credits added successfully',
            'amount_added': amount,
            'new_balance': new_balance,
            'user': user.username
        })
        
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
def deduct_credits(request, user_id=None):
    try:
        if user_id:
            user = User.objects.get(id=user_id)
        elif hasattr(request, 'user') and request.user.is_authenticated:
            user = request.user
        else:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = DeductCreditsSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        profile, created = UserProfile.objects.get_or_create(user=user)
        
        amount = serializer.validated_data['amount']
        description = serializer.validated_data['description']
        
        new_balance = profile.deduct_credits(amount, description)
        
        return Response({
            'message': 'Credits deducted successfully',
            'amount_deducted': amount,
            'new_balance': new_balance,
            'user': user.username
        })
        
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except ValidationError as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def check_credits(request, user_id=None):
    try:
        if user_id:
            user = User.objects.get(id=user_id)
        elif hasattr(request, 'user') and request.user.is_authenticated:
            user = request.user
        else:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        profile, created = UserProfile.objects.get_or_create(user=user)
        
        return Response({
            'user': user.username,
            'credit_balance': profile.credit_balance,
            'has_credits': profile.credit_balance > 0
        })
        
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def pricing_info(request):
    return Response({
        'credit_pricing': {
            'per_credit_cost_usd': 0.01,
            'per_credit_cost_cents': 1,
            'default_request_cost_credits': 25,
            'default_request_cost_usd': 0.25
        },
        'description': 'Each credit costs 1 cent (USD). Image generation requests cost 25 credits by default.'
    })


@api_view(['POST'])
def upload_result_to_b2(request, request_id):
    """
    Manually upload a completed result to Backblaze B2
    """
    try:
        replicate_request = ReplicateRequest.objects.get(id=request_id)
        
        if replicate_request.status != 'completed' or not replicate_request.result_url:
            return Response(
                {'error': 'Request not completed or no result available'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if replicate_request.b2_file_url:
            return Response(
                {
                    'message': 'File already uploaded to B2',
                    'b2_file_url': replicate_request.b2_file_url
                }
            )
        
        task = upload_to_b2.delay(str(request_id))
        
        return Response({
            'message': 'B2 upload started',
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
