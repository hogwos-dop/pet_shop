from django.contrib import admin
from django.db import transaction
from .models import Order, OrderItem
from products.models import Product

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ['product']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'first_name', 'last_name', 'email', 
                    'status', 'paid', 'created_at', 'updated_at']
    list_filter = ['paid', 'created_at', 'updated_at', 'status']
    inlines = [OrderItemInline]
    actions = ['cancel_orders']
    
    def save_model(self, request, obj, form, change):
        # Если статус меняется на "отменен", возвращаем товары на склад
        if change and 'status' in form.changed_data and obj.status == 'cancelled':
            with transaction.atomic():
                for item in obj.items.all():
                    product = item.product
                    product.stock += item.quantity
                    product.save()
        
        super().save_model(request, obj, form, change)
    
    @transaction.atomic
    def cancel_orders(self, request, queryset):
        for order in queryset:
            if order.status != 'cancelled':
                # Возвращаем товары на склад
                for item in order.items.all():
                    product = item.product
                    product.stock += item.quantity
                    product.save()
                
                # Меняем статус заказа
                order.status = 'cancelled'
                order.save()
        
        self.message_user(request, f"{queryset.count()} заказов отменено и товары возвращены на склад.")
    
    cancel_orders.short_description = "Отменить выбранные заказы и вернуть товары на склад"