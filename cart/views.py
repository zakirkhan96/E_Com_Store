from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from product.models import Product
from .models import Cart, CartItem


def _get_session_key(request):
    if request.session.session_key:
        return request.session.session_key
    request.session.create()
    return request.session.session_key


def get_or_create_cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user, ordered=False)
        return cart

    session_key = _get_session_key(request)
    cart, _ = Cart.objects.get_or_create(session_key=session_key, ordered=False)
    return cart


def cart_detail(request):
    cart = get_or_create_cart(request)
    return render(request, 'cart/cart_detail.html', {'cart': cart})


def add_to_cart(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    cart = get_or_create_cart(request)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        item.quantity += 1
        item.save()
    messages.success(request, f'Added {product.product_name} to your cart.')
    return redirect('cart:detail')


def remove_from_cart(request, slug):
    cart = get_or_create_cart(request)
    item = cart.items.filter(product__slug=slug).first()
    if item:
        item.delete()
        messages.success(request, 'Item removed from cart.')
    return redirect('cart:detail')


def update_cart_item(request, slug):
    cart = get_or_create_cart(request)
    item = get_object_or_404(CartItem, cart=cart, product__slug=slug)
    quantity = request.POST.get('quantity', '1')
    try:
        quantity = int(quantity)
    except ValueError:
        quantity = 1
    if quantity < 1:
        item.delete()
        messages.info(request, 'Item removed from cart.')
    else:
        item.quantity = quantity
        item.save()
        messages.success(request, 'Cart updated.')
    return redirect('cart:detail')
