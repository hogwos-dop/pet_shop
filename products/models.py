from django.db import models
from django.urls import reverse
from django.core.exceptions import ValidationError
import os

class Category(models.Model):
    name = models.CharField(max_length=100, db_index=True)
    slug = models.SlugField(max_length=100, unique=True)
    
    class Meta:
        ordering = ('name',)
        verbose_name = 'category'
        verbose_name_plural = 'categories'
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('products:product_list_by_category', args=[self.slug])
    
    def clean(self):
        # Валидация названия категории
        if not self.name.strip():
            raise ValidationError({'name': 'Название категории не может быть пустым'})
        
        # Валидация slug
        if not self.slug.strip():
            raise ValidationError({'slug': 'Slug не может быть пустым'})
        
        # Проверка уникальности slug (кроме текущей категории)
        if Category.objects.filter(slug=self.slug).exclude(id=self.id).exists():
            raise ValidationError({'slug': 'Категория с таким slug уже существует'})

class Product(models.Model):
    category = models.ForeignKey(Category, related_name='products', on_delete=models.CASCADE)
    name = models.CharField(max_length=100, db_index=True)
    slug = models.SlugField(max_length=100, db_index=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    available = models.BooleanField(default=True)
    stock = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    image = models.ImageField(upload_to='products/%Y/%m/%d', blank=True)
    
    class Meta:
        ordering = ('name',)
        index_together = (('id', 'slug'),)
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('products:product_detail', args=[self.id, self.slug])
    
    def clean(self):
        # Валидация названия товара
        if not self.name.strip():
            raise ValidationError({'name': 'Название товара не может быть пустым'})
        
        # Валидация цены
        if self.price <= 0:
            raise ValidationError({'price': 'Цена должна быть положительным числом'})
        
        # Валидация количества на складе
        if self.stock < 0:
            raise ValidationError({'stock': 'Количество на складе не может быть отрицательным'})
        
        # Валидация slug
        if not self.slug.strip():
            raise ValidationError({'slug': 'Slug не может быть пустым'})
        
        # Проверка уникальности slug (кроме текущего товара)
        if Product.objects.filter(slug=self.slug).exclude(id=self.id).exists():
            raise ValidationError({'slug': 'Товар с таким slug уже существует'})
    
    def save(self, *args, **kwargs):
        # Вызываем полную валидацию перед сохранением
        self.full_clean()
        super().save(*args, **kwargs)