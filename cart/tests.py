from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from products.models import Category, Product
from .models import Cart, CartItem

class CartTests(TestCase):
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
        self.cart = Cart.objects.create(user=self.user)
    
    def test_cart_creation(self):
        self.assertEqual(self.cart.user.username, 'testuser')
    
    def test_cart_add_view(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(
            reverse('cart:cart_add', args=[self.product.id]),
            {'quantity': 1}
        )
        self.assertEqual(response.status_code, 302)