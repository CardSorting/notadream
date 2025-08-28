from rest_framework import generics, status, filters
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models, transaction

from .models import MockupTemplate, MockupRequest, MockupGallery, ReplicateRequest, UserProfile, CreditTransaction
from ecommerce.models import Category
from .serializers import (
    MockupTemplateSerializer, MockupRequestSerializer, MockupRequestCreateSerializer, 
    MockupGallerySerializer, MockupGalleryPublicSerializer, BulkMockupRequestSerializer
)
from .tasks import process_replicate_request


class MockupTemplateListView(generics.ListAPIView):
    queryset = MockupTemplate.objects.filter(is_active=True)
    serializer_class = MockupTemplateSerializer
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['template_type', 'color', 'credit_cost']
    ordering = ['template_type', 'color', 'size']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category=category)
        
        template_type = self.request.query_params.get('template_type')
        if template_type:
            queryset = queryset.filter(template_type=template_type)
        
        color = self.request.query_params.get('color')
        if color:
            queryset = queryset.filter(color=color)
        
        size = self.request.query_params.get('size')
        if size:
            queryset = queryset.filter(size=size)
        
        max_cost = self.request.query_params.get('max_cost')
        if max_cost:
            queryset = queryset.filter(credit_cost__lte=max_cost)
        
        return queryset


class MockupTemplateDetailView(generics.RetrieveAPIView):
    queryset = MockupTemplate.objects.filter(is_active=True)
    serializer_class = MockupTemplateSerializer


class MockupRequestListCreateView(generics.ListCreateAPIView):
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at', 'status']
    ordering = ['-created_at']
    
    def get_queryset(self):
        if self.request.user.is_authenticated:
            return MockupRequest.objects.filter(user=self.request.user)
        return MockupRequest.objects.none()
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return MockupRequestCreateSerializer
        return MockupRequestSerializer
    
    def perform_create(self, serializer):
        user = self.request.user if hasattr(self.request, 'user') and self.request.user.is_authenticated else None
        
        if user:
            profile, created = UserProfile.objects.get_or_create(user=user)
            template = serializer.validated_data['template']
            credit_cost = serializer.validated_data.get('credit_cost', template.credit_cost)
            
            if not profile.has_sufficient_credits(credit_cost):
                mockup_request = serializer.save(
                    user=user,
                    status='insufficient_credits',
                    error_message=f"Insufficient credits. Required: {credit_cost}, Available: {profile.credit_balance}"
                )
                return
            
            try:
                profile.deduct_credits(credit_cost, f"T-shirt mockup generation: {template.name}")
                mockup_request = serializer.save(user=user, credit_cost=credit_cost)
                
                # Create a ReplicateRequest for processing
                replicate_request = ReplicateRequest.objects.create(
                    user=user,
                    prompt=mockup_request.generate_prompt(),
                    image_urls=[mockup_request.artwork_url],
                    credit_cost=credit_cost,
                    status='pending'
                )
                
                mockup_request.replicate_request = replicate_request
                mockup_request.save()
                
                # Start processing
                task = process_replicate_request.delay(str(replicate_request.id))
                mockup_request.task_id = task.id
                replicate_request.task_id = task.id
                replicate_request.save()
                mockup_request.save()
                
            except ValidationError as e:
                mockup_request = serializer.save(
                    user=user,
                    status='insufficient_credits',
                    error_message=str(e)
                )
        else:
            mockup_request = serializer.save()


class MockupRequestDetailView(generics.RetrieveAPIView):
    serializer_class = MockupRequestSerializer
    
    def get_queryset(self):
        if self.request.user.is_authenticated:
            return MockupRequest.objects.filter(user=self.request.user)
        return MockupRequest.objects.none()


