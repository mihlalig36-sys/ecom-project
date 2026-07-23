from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from .forms import CustomUserCreationForm, StoreForm, ProductForm
from .models import Store, Product, Review


def home(request):
    return render(request, 'home.html')


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('home')


# Vendor Features
@login_required
def create_store(request):
    if request.user.user_type != 'vendor':
        return redirect('home')
    
    if request.method == 'POST':
        form = StoreForm(request.POST, request.FILES)
        if form.is_valid():
            store = form.save(commit=False)
            store.vendor = request.user
            store.save()
            return redirect('vendor_dashboard')
    else:
        form = StoreForm()
    return render(request, 'create_store.html', {'form': form})


@login_required
def vendor_dashboard(request):
    if request.user.user_type != 'vendor':
        return redirect('home')
    stores = Store.objects.filter(vendor=request.user)
    return render(request, 'vendor_dashboard.html', {'stores': stores})


@login_required
def add_product(request, store_id):
    if request.user.user_type != 'vendor':
        return redirect('home')
    
    try:
        store = Store.objects.get(id=store_id, vendor=request.user)
    except Store.DoesNotExist:
        return redirect('vendor_dashboard')
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.store = store
            product.save()
            return redirect('store_products', store_id=store.id)
    else:
        form = ProductForm()
    
    return render(request, 'add_product.html', {'form': form, 'store': store})


@login_required
def store_products(request, store_id):
    if request.user.user_type != 'vendor':
        return redirect('home')
    
    try:
        store = Store.objects.get(id=store_id, vendor=request.user)
    except Store.DoesNotExist:
        return redirect('vendor_dashboard')
    
    products = Product.objects.filter(store=store)
    return render(request, 'store_products.html', {'store': store, 'products': products})


def product_list(request):
    products = Product.objects.all().order_by('-created_at')
    return render(request, 'product_list.html', {'products': products})


# Cart Functions
def add_to_cart(request, product_id):
    try:
        product = Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        return redirect('product_list')
    
    cart = request.session.get('cart', {})
    
    if str(product_id) in cart:
        cart[str(product_id)]['quantity'] += 1
    else:
        cart[str(product_id)] = {
            'name': product.name,
            'price': str(product.price),
            'quantity': 1,
            'store': product.store.name
        }
    
    request.session['cart'] = cart
    request.session.modified = True
    
    # Optional: Show success message
    from django.contrib import messages
    messages.success(request, f"{product.name} added to cart!")
    
    return redirect('product_list')


def view_cart(request):
    cart = request.session.get('cart', {})
    total = sum(float(item['price']) * item['quantity'] for item in cart.values())
    return render(request, 'cart.html', {'cart': cart, 'total': total})


def clear_cart(request):
    request.session['cart'] = {}
    return redirect('view_cart')

from django.core.mail import send_mail
from django.conf import settings


@login_required
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('view_cart')
    
    total = sum(float(item['price']) * item['quantity'] for item in cart.values())
    
    if request.method == 'POST':
        # Create simple order (you can expand this later)
        order_summary = f"Order from {request.user.username}\n\n"
        for item in cart.values():
            order_summary += f"{item['quantity']}x {item['name']} - R{item['price']}\n"
        order_summary += f"\nTotal: R{total:.2f}"
        
        # Send confirmation email
        try:
            send_mail(
                'Order Confirmation - Ecom Platform',
                order_summary,
                settings.DEFAULT_FROM_EMAIL,
                [request.user.email],
                fail_silently=False,
            )
        except:
            pass  # Email failed, but order still "completed"
        
        # Clear cart
        request.session['cart'] = {}
        
        return render(request, 'order_success.html', {'total': total})
    
    return render(request, 'checkout.html', {'cart': cart, 'total': total})


@login_required
def add_review(request, product_id):
    try:
        product = Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        return redirect('product_list')
    
    if request.method == 'POST':
        rating = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '')
        
        # Check if user bought this product (Verified review)
        # For simplicity, we'll mark as verified if they are a buyer
        status = 'verified' if request.user.user_type == 'buyer' else 'unverified'
        
        Review.objects.create(
            product=product,
            buyer=request.user,
            rating=rating,
            comment=comment,
            status=status
        )
        return redirect('product_detail', product_id=product.id)
    
    return render(request, 'add_review.html', {'product': product}) 


def product_detail(request, product_id):
    try:
        product = Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        return redirect('product_list')
    
    reviews = product.reviews.all()
    return render(request, 'product_detail.html', {
        'product': product,
        'reviews': reviews
    })


def product_detail(request, product_id):
    try:
        product = Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        return redirect('product_list')
    
    reviews = product.reviews.all().order_by('-created_at')
    return render(request, 'product_detail.html', {
        'product': product,
        'reviews': reviews
    })


def product_detail(request, product_id):
    try:
        product = Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        return redirect('product_list')
    
    reviews = product.reviews.all().order_by('-created_at')
    return render(request, 'product_detail.html', {
        'product': product,
        'reviews': reviews
    })

from rest_framework import viewsets, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Store, Product, Review
from .serializers import StoreSerializer, ProductSerializer, ReviewSerializer

# Vendor-only access for creating/editing
class IsVendor(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.user_type == 'vendor'

class StoreViewSet(viewsets.ModelViewSet):
    queryset = Store.objects.all()
    serializer_class = StoreSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(vendor=self.request.user)

    def get_queryset(self):
        if self.request.user.user_type == 'vendor':
            return Store.objects.filter(vendor=self.request.user)
        return Store.objects.all()

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save()

class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated] 

# ====================== REST API ViewSets ======================

from rest_framework import viewsets, permissions
from django_filters.rest_framework import DjangoFilterBackend
from .serializers import StoreSerializer, ProductSerializer, ReviewSerializer
from .models import Store, Product, Review


class IsVendorOrReadOnly(permissions.BasePermission):
    """Only vendors can create/edit, everyone can read"""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:   # GET, HEAD, OPTIONS
            return True
        return request.user.is_authenticated and request.user.user_type == 'vendor'


class StoreViewSet(viewsets.ModelViewSet):
    serializer_class = StoreSerializer
    permission_classes = [permissions.IsAuthenticated, IsVendorOrReadOnly] 
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['vendor']
    queryset = Store.objects.all()

    def get_queryset(self):
        if self.request.user.is_authenticated and self.request.user.user_type == 'vendor':
            return Store.objects.filter(vendor=self.request.user)
        return Store.objects.all()   # Buyers can see all stores

    def perform_create(self, serializer):
        serializer.save(vendor=self.request.user)


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated, IsVendorOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['store']
    queryset = Store.objects.all()


    def get_queryset(self):
        return Product.objects.all()


class ReviewViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['product']
    queryset = Store.objects.all()
