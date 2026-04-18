from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from base.models import BaseModel


class Category(BaseModel):
    category_name = models.CharField(max_length=100)
    category_image = models.ImageField(upload_to='categories', null=True, blank=True)
    slug = models.SlugField(unique=True, null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.category_name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.category_name


class Product(BaseModel):
    product_name = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    vendor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='products', null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    product_description = models.TextField()
    slug = models.SlugField(unique=True, null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.product_name)
        super().save(*args, **kwargs)

    def in_stock(self):
        return self.stock > 0

    def get_image_url(self):
        """Get the first image URL or generate a placeholder from API"""
        if self.product_images.exists():
            return self.product_images.first().image.url
        # Generate a placeholder image using LoremFlickr API
        # Using category and product name as search terms
        search_term = self.category.category_name.replace(' ', '+')
        return f'https://loremflickr.com/500/500?lock={self.id}&search={search_term}'

    def __str__(self):
        return self.product_name


class ProductImage(BaseModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='product_images')
    image = models.ImageField(upload_to='product')

    def __str__(self):
        return f"Image for {self.product.product_name}"

