from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from products.models import Category, Product
from .models import Order, OrderItem

class OrdersTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.category = Category.objects.create(
            name="Тестовая категория",
            slug="test-category"
        )
        self.product = Product.objects.create(
            category=self.category,
            name="Тестовый товар",
            slug="test-product",
            description="Тестовое описание",
            price=100.00,
            stock=10,
            available=True
        )
    
    def test_order_creation(self):
        order = Order.objects.create(
            user=self.user,
            first_name="Тест",
            last_name="Тестов",
            email="test@example.com",
            address="Тестовый адрес",
            postal_code="123456",
            city="Тестовый город",
            status='pending',
            paid=False
        )
        self.assertEqual(order.user.username, 'testuser')
        self.assertEqual(order.first_name, "Тест")