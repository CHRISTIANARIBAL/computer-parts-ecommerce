from django.shortcuts import render, get_object_or_404
from .models import *
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import *
from datetime import timedelta
from django.utils import timezone

def user_register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully. You can now log in.')
            return redirect('user_login')
    else:
        form = RegisterForm()
    return render(request, 'shop/register.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if user.is_superuser:
                return redirect('admin_dashboard')
            else:
                return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'shop/login.html')

def admin_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_staff:
            login(request, user)
            return redirect('admin_dashboard')
        else:
            return render(request, 'shop/admin_login.html', {'error': 'Invalid credentials'})
    return render(request, 'shop/admin_login.html')

def user_logout(request):
    logout(request)
    return redirect('user_login')

def admin_logout(request):
    logout(request)
    return redirect('admin_login')
# --- User Views ---
def home(request):
    products = Product.objects.all()
    return render(request, 'shop/home.html', {'products': products})

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'shop/product_detail.html', {'product': product})

def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart = request.session.get('cart', {})

    if str(pk) in cart:
        cart[str(pk)] += 1
    else:
        cart[str(pk)] = 1

    request.session['cart'] = cart
    return redirect('home')

def view_cart(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total_price = 0

    for product_id, quantity in cart.items():
        product = Product.objects.get(pk=product_id)
        subtotal = product.price * quantity
        total_price += subtotal
        cart_items.append({'product': product, 'quantity': quantity, 'subtotal': subtotal})

    return render(request, 'shop/cart.html', {
        'cart_items': cart_items,
        'total_price': total_price
    })


def update_cart(request, product_id):
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        action = request.POST.get('action')
        product = get_object_or_404(Product, pk=product_id)
        product_key = str(product_id)  # ✅ Always use string keys

        if product_key in cart:
            if action == 'increase':
                cart[product_key] += 1
            elif action == 'decrease':
                # ✅ Decrease quantity or remove if zero
                if cart[product_key] > 1:
                    cart[product_key] -= 1
                else:
                    del cart[product_key]
        else:
            # If not in cart, just add one
            cart[product_key] = 1

        # ✅ Save updated cart back to session
        request.session['cart'] = cart
        request.session.modified = True

    return redirect('view_cart')

def remove_from_cart(request, product_id):
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        if str(product_id) in cart:
            del cart[str(product_id)]
        request.session['cart'] = cart
    return redirect('view_cart')

def checkout(request):
    if request.method == 'POST':
        selected_ids = request.POST.getlist('selected_items')

        if not selected_ids:
            # if no items selected, redirect back
            return redirect('view_cart')

        cart = request.session.get('cart', {})
        selected_items = []
        total_price = 0

        for product_id in selected_ids:
            if product_id in cart:
                product = Product.objects.get(pk=product_id)
                quantity = cart[product_id]
                subtotal = product.price * quantity
                total_price += subtotal
                selected_items.append({
                    'product': product,
                    'quantity': quantity,
                    'subtotal': subtotal
                })

        # ✅ Store selected items temporarily for order confirmation
        request.session['checkout_items'] = selected_ids
        request.session['checkout_total'] = float(total_price)

        return render(request, 'shop/checkout.html', {
            'cart_items': selected_items,
            'total_price': total_price
        })
    
    # fallback if accessed directly
    return redirect('view_cart')

@login_required
def order_confirmation(request):
    latest_order = Order.objects.filter(user=request.user).last()
    
    # Get order items for that order
    order_items = OrderItem.objects.filter(order=latest_order)
    
    # Static rider and delivery details
    rider_name = "John Dela Cruz"
    expected_delivery = timezone.now() + timedelta(days=3)
    
    # Try to get the user's profile (optional)
    address = "No address provided"
    if hasattr(request.user, 'userprofile'):
        address = request.user.userprofile.address
    
    context = {
        'order': latest_order,
        'order_items': order_items,
        'rider_name': rider_name,
        'address': address,
        'expected_delivery': expected_delivery,
    }
    
    return render(request, 'shop/order_confirmation.html', context)

@login_required
def place_order(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('view_cart')

    total_price = 0
    order = Order.objects.create(user=request.user, total_price=0)

    for product_id, quantity in cart.items():
        product = Product.objects.get(pk=product_id)
        subtotal = product.price * quantity
        total_price += subtotal

        # Create order item
        OrderItem.objects.create(order=order, product=product, quantity=quantity)

        # Reduce stock
        product.stock -= quantity
        product.save()

    order.total_price = total_price
    order.save()

    # Clear the cart
    request.session['cart'] = {}

    return redirect('order_confirmation')

@login_required(login_url='/myadmin/login/')
def admin_dashboard(request):
    return render(request, 'shop/admin_dashboard.html')

# PRODUCTS
@login_required(login_url='/myadmin/login/')
def admin_products(request):
    products = Product.objects.all()
    return render(request, 'shop/admin_products.html', {'products': products})

def add_product(request):
    categories = Category.objects.all()

    if request.method == 'POST':
        product_name = request.POST.get('name')
        description = request.POST.get('description')
        price = request.POST.get('price')
        stock = request.POST.get('stock')
        image = request.FILES.get('image')

        category_id = request.POST.get('category')
        new_category_name = request.POST.get('new_category')

        # ✅ Handle category creation or selection
        if new_category_name:
            category, created = Category.objects.get_or_create(name=new_category_name)
        elif category_id:
            category = Category.objects.get(id=category_id)
        else:
            category = None

        # ✅ Create product
        if category:
            Product.objects.create(
                category=category,
                name=product_name,
                description=description,
                price=price,
                stock=stock,
                image=image
            )
            return redirect('admin_products')  # Change to your product list URL name
        else:
            return render(request, 'shop/admin_products.html', {
                'categories': categories,
                'error': 'Please select or create a category.'
            })

    return render(request, 'shop/admin_product_form.html', {'categories': categories})

def clean_stock(self):
    stock = self.cleaned_data.get('stock')
    if stock > 9999999999:
        raise forms.ValidationError("Stock number too large!")
    return stock

@login_required(login_url='/myadmin/login/')
def edit_product(request, id):
    product = get_object_or_404(Product, id=id)
    categories = Category.objects.all()
    if request.method == 'POST':
        product.name = request.POST['name']
        product.price = request.POST['price']
        product.stock = request.POST['stock']
        product.category_id = request.POST['category']
        product.description = request.POST['description']
        if request.FILES.get('image'):
            product.image = request.FILES['image']
        product.save()
        return redirect('admin_products')
    return render(request, 'shop/admin_product_form.html', {'product': product, 'categories': categories})

@login_required(login_url='/myadmin/login/')
def delete_product(request, id):
    product = get_object_or_404(Product, id=id)
    product.delete()
    return redirect('admin_products')

# CATEGORIES
@login_required(login_url='/myadmin/login/')
def admin_categories(request):
    categories = Category.objects.all()
    return render(request, 'shop/admin_categories.html', {'categories': categories})

@login_required(login_url='/myadmin/login/')
def add_category(request):
    if request.method == 'POST':
        name = request.POST['name']
        Category.objects.create(name=name)
        return redirect('admin_categories')
    return render(request, 'shop/admin_category_form.html')

@login_required(login_url='/myadmin/login/')
def edit_category(request, id):
    category = get_object_or_404(Category, id=id)
    if request.method == 'POST':
        category.name = request.POST['name']
        category.save()
        return redirect('admin_categories')
    return render(request, 'shop/admin_category_form.html', {'category': category})

@login_required(login_url='/myadmin/login/')
def delete_category(request, id):
    category = get_object_or_404(Category, id=id)
    category.delete()
    return redirect('admin_categories')

# ORDERS
@login_required(login_url='/myadmin/login/')
def admin_orders(request):
    # 🗑 Handle individual delete
    if request.method == 'POST':
        if 'delete_order' in request.POST:
            order_id = request.POST.get('order_id')
            Order.objects.filter(id=order_id).delete()
            return redirect('admin_orders')

        # 🗑 Handle delete all
        elif 'delete_all' in request.POST:
            Order.objects.all().delete()
            return redirect('admin_orders')

        # ✅ Handle status update
        elif 'update_status' in request.POST:
            order_id = request.POST.get('order_id')
            new_status = request.POST.get('status')
            order = Order.objects.get(id=order_id)
            order.status = new_status
            order.save()
            return redirect('admin_orders')

    # Display orders
    orders = Order.objects.all().order_by('-created_at')
    status_choices = Order._meta.get_field('status').choices
    return render(request, 'shop/admin_orders.html', {
        'orders': orders,
        'status_choices': status_choices
    })

@login_required(login_url='/myadmin/login/')
def view_order(request, order_id):
    order = Order.objects.get(id=order_id)
    order_items = order.orderitem_set.all()
    return render(request, 'shop/admin_view_order.html', {'order': order, 'order_items': order_items})

# # USERS
# @login_required(login_url='/myadmin/login/')
# def admin_users(request):
#     users = User.objects.all()
#     return render(request, 'shop/admin_users.html', {'users': users})

@login_required(login_url='/myadmin/login/')
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.user == user:
        messages.error(request, "You cannot delete your own account.")
        return redirect('admin_users')

    user.delete()
    messages.success(request, "User deleted successfully.")
    return redirect('admin_users')