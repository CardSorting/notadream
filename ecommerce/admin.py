from django.contrib import admin
from .models import (
    Category, Product, ProductVariant, Cart, CartItem,
    Order, OrderItem, PaymentIntent, Coupon, CouponUsage
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'parent', 'is_active', 'created_at']
    list_filter = ['is_active', 'parent']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}


class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 0
    fields = ['name', 'sku', 'price', 'inventory_count', 'is_active']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'product_type', 'price', 'inventory_count', 'is_active', 'is_featured']
    list_filter = ['product_type', 'category', 'is_active', 'is_featured', 'created_at']
    search_fields = ['name', 'description', 'short_description']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductVariantInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'description', 'short_description', 'category', 'product_type')
        }),
        ('Pricing', {
            'fields': ('price', 'compare_at_price', 'cost_price', 'credit_amount')
        }),
        ('Inventory', {
            'fields': ('track_inventory', 'inventory_count', 'allow_backorders')
        }),
        ('Media', {
            'fields': ('featured_image', 'images')
        }),
        ('SEO', {
            'fields': ('seo_title', 'seo_description'),
            'classes': ['collapse']
        }),
        ('Status', {
            'fields': ('is_active', 'is_featured', 'is_digital')
        })
    )


@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):
    list_display = ['name', 'product', 'sku', 'price', 'inventory_count', 'is_active']
    list_filter = ['is_active', 'product__category']
    search_fields = ['name', 'sku', 'product__name']


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ['total_price']


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'session_key', 'total_items', 'subtotal', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'session_key']
    readonly_fields = ['total_items', 'subtotal']
    inlines = [CartItemInline]


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['total_price']


class PaymentIntentInline(admin.TabularInline):
    model = PaymentIntent
    extra = 0
    readonly_fields = ['external_id', 'client_secret']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'user', 'status', 'payment_status', 'total_amount', 'created_at']
    list_filter = ['status', 'payment_status', 'created_at']
    search_fields = ['order_number', 'email', 'billing_first_name', 'billing_last_name']
    readonly_fields = ['order_number', 'created_at', 'updated_at']
    inlines = [OrderItemInline, PaymentIntentInline]
    
    fieldsets = (
        ('Order Information', {
            'fields': ('order_number', 'user', 'status', 'payment_status', 'email', 'phone')
        }),
        ('Billing Address', {
            'fields': ('billing_first_name', 'billing_last_name', 'billing_company',
                      'billing_address1', 'billing_address2', 'billing_city',
                      'billing_state', 'billing_zip', 'billing_country')
        }),
        ('Shipping Address', {
            'fields': ('shipping_first_name', 'shipping_last_name', 'shipping_company',
                      'shipping_address1', 'shipping_address2', 'shipping_city',
                      'shipping_state', 'shipping_zip', 'shipping_country'),
            'classes': ['collapse']
        }),
        ('Pricing', {
            'fields': ('subtotal', 'tax_amount', 'shipping_amount', 'discount_amount', 'total_amount')
        }),
        ('Notes', {
            'fields': ('notes',),
            'classes': ['collapse']
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ['collapse']
        })
    )


@admin.register(PaymentIntent)
class PaymentIntentAdmin(admin.ModelAdmin):
    list_display = ['id', 'order', 'payment_method', 'status', 'amount', 'created_at']
    list_filter = ['payment_method', 'status', 'created_at']
    search_fields = ['order__order_number', 'external_id']
    readonly_fields = ['external_id', 'client_secret', 'created_at', 'updated_at']


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ['code', 'discount_type', 'discount_value', 'usage_count', 'usage_limit', 'is_active', 'valid_until']
    list_filter = ['discount_type', 'is_active', 'created_at']
    search_fields = ['code', 'description']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('code', 'description', 'discount_type', 'discount_value')
        }),
        ('Usage Limits', {
            'fields': ('usage_limit', 'usage_count', 'usage_limit_per_user')
        }),
        ('Validity', {
            'fields': ('valid_from', 'valid_until')
        }),
        ('Restrictions', {
            'fields': ('minimum_amount', 'applicable_products', 'applicable_categories'),
            'classes': ['collapse']
        }),
        ('Status', {
            'fields': ('is_active',)
        })
    )


@admin.register(CouponUsage)
class CouponUsageAdmin(admin.ModelAdmin):
    list_display = ['coupon', 'user', 'order', 'discount_amount', 'created_at']
    list_filter = ['created_at']
    search_fields = ['coupon__code', 'user__username', 'order__order_number']