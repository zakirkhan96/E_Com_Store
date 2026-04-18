from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Count, Q
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from accounts.models import Profile
from order.models import Order, OrderStatusHistory
from product.models import Product, Category
from .forms import ProductForm, CategoryForm
import json
from datetime import timedelta
from django.utils import timezone


def is_admin(user):
    """Check if user is superuser/admin"""
    return user.is_superuser


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """Main admin dashboard with statistics"""
    
    # Order statistics
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status='pending').count()
    processing_orders = Order.objects.filter(status='processing').count()
    shipped_orders = Order.objects.filter(status='shipped').count()
    completed_orders = Order.objects.filter(status='completed').count()
    cancelled_orders = Order.objects.filter(status='cancelled').count()
    
    # Revenue statistics
    total_revenue = sum(order.total_paid for order in Order.objects.filter(status__in=['completed', 'shipped']))
    
    # Product statistics
    total_products = Product.objects.count()
    active_products = Product.objects.filter(is_active=True).count()
    out_of_stock = Product.objects.filter(stock=0).count()
    
    # Category statistics
    total_categories = Category.objects.count()

    # Vendor statistics
    pending_vendors = Profile.objects.filter(account_type=Profile.VENDOR, vendor_approved=False).order_by('-created_at')
    pending_vendor_count = pending_vendors.count()
    approved_vendor_count = Profile.objects.filter(account_type=Profile.VENDOR, vendor_approved=True).count()
    
    # Recent orders
    recent_orders = Order.objects.all().order_by('-created_at')[:10]
    
    # Chart data - orders by status (last 30 days)
    last_30_days = timezone.now() - timedelta(days=30)
    orders_by_status = {
        'pending': Order.objects.filter(status='pending', created_at__gte=last_30_days).count(),
        'processing': Order.objects.filter(status='processing', created_at__gte=last_30_days).count(),
        'shipped': Order.objects.filter(status='shipped', created_at__gte=last_30_days).count(),
        'completed': Order.objects.filter(status='completed', created_at__gte=last_30_days).count(),
        'cancelled': Order.objects.filter(status='cancelled', created_at__gte=last_30_days).count(),
    }
    
    # Daily orders for line chart (last 7 days)
    daily_orders = {}
    for i in range(7):
        date = timezone.now() - timedelta(days=6-i)
        date_str = date.strftime('%m-%d')
        count = Order.objects.filter(
            created_at__date=date.date()
        ).count()
        daily_orders[date_str] = count
    
    context = {
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'processing_orders': processing_orders,
        'shipped_orders': shipped_orders,
        'completed_orders': completed_orders,
        'cancelled_orders': cancelled_orders,
        'total_revenue': total_revenue,
        'total_products': total_products,
        'active_products': active_products,
        'out_of_stock': out_of_stock,
        'total_categories': total_categories,
        'pending_vendors': pending_vendors,
        'pending_vendor_count': pending_vendor_count,
        'approved_vendor_count': approved_vendor_count,
        'recent_orders': recent_orders,
        'orders_by_status': json.dumps(orders_by_status),
        'daily_orders': json.dumps(daily_orders),
    }
    
    return render(request, 'dashboard/dashboard.html', context)


@login_required
@user_passes_test(is_admin)
def products_manage(request):
    """Manage products - list, add, edit, delete"""
    products = Product.objects.all().order_by('-created_at')
    
    if request.method == 'POST' and 'add_product' in request.POST:
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product added successfully!')
            return redirect('dashboard:products')
    else:
        form = ProductForm()
    
    context = {
        'products': products,
        'form': form,
    }
    return render(request, 'dashboard/products.html', context)


@login_required
@user_passes_test(is_admin)
def product_edit(request, product_id):
    """Edit a product"""
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('dashboard:products')
    else:
        form = ProductForm(instance=product)
    
    context = {
        'form': form,
        'product': product,
        'is_edit': True,
    }
    return render(request, 'dashboard/product_form.html', context)


@login_required
@user_passes_test(is_admin)
@require_http_methods(["POST"])
def product_delete(request, product_id):
    """Delete a product"""
    product = get_object_or_404(Product, id=product_id)
    product_name = product.product_name
    product.delete()
    messages.success(request, f'Product "{product_name}" deleted successfully!')
    return redirect('dashboard:products')


@login_required
@user_passes_test(is_admin)
def categories_manage(request):
    """Manage categories - list, add, edit, delete"""
    categories = Category.objects.all().order_by('-created_at')
    
    if request.method == 'POST' and 'add_category' in request.POST:
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category added successfully!')
            return redirect('dashboard:categories')
    else:
        form = CategoryForm()
    
    context = {
        'categories': categories,
        'form': form,
    }
    return render(request, 'dashboard/categories.html', context)


