from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    Category, Product, ProductVariant, Cart, CartItem,
    Order, OrderItem, PaymentIntent, Coupon, CouponUsage
)


class CategorySerializer(serializers.ModelSerializer):
    subcategories = serializers.SerializerMethodField()
    product_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'image', 'is_active', 
                 'parent', 'subcategories', 'product_count', 'created_at']
        read_only_fields = ['id', 'slug', 'subcategories', 'product_count', 'created_at']
    
    def get_subcategories(self, obj):
        subcategories = obj.subcategories.filter(is_active=True)
        return CategorySerializer(subcategories, many=True).data
    
    def get_product_count(self, obj):
        return obj.products.filter(is_active=True).count()


class ProductVariantSerializer(serializers.ModelSerializer):
    effective_price = serializers.ReadOnlyField()
    
    class Meta:
        model = ProductVariant
        fields = ['id', 'name', 'sku', 'price', 'compare_at_price', 'effective_price',
                 'inventory_count', 'attributes', 'is_active', 'created_at']
        read_only_fields = ['id', 'effective_price', 'created_at']


class ProductListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    is_on_sale = serializers.ReadOnlyField()
    discount_percentage = serializers.ReadOnlyField()
    is_in_stock = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = ['id', 'name', 'slug', 'short_description', 'product_type',
                 'category_name', 'price', 'compare_at_price', 'credit_amount',
                 'featured_image', 'is_on_sale', 'discount_percentage', 'is_in_stock',
                 'is_active', 'is_featured', 'created_at']
        read_only_fields = ['id', 'slug', 'is_on_sale', 'discount_percentage', 'is_in_stock', 'created_at']
    
    def get_is_in_stock(self, obj):
        return obj.is_in_stock()


class ProductDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)
    is_on_sale = serializers.ReadOnlyField()
    discount_percentage = serializers.ReadOnlyField()
    is_in_stock = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = ['id', 'name', 'slug', 'description', 'short_description', 'product_type',
                 'category', 'price', 'compare_at_price', 'credit_amount', 'track_inventory',
                 'inventory_count', 'allow_backorders', 'featured_image', 'images',
                 'variants', 'is_on_sale', 'discount_percentage', 'is_in_stock',
                 'is_active', 'is_featured', 'is_digital', 'created_at', 'updated_at']
        read_only_fields = ['id', 'slug', 'is_on_sale', 'discount_percentage', 'is_in_stock', 
                           'created_at', 'updated_at']
    
    def get_is_in_stock(self, obj):
        return obj.is_in_stock()


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['name', 'description', 'short_description', 'product_type', 'category',
                 'price', 'compare_at_price', 'cost_price', 'track_inventory', 'inventory_count',
                 'allow_backorders', 'credit_amount', 'featured_image', 'images',
                 'seo_title', 'seo_description', 'is_active', 'is_featured', 'is_digital']


class CartItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_image = serializers.CharField(source='product.featured_image', read_only=True)
    variant_name = serializers.CharField(source='variant.name', read_only=True)
    total_price = serializers.ReadOnlyField()
    
    class Meta:
        model = CartItem
        fields = ['id', 'product', 'variant', 'quantity', 'price', 'total_price',
                 'product_name', 'product_image', 'variant_name', 'created_at', 'updated_at']
        read_only_fields = ['id', 'price', 'total_price', 'product_name', 'product_image', 
                           'variant_name', 'created_at', 'updated_at']


class AddToCartSerializer(serializers.ModelSerializer):
    class Meta:
        model = CartItem
        fields = ['product', 'variant', 'quantity']
        
    def validate(self, data):
        product = data['product']
        variant = data.get('variant')
        quantity = data['quantity']
        
        # Check if product is active
        if not product.is_active:
            raise serializers.ValidationError("Product is not available")
        
        # Check inventory
        if product.track_inventory:
            if variant:
                available = variant.inventory_count
            else:
                available = product.inventory_count
                
            if quantity > available and not product.allow_backorders:
                raise serializers.ValidationError(f"Only {available} items available in stock")
        
        return data


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_items = serializers.ReadOnlyField()
    subtotal = serializers.ReadOnlyField()
    
    class Meta:
        model = Cart
        fields = ['id', 'items', 'total_items', 'subtotal', 'created_at', 'updated_at']
        read_only_fields = ['id', 'total_items', 'subtotal', 'created_at', 'updated_at']


class OrderItemSerializer(serializers.ModelSerializer):
    total_price = serializers.ReadOnlyField()
    
    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'variant', 'quantity', 'price', 'total_price',
                 'product_name', 'product_sku', 'created_at']
        read_only_fields = ['id', 'total_price', 'created_at']


class OrderListSerializer(serializers.ModelSerializer):
    full_billing_name = serializers.ReadOnlyField()
    item_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Order
        fields = ['id', 'order_number', 'status', 'payment_status', 'full_billing_name',
                 'email', 'subtotal', 'tax_amount', 'shipping_amount', 'discount_amount',
                 'total_amount', 'item_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'order_number', 'full_billing_name', 'item_count', 
                           'created_at', 'updated_at']
    
    def get_item_count(self, obj):
        return obj.items.count()


class OrderDetailSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    payment_intents = serializers.SerializerMethodField()
    full_billing_name = serializers.ReadOnlyField()
    full_shipping_name = serializers.ReadOnlyField()
    
    class Meta:
        model = Order
        fields = ['id', 'order_number', 'user', 'status', 'payment_status', 'email', 'phone',
                 'billing_first_name', 'billing_last_name', 'billing_company', 'billing_address1',
                 'billing_address2', 'billing_city', 'billing_state', 'billing_zip', 'billing_country',
                 'shipping_first_name', 'shipping_last_name', 'shipping_company', 'shipping_address1',
                 'shipping_address2', 'shipping_city', 'shipping_state', 'shipping_zip', 'shipping_country',
                 'subtotal', 'tax_amount', 'shipping_amount', 'discount_amount', 'total_amount',
                 'notes', 'items', 'payment_intents', 'full_billing_name', 'full_shipping_name',
                 'created_at', 'updated_at']
        read_only_fields = ['id', 'order_number', 'payment_intents', 'full_billing_name', 
                           'full_shipping_name', 'created_at', 'updated_at']
    
    def get_payment_intents(self, obj):
        return PaymentIntentSerializer(obj.payment_intents.all(), many=True).data


class OrderCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['email', 'phone', 'billing_first_name', 'billing_last_name', 'billing_company',
                 'billing_address1', 'billing_address2', 'billing_city', 'billing_state',
                 'billing_zip', 'billing_country', 'shipping_first_name', 'shipping_last_name',
                 'shipping_company', 'shipping_address1', 'shipping_address2', 'shipping_city',
                 'shipping_state', 'shipping_zip', 'shipping_country', 'notes']


class PaymentIntentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentIntent
        fields = ['id', 'order', 'payment_method', 'status', 'external_id', 'client_secret',
                 'amount', 'currency', 'metadata', 'error_message', 'created_at', 'updated_at']
        read_only_fields = ['id', 'external_id', 'client_secret', 'error_message', 
                           'created_at', 'updated_at']


class CreatePaymentIntentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentIntent
        fields = ['payment_method', 'metadata']


class CouponSerializer(serializers.ModelSerializer):
    is_valid_now = serializers.SerializerMethodField()
    
    class Meta:
        model = Coupon
        fields = ['id', 'code', 'description', 'discount_type', 'discount_value',
                 'usage_limit', 'usage_count', 'usage_limit_per_user', 'valid_from',
                 'valid_until', 'minimum_amount', 'is_active', 'is_valid_now', 'created_at']
        read_only_fields = ['id', 'usage_count', 'is_valid_now', 'created_at']
    
    def get_is_valid_now(self, obj):
        return obj.is_valid()


class ApplyCouponSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=50)
    
    def validate_code(self, value):
        try:
            coupon = Coupon.objects.get(code=value.upper())
            if not coupon.is_valid():
                raise serializers.ValidationError("Coupon is not valid or has expired")
            return value.upper()
        except Coupon.DoesNotExist:
            raise serializers.ValidationError("Invalid coupon code")


class UpdateCartItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = CartItem
        fields = ['quantity']
        
    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Quantity must be greater than 0")
        return value


class CheckoutSerializer(serializers.Serializer):
    shipping_method = serializers.CharField(max_length=50, required=False)
    coupon_code = serializers.CharField(max_length=50, required=False)
    payment_method = serializers.ChoiceField(choices=PaymentIntent.PAYMENT_METHODS)
    save_address = serializers.BooleanField(default=False, required=False)
    
    # Billing address
    billing_first_name = serializers.CharField(max_length=100)
    billing_last_name = serializers.CharField(max_length=100)
    billing_company = serializers.CharField(max_length=100, required=False, allow_blank=True)
    billing_address1 = serializers.CharField(max_length=255)
    billing_address2 = serializers.CharField(max_length=255, required=False, allow_blank=True)
    billing_city = serializers.CharField(max_length=100)
    billing_state = serializers.CharField(max_length=100)
    billing_zip = serializers.CharField(max_length=20)
    billing_country = serializers.CharField(max_length=100, default='US')
    
    # Shipping address
    shipping_same_as_billing = serializers.BooleanField(default=True)
    shipping_first_name = serializers.CharField(max_length=100, required=False, allow_blank=True)
    shipping_last_name = serializers.CharField(max_length=100, required=False, allow_blank=True)
    shipping_company = serializers.CharField(max_length=100, required=False, allow_blank=True)
    shipping_address1 = serializers.CharField(max_length=255, required=False, allow_blank=True)
    shipping_address2 = serializers.CharField(max_length=255, required=False, allow_blank=True)
    shipping_city = serializers.CharField(max_length=100, required=False, allow_blank=True)
    shipping_state = serializers.CharField(max_length=100, required=False, allow_blank=True)
    shipping_zip = serializers.CharField(max_length=20, required=False, allow_blank=True)
    shipping_country = serializers.CharField(max_length=100, required=False, allow_blank=True)
    
    notes = serializers.CharField(required=False, allow_blank=True)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    
    def validate(self, data):
        # If shipping is not same as billing, validate shipping fields
        if not data.get('shipping_same_as_billing', True):
            shipping_required = ['shipping_first_name', 'shipping_last_name', 'shipping_address1',
                               'shipping_city', 'shipping_state', 'shipping_zip']
            for field in shipping_required:
                if not data.get(field):
                    raise serializers.ValidationError({field: "This field is required when shipping address is different from billing"})
        
        return data