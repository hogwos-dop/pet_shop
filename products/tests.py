from django.test import TestCase
from django.urls import reverse
from .models import Category, Product

class ProductsTests(TestCase):
    def setUp(self):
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
    
    def test_category_creation(self):
        self.assertEqual(self.category.name, "Тестовая категория")
        self.assertEqual(self.category.slug, "test-category")
    
    def test_product_creation(self):
        self.assertEqual(self.product.name, "Тестовый товар")
        self.assertEqual(self.product.price, 100.00)
    
    def test_product_list_view(self):
        response = self.client.get(reverse('products:product_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Тестовый товар")
    
    def test_product_detail_view(self):
        response = self.client.get(reverse('products:product_detail', args=[self.product.id, self.product.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Тестовый товар")