from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from products.models import Product
from .models import Cart, CartItem
from .utils import clear_messages

@login_required
def cart_detail(request):
    clear_messages(request)
    cart, created = Cart.objects.get_or_create(user=request.user)
    return render(request, 'cart/detail.html', {'cart': cart})

@login_required
@require_POST
def cart_add(request, product_id):
    cart, created = Cart.objects.get_or_create(user=request.user)
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.POST.get('quantity', 1))
    
    # Проверяем, есть ли достаточно товара на складе
    if quantity > product.stock:
        messages.error(request, f'Недостаточно товара "{product.name}" на складе.')
        return redirect('products:product_detail', pk=product.id, slug=product.slug)
    
    # Проверяем, есть ли уже такой товар в корзине
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': quantity}
    )
    
    if not created:
        # Проверяем, не превысит ли новое количество доступный запас
        if cart_item.quantity + quantity > product.stock:
            messages.error(request, f'Недостаточно товара "{product.name}" на складе.')
            return redirect('products:product_detail', pk=product.id, slug=product.slug)
        
        cart_item.quantity += quantity
        cart_item.save()
        messages.success(request, f'Количество товара "{product.name}" обновлено в корзине.')
    else:
        messages.success(request, f'Товар "{product.name}" добавлен в корзину.')
    
    return redirect('cart:cart_detail')

@login_required
def cart_remove(request, product_id):
    cart = get_object_or_404(Cart, user=request.user)
    product = get_object_or_404(Product, id=product_id)
    cart_item = get_object_or_404(CartItem, cart=cart, product=product)
    cart_item.delete()
    messages.success(request, f'Товар "{product.name}" удален из корзины.')
    return redirect('cart:cart_detail')

@login_required
@require_POST
def cart_update(request, product_id):
    cart = get_object_or_404(Cart, user=request.user)
    product = get_object_or_404(Product, id=product_id)
    cart_item = get_object_or_404(CartItem, cart=cart, product=product)
    
    quantity = int(request.POST.get('quantity', 1))
    
    if quantity > product.stock:
        messages.error(request, f'Недостаточно товара "{product.name}" на складе.')
    elif quantity <= 0:
        cart_item.delete()
        messages.success(request, f'Товар "{product.name}" удален из корзины.')
    else:
        cart_item.quantity = quantity
        cart_item.save()
        messages.success(request, f'Количество товара "{product.name}" обновлено.')
    
    return redirect('cart:cart_detail')