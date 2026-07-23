from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    
    # Vendor URLs
    path('create-store/', views.create_store, name='create_store'),
    path('vendor/dashboard/', views.vendor_dashboard, name='vendor_dashboard'),
    
    # Product URLs
    path('store/<int:store_id>/add-product/', views.add_product, name='add_product'),
    path('store/<int:store_id>/products/', views.store_products, name='store_products'),
    path('products/', views.product_list, name='product_list'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('product/<int:product_id>/review/', views.add_review, name='add_review'),   # ← This line
    
    # Cart URLs
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('clear-cart/', views.clear_cart, name='clear_cart'),
    path('checkout/', views.checkout, name='checkout'),
]