import json
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.db.models import Sum, F, DecimalField, Q
from django.utils import timezone

from .forms import ProfileForm, UserRegistrationForm
from .models import Profile
from order.models import OrderItem
from product.models import Product


def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data['email']
            user.save()
            account_type = form.cleaned_data['account_type']
            store_name = form.cleaned_data.get('store_name')
            store_description = form.cleaned_data.get('store_description')
            profile = getattr(user, 'profile', None)
            if profile is None:
                profile = Profile.objects.create(
                    user=user,
                    account_type=account_type,
                    store_name=store_name,
                    store_description=store_description,
                )
            else:
                profile.account_type = account_type
                profile.store_name = store_name
                profile.store_description = store_description
                profile.save()
            login(request, user)
            messages.success(request, 'Your account has been created successfully.')
            return redirect('accounts:profile')
    else:
        form = UserRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    products = None
    if profile.is_vendor():
        products = request.user.products.all()
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('accounts:profile')
    else:
        form = ProfileForm(instance=profile)

    vendor_pending = profile.is_vendor() and not profile.is_vendor_active

    return render(request, 'accounts/profile.html', {
        'form': form,
        'profile': profile,
        'products': products,
        'vendor_pending': vendor_pending,
    })


@login_required
def vendor_dashboard(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if not profile.is_vendor_active:
        if profile.is_vendor():
            messages.error(request, 'Your vendor account is pending admin approval.')
        else:
            messages.error(request, 'Vendor access required.')
        return redirect('accounts:profile')

    products = request.user.products.order_by('-created_at')
    sales_items = OrderItem.objects.filter(
        product__vendor=request.user,
        order__status__in=['completed', 'shipped']
    )
    total_products = products.count()
    total_sold = sales_items.aggregate(total_quantity=Sum('quantity'))['total_quantity'] or 0
    total_sales = sales_items.aggregate(
        total_revenue=Sum(
            F('price') * F('quantity'), output_field=DecimalField(max_digits=12, decimal_places=2)
        )
    )['total_revenue'] or 0

    daily_sales = {}
    for i in range(7):
        date = timezone.now() - timedelta(days=6-i)
        date_str = date.strftime('%m-%d')
        day_total = sales_items.filter(order__created_at__date=date.date()).aggregate(
            total=Sum(F('price') * F('quantity'), output_field=DecimalField(max_digits=12, decimal_places=2))
        )['total'] or 0
        daily_sales[date_str] = float(day_total)

    top_products = products.annotate(
        sold=Sum(
            'orderitem__quantity',
            filter=Q(orderitem__order__status__in=['completed', 'shipped'])
        )
    ).order_by('-sold')[:5]

    context = {
        'products': products,
        'total_products': total_products,
        'total_sold': total_sold,
        'total_sales': total_sales,
        'daily_sales': json.dumps(daily_sales),
        'top_products': top_products,
    }
    return render(request, 'accounts/vendor_dashboard.html', context)


def user_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')