@api_view(['POST'])
def bulk_mockup_request(request):
    """Create multiple mockup requests for different templates with the same artwork"""
    serializer = BulkMockupRequestSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    user = request.user if hasattr(request, 'user') and request.user.is_authenticated else None
    
    if not user:
        return Response({'error': 'Authentication required for bulk requests'}, 
                      status=status.HTTP_401_UNAUTHORIZED)
    
    templates = MockupTemplate.objects.filter(
        id__in=serializer.validated_data['templates'], 
        is_active=True
    )
    
    profile, created = UserProfile.objects.get_or_create(user=user)
    total_cost = sum(template.credit_cost for template in templates)
    
    if not profile.has_sufficient_credits(total_cost):
        return Response({
            'error': f'Insufficient credits. Required: {total_cost}, Available: {profile.credit_balance}'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        with transaction.atomic():
            mockup_requests = []
            
            for template in templates:
                mockup_request = MockupRequest.objects.create(
                    user=user,
                    template=template,
                    artwork_url=serializer.validated_data['artwork_url'],
                    artwork_description=serializer.validated_data.get('artwork_description', ''),
                    custom_prompt_additions=serializer.validated_data.get('custom_prompt_additions', ''),
                    credit_cost=template.credit_cost
                )
                
                # Create corresponding ReplicateRequest
                replicate_request = ReplicateRequest.objects.create(
                    user=user,
                    prompt=mockup_request.generate_prompt(),
                    image_urls=[mockup_request.artwork_url],
                    credit_cost=template.credit_cost,
                    status='pending'
                )
                
                mockup_request.replicate_request = replicate_request
                mockup_request.save()
                mockup_requests.append(mockup_request)
            
            # Deduct total credits
            profile.deduct_credits(total_cost, f"Bulk mockup generation ({len(templates)} templates)")
            
            # Start processing all requests
            for mockup_request in mockup_requests:
                task = process_replicate_request.delay(str(mockup_request.replicate_request.id))
                mockup_request.task_id = task.id
                mockup_request.replicate_request.task_id = task.id
                mockup_request.replicate_request.save()
                mockup_request.save()
            
            return Response({
                'message': f'Successfully created {len(mockup_requests)} mockup requests',
                'mockup_requests': MockupRequestSerializer(mockup_requests, many=True).data,
                'total_cost': total_cost,
                'remaining_balance': profile.credit_balance
            }, status=status.HTTP_201_CREATED)
    
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class MockupGalleryListView(generics.ListAPIView):
    serializer_class = MockupGalleryPublicSerializer
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at', 'likes_count', 'views_count']
    ordering = ['-created_at']
    
    def get_queryset(self):
        queryset = MockupGallery.objects.filter(
            is_public=True,
            mockup_request__status='completed',
            mockup_request__mockup_url__isnull=False
        ).exclude(mockup_request__mockup_url__exact='')
        
        template_type = self.request.query_params.get('template_type')
        if template_type:
            queryset = queryset.filter(mockup_request__template__template_type=template_type)
        
        featured = self.request.query_params.get('featured')
        if featured == 'true':
            queryset = queryset.filter(is_featured=True)
        
        return queryset


class UserMockupGalleryView(generics.ListAPIView):
    serializer_class = MockupGallerySerializer
    
    def get_queryset(self):
        if self.request.user.is_authenticated:
            return MockupGallery.objects.filter(mockup_request__user=self.request.user)
        return MockupGallery.objects.none()


@api_view(['GET'])
def mockup_template_options(request):
    """Get available template options for filtering"""
    return Response({
        'categories': [{'value': choice[0], 'label': choice[1]} for choice in MockupTemplate.CATEGORIES],
        'template_types': [{'value': choice[0], 'label': choice[1]} for choice in MockupTemplate.TEMPLATE_TYPES],
        'colors': [{'value': choice[0], 'label': choice[1]} for choice in MockupTemplate.COLORS],
        'sizes': [{'value': choice[0], 'label': choice[1]} for choice in MockupTemplate.SIZES],
        'price_range': {
            'min': MockupTemplate.objects.aggregate(models.Min('credit_cost'))['credit_cost__min'] or 0,
            'max': MockupTemplate.objects.aggregate(models.Max('credit_cost'))['credit_cost__max'] or 0
        }
    })


@api_view(['POST'])
def like_mockup(request, mockup_id):
    """Like a mockup in the gallery"""
    try:
        mockup_gallery = MockupGallery.objects.get(id=mockup_id, is_public=True)
        mockup_gallery.likes_count += 1
        mockup_gallery.save()
        
        return Response({
            'message': 'Mockup liked successfully',
            'likes_count': mockup_gallery.likes_count
        })
    
    except MockupGallery.DoesNotExist:
        return Response({'error': 'Mockup not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
def view_mockup(request, mockup_id):
    """Increment view count for a mockup"""
    try:
        mockup_gallery = MockupGallery.objects.get(id=mockup_id, is_public=True)
        mockup_gallery.views_count += 1
        mockup_gallery.save()
        
        return Response({
            'message': 'View recorded',
            'views_count': mockup_gallery.views_count
        })
    
    except MockupGallery.DoesNotExist:
        return Response({'error': 'Mockup not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
def update_mockup_status(request):
    """Update mockup status when Replicate request completes"""
    replicate_request_id = request.data.get('replicate_request_id')
    new_status = request.data.get('status')
    result_url = request.data.get('result_url')
    error_message = request.data.get('error_message')
    
    try:
        mockup_request = MockupRequest.objects.get(replicate_request__id=replicate_request_id)
        mockup_request.status = new_status
        
        if result_url:
            mockup_request.mockup_url = result_url
            
            # Create gallery entry for successful mockups
            if new_status == 'completed':
                MockupGallery.objects.get_or_create(
                    mockup_request=mockup_request,
                    defaults={'is_public': True}
                )
        
        if error_message:
            mockup_request.error_message = error_message
        
        mockup_request.save()
        
        return Response({'message': 'Mockup status updated successfully'})
    
    except MockupRequest.DoesNotExist:
        return Response({'error': 'Mockup request not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def mockups_by_parent_category(request, parent_category_slug):
    """Get mockup templates filtered by parent category"""
    try:
        parent_category = Category.objects.get(slug=parent_category_slug, parent__isnull=True)
        
        # Get all subcategories of the parent category
        subcategory_ids = parent_category.subcategories.values_list('id', flat=True)
        
        # Get mockup templates linked to any of these subcategories
        templates = MockupTemplate.objects.filter(
            product_category_id__in=subcategory_ids,
            is_active=True
        ).order_by('template_type', 'color', 'size')
        
        # Apply additional filters
        template_type = request.query_params.get('template_type')
        if template_type:
            templates = templates.filter(template_type=template_type)
        
        color = request.query_params.get('color')
        if color:
            templates = templates.filter(color=color)
        
        size = request.query_params.get('size')
        if size:
            templates = templates.filter(size=size)
        
        max_cost = request.query_params.get('max_cost')
        if max_cost:
            templates = templates.filter(credit_cost__lte=max_cost)
        
        serializer = MockupTemplateSerializer(templates, many=True)
        return Response({
            'parent_category': {
                'id': parent_category.id,
                'name': parent_category.name,
                'slug': parent_category.slug,
                'description': parent_category.description
            },
            'subcategories': [
                {
                    'id': sub.id,
                    'name': sub.name,
                    'slug': sub.slug,
                    'template_count': MockupTemplate.objects.filter(product_category=sub, is_active=True).count()
                } for sub in parent_category.subcategories.all()
            ],
            'templates': serializer.data,
            'total_count': len(serializer.data)
        })
        
    except Category.DoesNotExist:
        return Response({'error': 'Parent category not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def mockups_by_subcategory(request, subcategory_slug):
    """Get mockup templates filtered by subcategory"""
    try:
        subcategory = Category.objects.get(slug=subcategory_slug, parent__isnull=False)
        
        templates = MockupTemplate.objects.filter(
            product_category=subcategory,
            is_active=True
        ).order_by('template_type', 'color', 'size')
        
        # Apply additional filters
        template_type = request.query_params.get('template_type')
        if template_type:
            templates = templates.filter(template_type=template_type)
        
        color = request.query_params.get('color')
        if color:
            templates = templates.filter(color=color)
        
        size = request.query_params.get('size')
        if size:
            templates = templates.filter(size=size)
        
        max_cost = request.query_params.get('max_cost')
        if max_cost:
            templates = templates.filter(credit_cost__lte=max_cost)
        
        serializer = MockupTemplateSerializer(templates, many=True)
        return Response({
            'subcategory': {
                'id': subcategory.id,
                'name': subcategory.name,
                'slug': subcategory.slug,
                'description': subcategory.description,
                'parent': {
                    'id': subcategory.parent.id,
                    'name': subcategory.parent.name,
                    'slug': subcategory.parent.slug
                } if subcategory.parent else None
            },
            'templates': serializer.data,
            'total_count': len(serializer.data)
        })
        
    except Category.DoesNotExist:
        return Response({'error': 'Subcategory not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def mockup_categories_overview(request):
    """Get an overview of all parent categories with mockup template counts"""
    parent_categories = Category.objects.filter(parent__isnull=True, is_active=True)
    
    overview = []
    for parent in parent_categories:
        subcategories_data = []
        for sub in parent.subcategories.filter(is_active=True):
            template_count = MockupTemplate.objects.filter(product_category=sub, is_active=True).count()
            if template_count > 0:  # Only include subcategories that have templates
                subcategories_data.append({
                    'id': sub.id,
                    'name': sub.name,
                    'slug': sub.slug,
                    'description': sub.description,
                    'template_count': template_count
                })
        
        if subcategories_data:  # Only include parent categories that have subcategories with templates
            total_templates = sum(sub['template_count'] for sub in subcategories_data)
            overview.append({
                'id': parent.id,
                'name': parent.name,
                'slug': parent.slug,
                'description': parent.description,
                'subcategories': subcategories_data,
                'total_templates': total_templates
            })
    
    return Response({
        'categories': overview,
        'total_categories': len(overview)
    })