@login_required
@user_passes_test(is_admin)
def category_edit(request, category_id):
    """Edit a category"""
    category = get_object_or_404(Category, id=category_id)
    
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated successfully!')
            return redirect('dashboard:categories')
    else:
        form = CategoryForm(instance=category)
    
    context = {
        'form': form,
        'category': category,
        'is_edit': True,
    }
    return render(request, 'dashboard/category_form.html', context)


@login_required
@user_passes_test(is_admin)
@require_http_methods(["POST"])
def category_delete(request, category_id):
    """Delete a category"""
    category = get_object_or_404(Category, id=category_id)
    category_name = category.category_name
    category.delete()
    messages.success(request, f'Category "{category_name}" deleted successfully!')
    return redirect('dashboard:categories')


@login_required
@user_passes_test(is_admin)
def order_update_status(request, order_id):
    """Update order status"""
    order = get_object_or_404(Order, id=order_id)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status and new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            messages.success(request, f'Order status updated to {new_status}!')
            return redirect('dashboard:orders')
    
    context = {
        'order': order,
        'status_choices': Order.STATUS_CHOICES,
    }
    return render(request, 'dashboard/order_status_form.html', context)


@login_required
@user_passes_test(is_admin)
def orders_manage(request):
    """Manage orders - view and update status"""
    orders = Order.objects.all().order_by('-created_at')
    
    # Filter by status if provided
    status_filter = request.GET.get('status')
    if status_filter:
        orders = orders.filter(status=status_filter)
    
    context = {
        'orders': orders,
        'status_filter': status_filter,
    }
    return render(request, 'dashboard/orders.html', context)


@login_required
@user_passes_test(is_admin)
def orders_by_status(request, status):
    """View orders filtered by status"""
    if status not in dict(Order.STATUS_CHOICES):
        return redirect('dashboard:orders')
    
    orders = Order.objects.filter(status=status).order_by('-created_at')
    status_display = dict(Order.STATUS_CHOICES).get(status, status)
    
    context = {
        'orders': orders,
        'status': status,
        'status_display': status_display,
    }
    return render(request, 'dashboard/orders_by_status.html', context)


@login_required
@user_passes_test(is_admin)
def pending_vendor_requests(request):
    vendors = Profile.objects.filter(account_type=Profile.VENDOR, vendor_approved=False).order_by('-created_at')
    return render(request, 'dashboard/pending_vendors.html', {'vendors': vendors})


@login_required
@user_passes_test(is_admin)
def pending_vendor_detail(request, profile_id):
    vendor = get_object_or_404(Profile, id=profile_id, account_type=Profile.VENDOR)
    return render(request, 'dashboard/vendor_detail.html', {'vendor': vendor})


@login_required
@user_passes_test(is_admin)
def approve_vendor(request, profile_id):
    vendor = get_object_or_404(Profile, id=profile_id, account_type=Profile.VENDOR)
    vendor.vendor_approved = True
    vendor.save()
    messages.success(request, f'Vendor {vendor.user.username} has been approved.')
    return redirect('dashboard:pending_vendors')


@login_required
@user_passes_test(is_admin)
def reject_vendor(request, profile_id):
    vendor = get_object_or_404(Profile, id=profile_id, account_type=Profile.VENDOR)
    vendor.account_type = Profile.CUSTOMER
    vendor.vendor_approved = False
    vendor.save()
    messages.success(request, f'Vendor request for {vendor.user.username} has been rejected.')
    return redirect('dashboard:pending_vendors')


@login_required
@user_passes_test(is_admin)
def products_by_status(request, is_active=None):
    """View products filtered by status"""
    if is_active == 'active':
        products = Product.objects.filter(is_active=True).order_by('-created_at')
        title = "Active Products"
    elif is_active == 'inactive':
        products = Product.objects.filter(is_active=False).order_by('-created_at')
        title = "Inactive Products"
    else:
        products = Product.objects.all().order_by('-created_at')
        title = "All Products"
    
    context = {
        'products': products,
        'title': title,
        'is_active': is_active,
    }
    return render(request, 'dashboard/products_by_status.html', context)


@login_required
@user_passes_test(is_admin)
def products_low_stock(request):
    """View products with low or no stock"""
    products = Product.objects.filter(stock=0).order_by('-created_at')
    
    context = {
        'products': products,
        'title': 'Out of Stock Products',
    }
    return render(request, 'dashboard/products_low_stock.html', context)
