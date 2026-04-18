from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from cart.views import get_or_create_cart
from .forms import CheckoutForm
from .models import Order, OrderItem


@login_required
def checkout(request):
    cart = get_or_create_cart(request)
    if cart.items.count() == 0:
        messages.warning(request, 'Your cart is empty. Add products before checking out.')
        return redirect('cart:detail')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(
                user=request.user,
                ordered=True,
                status='processing',
                shipping_name=form.cleaned_data['shipping_name'],
                shipping_address=form.cleaned_data['shipping_address'],
                shipping_city=form.cleaned_data['shipping_city'],
                shipping_zip=form.cleaned_data['shipping_zip'],
                shipping_country=form.cleaned_data['shipping_country'],
                total_paid=cart.total,
            )
            for item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price,
                )
            cart.ordered = True
            cart.save()
            messages.success(request, 'Order placed successfully. Thank you for shopping!')
            return redirect('home')
    else:
        form = CheckoutForm()

    return render(request, 'order/checkout.html', {'cart': cart, 'form': form})


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'order/order_history.html', {'orders': orders})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'order/order_detail.html', {'order': order})


@login_required
def order_tracking(request, order_id):
    """Detailed order tracking page"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    status_history = order.status_history.all()
    return render(request, 'order/order_tracking.html', {
        'order': order,
        'status_history': status_history
    })
