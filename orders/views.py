from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.views.decorators.http import require_POST
from django.core.exceptions import ValidationError
from cart.models import Cart, CartItem
from .models import Order, OrderItem
from .forms import OrderCreateForm

@login_required
@transaction.atomic
def order_create(request):
    cart = Cart.objects.get(user=request.user)
    
    if not cart.items.exists():
        messages.warning(request, 'Ваша корзина пуста.')
        return redirect('cart:cart_detail')
    
    
    for item in cart.items.all():
        if item.quantity > item.product.stock:
            messages.error(request, f'Недостаточно товара "{item.product.name}" на складе. Доступно: {item.product.stock} шт.')
            return redirect('cart:cart_detail')
    
    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            try:
                
                order = form.save(commit=False)
                order.user = request.user
                
                
                order.full_clean()
                
                
                order.save()
                
                
                for item in cart.items.all():
                    order_item = OrderItem(
                        order=order,
                        product=item.product,
                        price=item.product.price,
                        quantity=item.quantity
                    )
                    
                    
                    order_item.full_clean()
                    order_item.save()
                    
                    
                    product = item.product
                    product.stock -= item.quantity
                    
                    
                    product.full_clean()
                    product.save()
                
                
                cart.items.all().delete()
                
                messages.success(request, f'Заказ #{order.id} успешно создан!')
                return redirect('orders:order_detail', order_id=order.id)
            
            except ValidationError as e:
                for field, errors in e.message_dict.items():
                    for error in errors:
                        if field == '__all__':
                            messages.error(request, error)
                        else:
                            field_name = getattr(OrderCreateForm.base_fields.get(field), 'label', field)
                            messages.error(request, f'{field_name}: {error}')
                
                
                return render(request, 'orders/order_create.html', {
                    'cart': cart,
                    'form': form
                })
        else:
            # Показываем ошибку, если форма не прошла валидацию
            for field, errors in form.errors.items():
                for error in errors:
                    field_name = form.fields[field].label if field in form.fields else field
                    messages.error(request, f'{field_name}: {error}')
                
    else:
        # Предзаполняем форму данными пользователя, если они есть
        initial_data = {}
        if request.user.first_name and request.user.last_name:
            initial_data['first_name'] = request.user.first_name
            initial_data['last_name'] = request.user.last_name
        if request.user.email:
            initial_data['email'] = request.user.email
            
        form = OrderCreateForm(initial=initial_data)
    
    return render(request, 'orders/order_create.html', {
        'cart': cart,
        'form': form
    })

@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})

@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'orders/order_list.html', {'orders': orders})

@login_required
@require_POST
def process_payment(request, order_id):
    try:
        order = Order.objects.get(id=order_id, user=request.user)
    except Order.DoesNotExist:
        messages.error(request, 'Заказ не найден.')
        return redirect('orders:order_list')
    
    if order.status == 'cancelled':
        messages.error(request, 'Нельзя оплатить отмененный заказ.')
    elif order.paid:
        messages.warning(request, 'Этот заказ уже оплачен.')
    else:
        order.paid = True
        order.save()
        messages.success(request, f'Заказ #{order.id} успешно оплачен!')
    
    return redirect('orders:order_detail', order_id=order.id)

@login_required
@require_POST
@transaction.atomic
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    if order.status == 'cancelled':
        messages.warning(request, 'Этот заказ уже отменен.')
    else:
        for item in order.items.all():
            product = item.product
            product.stock += item.quantity
            product.save()
        
        order.status = 'cancelled'
        order.save()
        
        messages.success(request, f'Заказ #{order.id} отменен. Товары возвращены на склад.')
    
    return redirect('orders:order_detail', order_id=order.id)