from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from accounts.models import Profile
from .forms import ProductForm
from .models import Category, Product, ProductImage


def home(request):
    categories = Category.objects.order_by('category_name')[:6]
    products = Product.objects.filter(is_active=True).order_by('-created_at')[:12]
    return render(request, 'product/home.html', {'categories': categories, 'products': products})


def product_list(request, category_slug=None):
    category = None
    products = Product.objects.filter(is_active=True).order_by('-created_at')
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)
    query = request.GET.get('q')
    if query:
        products = products.filter(product_name__icontains=query)
    return render(request, 'product/product_list.html', {
        'category': category,
        'products': products,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    return render(request, 'product/product_detail.html', {'product': product})


@login_required
def vendor_products(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if not profile.is_vendor_active:
        if profile.is_vendor():
            messages.error(request, 'Your vendor account is pending admin approval.')
        else:
            messages.error(request, 'Vendor access required.')
        return redirect('accounts:profile')
    products = request.user.products.order_by('-created_at')
    return render(request, 'product/vendor_products.html', {'products': products})


@login_required
def vendor_product_add(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if not profile.is_vendor_active:
        if profile.is_vendor():
            messages.error(request, 'Your vendor account is pending admin approval.')
        else:
            messages.error(request, 'Vendor access required.')
        return redirect('accounts:profile')
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.vendor = request.user
            product.save()
            
            # Handle single image upload
            if 'product_image' in request.FILES:
                image = request.FILES['product_image']
                ProductImage.objects.create(product=product, image=image)
            
            messages.success(request, 'Product added successfully.')
            return redirect('product:vendor_products')
    else:
        form = ProductForm()
    return render(request, 'product/vendor_product_form.html', {'form': form})


@login_required
def vendor_product_edit(request, product_id):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if not profile.is_vendor_active:
        if profile.is_vendor():
            messages.error(request, 'Your vendor account is pending admin approval.')
        else:
            messages.error(request, 'Vendor access required.')
        return redirect('accounts:profile')

    product = get_object_or_404(Product, id=product_id, vendor=request.user)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save()
            if 'product_image' in request.FILES:
                image = request.FILES['product_image']
                ProductImage.objects.create(product=product, image=image)
            messages.success(request, 'Product updated successfully.')
            return redirect('product:vendor_products')
    else:
        form = ProductForm(instance=product)
    return render(request, 'product/vendor_product_form.html', {'form': form, 'product': product, 'is_edit': True})


@login_required
def vendor_product_delete(request, product_id):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if not profile.is_vendor_active:
        if profile.is_vendor():
            messages.error(request, 'Your vendor account is pending admin approval.')
        else:
            messages.error(request, 'Vendor access required.')
        return redirect('accounts:profile')

    product = get_object_or_404(Product, id=product_id, vendor=request.user)
    product_name = product.product_name
    product.delete()
    messages.success(request, f'Product "{product_name}" deleted successfully.')
    return redirect('product:vendor_products')
