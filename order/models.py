from django.db import models
from django.contrib.auth.models import User
from base.models import BaseModel
from product.models import Product
from django.db.models.signals import post_save
from django.dispatch import receiver


class Order(BaseModel):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    ordered = models.BooleanField(default=False)
    shipping_name = models.CharField(max_length=150)
    shipping_address = models.CharField(max_length=255)
    shipping_city = models.CharField(max_length=100)
    shipping_zip = models.CharField(max_length=20)
    shipping_country = models.CharField(max_length=100)
    total_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tracking_number = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"Order {self.pk} by {self.user.username}"
    
    def get_status_display_color(self):
        colors = {
            'pending': 'yellow',
            'processing': 'blue',
            'shipped': 'purple',
            'completed': 'green',
            'cancelled': 'red',
        }
        return colors.get(self.status, 'gray')


class OrderItem(BaseModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.product.product_name}"

    @property
    def total_price(self):
        return self.price * self.quantity


class OrderStatusHistory(BaseModel):
    """Tracks status changes for an order"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_history')
    status = models.CharField(max_length=20, choices=Order.STATUS_CHOICES)
    note = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Order status histories'
    
    def __str__(self):
        return f"{self.order.id} - {self.status}"


@receiver(post_save, sender=Order)
def create_order_status_history(sender, instance, created, **kwargs):
    """Automatically create status history entry when order is created or status changes"""
    if created:
        OrderStatusHistory.objects.create(
            order=instance,
            status=instance.status,
            note='Order created'
        )
    else:
        # Check if status changed by checking the last history entry
        last_history = instance.status_history.first()
        if last_history and last_history.status != instance.status:
            OrderStatusHistory.objects.create(
                order=instance,
                status=instance.status,
                note='Status updated'
            )
