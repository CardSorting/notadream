from rest_framework import generics, status, filters
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Avg
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
from django.db import transaction
from decimal import Decimal

from replicate_api.models import UserProfile

from .models import (
    Category, Product, ProductVariant, Cart, CartItem,
    Order, OrderItem, PaymentIntent, Coupon, CouponUsage
)
from .serializers import (
    CategorySerializer, ProductListSerializer, ProductDetailSerializer, ProductCreateUpdateSerializer,
    ProductVariantSerializer, CartSerializer, CartItemSerializer, AddToCartSerializer, UpdateCartItemSerializer,
    OrderListSerializer, OrderDetailSerializer, OrderCreateSerializer, CheckoutSerializer,
    PaymentIntentSerializer, CreatePaymentIntentSerializer, CouponSerializer, ApplyCouponSerializer
)


# Category Views
class CategoryListView(generics.ListCreateAPIView):
    queryset = Category.objects.filter(is_active=True, parent__isnull=True)
    serializer_class = CategorySerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering = ['name']


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    lookup_field = 'slug'


# Product Views
class ProductListView(generics.ListCreateAPIView):
    queryset = Product.objects.filter(is_active=True)
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'product_type', 'is_featured']
    search_fields = ['name', 'description', 'short_description']
    ordering_fields = ['created_at', 'price', 'name']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ProductCreateUpdateSerializer
        return ProductListSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by category slug
        category_slug = self.request.query_params.get('category_slug')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        
        # Filter by price range
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        
        # Filter by availability
        in_stock = self.request.query_params.get('in_stock')
        if in_stock == 'true':
            queryset = queryset.filter(
                Q(track_inventory=False) |
                Q(inventory_count__gt=0) |
                Q(allow_backorders=True)
            )
        
        return queryset


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.filter(is_active=True)
    lookup_field = 'slug'
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return ProductCreateUpdateSerializer
        return ProductDetailSerializer


class FeaturedProductsView(generics.ListAPIView):
    queryset = Product.objects.filter(is_active=True, is_featured=True)
    serializer_class = ProductListSerializer
    ordering = ['-created_at']


@api_view(['GET'])
def product_search(request):
    query = request.GET.get('q', '')
    if not query:
        return Response({'results': []})
    
    products = Product.objects.filter(
        Q(name__icontains=query) |
        Q(description__icontains=query) |
        Q(short_description__icontains=query),
        is_active=True
    )[:20]
    
    serializer = ProductListSerializer(products, many=True)
    return Response({
        'query': query,
        'count': len(serializer.data),
        'results': serializer.data
    })


# Cart Views
@api_view(['GET'])
def get_cart(request):
    cart = get_or_create_cart(request)
    serializer = CartSerializer(cart)
    return Response(serializer.data)


@api_view(['POST'])
def add_to_cart(request):
    cart = get_or_create_cart(request)
    serializer = AddToCartSerializer(data=request.data)
    
    if serializer.is_valid():
        product = serializer.validated_data['product']
        variant = serializer.validated_data.get('variant')
        quantity = serializer.validated_data['quantity']
        
        # Check if item already exists in cart
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            variant=variant,
            defaults={'quantity': quantity}
        )
        
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        
        cart_serializer = CartSerializer(cart)
        return Response(cart_serializer.data)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PUT'])
