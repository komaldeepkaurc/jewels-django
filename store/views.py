from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Product, ContactQuery, UserRegistration, Cart, Order, OrderItem
import random
import string

# Basic views
def home(request):
    products = Product.objects.all()[:6]
    return render(request, 'home.html', {'products': products})

def collections(request):
    products = Product.objects.all()
    return render(request, 'collections.html', {'products': products})

def about(request):
    return render(request, 'about.html')

def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        query = request.POST.get('query')
        
        ContactQuery.objects.create(
            name=name,
            email=email,
            mobile=mobile,
            query=query
        )
        messages.success(request, 'Your query has been submitted successfully!')
        return redirect('contact')
    
    return render(request, 'contact.html')

# Authentication views
def register(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        password = request.POST.get('password')
        address = request.POST.get('address')
        pincode = request.POST.get('pincode')
        
        # Check if email already exists
        if UserRegistration.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered!')
            return redirect('register')
        
        UserRegistration.objects.create(
            name=name,
            email=email,
            mobile=mobile,
            password=password,
            address=address,
            pincode=pincode
        )
        messages.success(request, 'Registration successful! You can now login.')
        return redirect('login')
    
    return render(request, 'register.html')

def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        try:
            user = UserRegistration.objects.get(email=email, password=password)
            # Store user email in session
            request.session['user_email'] = email
            request.session['user_name'] = user.name
            messages.success(request, f'Welcome back, {user.name}!')
            return redirect('home')
        except UserRegistration.DoesNotExist:
            messages.error(request, 'Invalid email or password!')
    
    return render(request, 'login.html')

def logout_view(request):
    request.session.flush()
    messages.success(request, 'Logged out successfully!')
    return redirect('home')

# Cart views
def add_to_cart(request, product_id):
    # Check if user is logged in
    user_email = request.session.get('user_email')
    if not user_email:
        messages.error(request, 'Please login to add items to cart!')
        return redirect('login')
    
    product = get_object_or_404(Product, id=product_id)
    
    # Check if product already in cart
    cart_item, created = Cart.objects.get_or_create(
        user_email=user_email,
        product=product,
        defaults={'quantity': 1}
    )
    
    if not created:
        # If already exists, increase quantity
        cart_item.quantity += 1
        cart_item.save()
        messages.success(request, f'{product.name} quantity updated in cart!')
    else:
        messages.success(request, f'{product.name} added to cart!')
    
    return redirect('view_cart')

def view_cart(request):
    user_email = request.session.get('user_email')
    if not user_email:
        messages.error(request, 'Please login to view cart!')
        return redirect('login')
    
    cart_items = Cart.objects.filter(user_email=user_email)
    
    # Calculate total
    total = sum(item.get_total_price() for item in cart_items)
    
    context = {
        'cart_items': cart_items,
        'total': total
    }
    return render(request, 'cart.html', context)

def update_cart(request, cart_id):
    if request.method == 'POST':
        cart_item = get_object_or_404(Cart, id=cart_id)
        action = request.POST.get('action')
        
        if action == 'increase':
            cart_item.quantity += 1
            cart_item.save()
        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
            else:
                cart_item.delete()
                messages.success(request, 'Item removed from cart!')
                return redirect('view_cart')
        
    return redirect('view_cart')

def remove_from_cart(request, cart_id):
    cart_item = get_object_or_404(Cart, id=cart_id)
    cart_item.delete()
    messages.success(request, 'Item removed from cart!')
    return redirect('view_cart')

# Order views
def generate_order_number():
    return 'ORD-' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))

def checkout(request):
    user_email = request.session.get('user_email')
    if not user_email:
        messages.error(request, 'Please login to checkout!')
        return redirect('login')
    
    cart_items = Cart.objects.filter(user_email=user_email)
    
    if not cart_items.exists():
        messages.error(request, 'Your cart is empty!')
        return redirect('view_cart')
    
    if request.method == 'POST':
        # Get user info
        user = UserRegistration.objects.get(email=user_email)
        
        # Calculate total
        total = sum(item.get_total_price() for item in cart_items)
        
        # Create order
        order = Order.objects.create(
            order_number=generate_order_number(),
            user_email=user.email,
            user_name=user.name,
            user_mobile=user.mobile,
            shipping_address=user.address,
            pincode=user.pincode,
            total_amount=total,
            status='pending'
        )
        
        # Create order items
        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price=cart_item.product.price
            )
        
        # Clear cart
        cart_items.delete()
        
        messages.success(request, f'Order placed successfully! Order Number: {order.order_number}')
        return redirect('my_orders')
    
    # Calculate total for GET request
    total = sum(item.get_total_price() for item in cart_items)
    user = UserRegistration.objects.get(email=user_email)
    
    context = {
        'cart_items': cart_items,
        'total': total,
        'user': user
    }
    return render(request, 'checkout.html', context)

def my_orders(request):
    user_email = request.session.get('user_email')
    if not user_email:
        messages.error(request, 'Please login to view orders!')
        return redirect('login')
    
    orders = Order.objects.filter(user_email=user_email).exclude(status='delivered').order_by('-created_at')
    
    context = {
        'orders': orders
    }
    return render(request, 'my_orders.html', context)

def order_detail(request, order_id):
    user_email = request.session.get('user_email')
    if not user_email:
        messages.error(request, 'Please login!')
        return redirect('login')
    
    order = get_object_or_404(Order, id=order_id, user_email=user_email)
    
    context = {
        'order': order
    }
    return render(request, 'order_detail.html', context)