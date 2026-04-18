from django.db import models
from django.contrib.auth.models import User
from base.models import BaseModel
from product.models import Product


class Cart(BaseModel):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='carts'
    )
    session_key = models.CharField(max_length=100, blank=True, null=True)
    ordered = models.BooleanField(default=False)

    def __str__(self):
        return f"Cart({self.pk}) for {self.user or self.session_key or 'guest'}"

    @property
    def total(self):
        return sum(item.total_price for item in self.items.all())


class CartItem(BaseModel):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} x {self.product.product_name}"

    @property
    def total_price(self):
        return self.product.price * self.quantity
