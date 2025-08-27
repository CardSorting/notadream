from django.urls import path
from . import views

app_name = 'ecommerce'

urlpatterns = [
    # Categories
    path('categories/', views.CategoryListView.as_view(), name='category-list'),
    path('categories/<slug:slug>/', views.CategoryDetailView.as_view(), name='category-detail'),
    
    # Products
    path('products/', views.ProductListView.as_view(), name='product-list'),
    path('products/featured/', views.FeaturedProductsView.as_view(), name='featured-products'),
    path('products/search/', views.product_search, name='product-search'),
    path('products/<slug:slug>/', views.ProductDetailView.as_view(), name='product-detail'),
    
    # Shopping Cart
    path('cart/', views.get_cart, name='get-cart'),
    path('cart/add/', views.add_to_cart, name='add-to-cart'),
    path('cart/items/<uuid:item_id>/', views.update_cart_item, name='update-cart-item'),
    path('cart/items/<uuid:item_id>/remove/', views.remove_from_cart, name='remove-from-cart'),
    path('cart/clear/', views.clear_cart, name='clear-cart'),
    path('cart/apply-coupon/', views.apply_coupon, name='apply-coupon'),
    
    # Checkout & Orders
    path('checkout/', views.checkout, name='checkout'),
    path('orders/', views.OrderListView.as_view(), name='order-list'),
    path('orders/<str:order_number>/', views.OrderDetailView.as_view(), name='order-detail'),
    
    # Payments
    path('orders/<str:order_number>/payment/', views.create_payment_intent, name='create-payment-intent'),
    path('payments/<uuid:payment_intent_id>/confirm/', views.confirm_payment, name='confirm-payment'),
    
    # Coupons
    path('coupons/', views.CouponListView.as_view(), name='coupon-list'),
    path('coupons/<str:code>/validate/', views.validate_coupon, name='validate-coupon'),
]