def update_cart_item(request, item_id):
    try:
        cart = get_or_create_cart(request)
        cart_item = CartItem.objects.get(id=item_id, cart=cart)
        
        serializer = UpdateCartItemSerializer(cart_item, data=request.data)
        if serializer.is_valid():
            serializer.save()
            cart_serializer = CartSerializer(cart)
            return Response(cart_serializer.data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    except CartItem.DoesNotExist:
        return Response({'error': 'Cart item not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['DELETE'])
def remove_from_cart(request, item_id):
    try:
        cart = get_or_create_cart(request)
        cart_item = CartItem.objects.get(id=item_id, cart=cart)
        cart_item.delete()
        
        cart_serializer = CartSerializer(cart)
        return Response(cart_serializer.data)
    
    except CartItem.DoesNotExist:
        return Response({'error': 'Cart item not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['DELETE'])
def clear_cart(request):
    cart = get_or_create_cart(request)
    cart.clear()
    
    cart_serializer = CartSerializer(cart)
    return Response(cart_serializer.data)


@api_view(['POST'])
def apply_coupon(request):
    cart = get_or_create_cart(request)
    serializer = ApplyCouponSerializer(data=request.data)
    
    if serializer.is_valid():
        code = serializer.validated_data['code']
        try:
            coupon = Coupon.objects.get(code=code)
            
            if not coupon.is_valid():
                return Response({'error': 'Coupon is not valid or has expired'}, 
                              status=status.HTTP_400_BAD_REQUEST)
            
            # Calculate discount
            discount = coupon.calculate_discount(cart.subtotal)
            
            return Response({
                'coupon': CouponSerializer(coupon).data,
                'discount_amount': discount,
                'new_total': cart.subtotal - discount
            })
        
        except Coupon.DoesNotExist:
            return Response({'error': 'Invalid coupon code'}, status=status.HTTP_400_BAD_REQUEST)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Checkout & Orders
@api_view(['POST'])
def checkout(request):
    cart = get_or_create_cart(request)
    
    if not cart.items.exists():
        return Response({'error': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)
    
    serializer = CheckoutSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        with transaction.atomic():
            # Create order
            order_data = {
                'user': request.user if request.user.is_authenticated else None,
                'email': serializer.validated_data['email'],
                'phone': serializer.validated_data.get('phone', ''),
                'billing_first_name': serializer.validated_data['billing_first_name'],
                'billing_last_name': serializer.validated_data['billing_last_name'],
                'billing_company': serializer.validated_data.get('billing_company', ''),
                'billing_address1': serializer.validated_data['billing_address1'],
                'billing_address2': serializer.validated_data.get('billing_address2', ''),
                'billing_city': serializer.validated_data['billing_city'],
                'billing_state': serializer.validated_data['billing_state'],
                'billing_zip': serializer.validated_data['billing_zip'],
                'billing_country': serializer.validated_data.get('billing_country', 'US'),
                'notes': serializer.validated_data.get('notes', ''),
            }
            
            # Handle shipping address
            if serializer.validated_data.get('shipping_same_as_billing', True):
                order_data.update({
                    'shipping_first_name': order_data['billing_first_name'],
                    'shipping_last_name': order_data['billing_last_name'],
                    'shipping_company': order_data['billing_company'],
                    'shipping_address1': order_data['billing_address1'],
                    'shipping_address2': order_data['billing_address2'],
                    'shipping_city': order_data['billing_city'],
                    'shipping_state': order_data['billing_state'],
                    'shipping_zip': order_data['billing_zip'],
                    'shipping_country': order_data['billing_country'],
                })
            else:
                order_data.update({
                    'shipping_first_name': serializer.validated_data.get('shipping_first_name', ''),
                    'shipping_last_name': serializer.validated_data.get('shipping_last_name', ''),
                    'shipping_company': serializer.validated_data.get('shipping_company', ''),
                    'shipping_address1': serializer.validated_data.get('shipping_address1', ''),
                    'shipping_address2': serializer.validated_data.get('shipping_address2', ''),
                    'shipping_city': serializer.validated_data.get('shipping_city', ''),
                    'shipping_state': serializer.validated_data.get('shipping_state', ''),
                    'shipping_zip': serializer.validated_data.get('shipping_zip', ''),
                    'shipping_country': serializer.validated_data.get('shipping_country', ''),
                })
            
            # Calculate totals
            subtotal = cart.subtotal
            tax_amount = calculate_tax(subtotal, order_data['billing_state'])
            shipping_amount = calculate_shipping(cart)
            discount_amount = Decimal('0.00')
            
            # Apply coupon if provided
            coupon_code = serializer.validated_data.get('coupon_code')
            coupon = None
            if coupon_code:
                try:
                    coupon = Coupon.objects.get(code=coupon_code.upper())
                    if coupon.is_valid():
                        discount_amount = coupon.calculate_discount(subtotal)
                except Coupon.DoesNotExist:
                    pass
            
            total_amount = subtotal + tax_amount + shipping_amount - discount_amount
            
            order_data.update({
                'subtotal': subtotal,
                'tax_amount': tax_amount,
                'shipping_amount': shipping_amount,
                'discount_amount': discount_amount,
                'total_amount': total_amount,
            })
            
            order = Order.objects.create(**order_data)
            
            # Create order items
            for cart_item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    variant=cart_item.variant,
                    quantity=cart_item.quantity,
                    price=cart_item.price,
                    product_name=cart_item.product.name,
                    product_sku=cart_item.variant.sku if cart_item.variant else '',
                )
                
                # Update inventory
                if cart_item.product.track_inventory:
                    if cart_item.variant:
                        cart_item.variant.inventory_count -= cart_item.quantity
                        cart_item.variant.save()
                    else:
                        cart_item.product.inventory_count -= cart_item.quantity
                        cart_item.product.save()
            
            # Record coupon usage
            if coupon and discount_amount > 0:
                CouponUsage.objects.create(
                    coupon=coupon,
                    user=request.user if request.user.is_authenticated else None,
                    order=order,
                    discount_amount=discount_amount
                )
                coupon.usage_count += 1
                coupon.save()
            
            # Handle credit pack purchases
            process_credit_pack_purchases(order)
            
            # Create payment intent
            payment_intent = PaymentIntent.objects.create(
                order=order,
                payment_method=serializer.validated_data['payment_method'],
                amount=total_amount,
                currency='USD'
            )
            
            # Clear cart
            cart.clear()
            
            return Response({
                'order': OrderDetailSerializer(order).data,
                'payment_intent': PaymentIntentSerializer(payment_intent).data
            }, status=status.HTTP_201_CREATED)
    
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# Order Views
class OrderListView(generics.ListAPIView):
    serializer_class = OrderListSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'payment_status']
    ordering = ['-created_at']
    
    def get_queryset(self):
        if self.request.user.is_authenticated:
            return Order.objects.filter(user=self.request.user)
        return Order.objects.none()


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderDetailSerializer
    lookup_field = 'order_number'
    
    def get_queryset(self):
        if self.request.user.is_authenticated:
            return Order.objects.filter(user=self.request.user)
        return Order.objects.none()


@api_view(['POST'])
def create_payment_intent(request, order_number):
    try:
        if request.user.is_authenticated:
            order = Order.objects.get(order_number=order_number, user=request.user)
        else:
            order = Order.objects.get(order_number=order_number)
        
        if order.payment_status == 'paid':
            return Response({'error': 'Order is already paid'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = CreatePaymentIntentSerializer(data=request.data)
        if serializer.is_valid():
            payment_intent = PaymentIntent.objects.create(
                order=order,
                payment_method=serializer.validated_data['payment_method'],
                amount=order.total_amount,
                currency='USD',
                metadata=serializer.validated_data.get('metadata', {})
            )
            
            # Handle different payment methods
            if payment_intent.payment_method == 'credit_balance':
                return handle_credit_balance_payment(payment_intent)
            elif payment_intent.payment_method == 'stripe':
                return handle_stripe_payment(payment_intent)
            else:
                return Response(PaymentIntentSerializer(payment_intent).data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    except Order.DoesNotExist:
        return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
def confirm_payment(request, payment_intent_id):
    try:
        payment_intent = PaymentIntent.objects.get(id=payment_intent_id)
        
        # Update payment intent status
        payment_intent.status = 'succeeded'
        payment_intent.save()
        
        # Update order status
        order = payment_intent.order
        order.payment_status = 'paid'
        order.status = 'confirmed'
        order.save()
        
        return Response({
            'message': 'Payment confirmed successfully',
            'order': OrderDetailSerializer(order).data
        })
    
    except PaymentIntent.DoesNotExist:
        return Response({'error': 'Payment intent not found'}, status=status.HTTP_404_NOT_FOUND)


# Coupon Views
class CouponListView(generics.ListAPIView):
    queryset = Coupon.objects.filter(is_active=True)
    serializer_class = CouponSerializer


@api_view(['GET'])
def validate_coupon(request, code):
    try:
        coupon = Coupon.objects.get(code=code.upper())
        
        if not coupon.is_valid():
            return Response({'valid': False, 'error': 'Coupon is not valid or has expired'})
        
        return Response({
            'valid': True,
            'coupon': CouponSerializer(coupon).data
        })
    
    except Coupon.DoesNotExist:
        return Response({'valid': False, 'error': 'Coupon not found'})


# Helper Functions
def get_or_create_cart(request):
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        cart, created = Cart.objects.get_or_create(session_key=session_key)
    return cart


def calculate_tax(subtotal, state):
    # Simple tax calculation - in production, use a tax service
    tax_rates = {
        'CA': Decimal('0.0875'),  # California
        'NY': Decimal('0.08'),    # New York
        'TX': Decimal('0.0625'),  # Texas
    }
    rate = tax_rates.get(state, Decimal('0.00'))
    return subtotal * rate


def calculate_shipping(cart):
    # Simple shipping calculation
    if cart.subtotal >= 100:
        return Decimal('0.00')  # Free shipping over $100
    return Decimal('9.99')


def process_credit_pack_purchases(order):
    """Process credit pack purchases and add credits to user account"""
    if not order.user:
        return
    
    for item in order.items.all():
        if item.product.product_type == 'credit_pack' and item.product.credit_amount:
            profile, created = UserProfile.objects.get_or_create(user=order.user)
            total_credits = item.product.credit_amount * item.quantity
            profile.add_credits(
                total_credits,
                f"Credit pack purchase from order {order.order_number}"
            )


def handle_credit_balance_payment(payment_intent):
    """Handle payment using user's credit balance"""
    order = payment_intent.order
    if not order.user:
        payment_intent.status = 'failed'
        payment_intent.error_message = 'User account required for credit balance payment'
        payment_intent.save()
        return Response({'error': 'User account required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        profile = UserProfile.objects.get(user=order.user)
        # Convert order total to credits (assuming 1 credit = $0.01)
        credits_needed = order.total_amount * 100
        
        if not profile.has_sufficient_credits(credits_needed):
            payment_intent.status = 'failed'
            payment_intent.error_message = f'Insufficient credits. Required: {credits_needed}, Available: {profile.credit_balance}'
            payment_intent.save()
            return Response({'error': payment_intent.error_message}, status=status.HTTP_400_BAD_REQUEST)
        
        # Deduct credits
        profile.deduct_credits(credits_needed, f"Payment for order {order.order_number}")
        
        # Update payment and order status
        payment_intent.status = 'succeeded'
        payment_intent.save()
        
        order.payment_status = 'paid'
        order.status = 'confirmed'
        order.save()
        
        return Response({
            'message': 'Payment successful using credit balance',
            'credits_used': credits_needed,
            'remaining_balance': profile.credit_balance,
            'order': OrderDetailSerializer(order).data
        })
    
    except UserProfile.DoesNotExist:
        payment_intent.status = 'failed'
        payment_intent.error_message = 'User profile not found'
        payment_intent.save()
        return Response({'error': 'User profile not found'}, status=status.HTTP_404_NOT_FOUND)


def handle_stripe_payment(payment_intent):
    """Handle Stripe payment integration"""
    # In production, integrate with Stripe API
    # For now, return mock response
    payment_intent.external_id = f"pi_mock_{payment_intent.id}"
    payment_intent.client_secret = f"pi_mock_{payment_intent.id}_secret"
    payment_intent.save()
    
    return Response({
        'message': 'Payment intent created successfully',
        'client_secret': payment_intent.client_secret,
        'payment_intent': PaymentIntentSerializer(payment_intent).data
    })