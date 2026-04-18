from django.db import models
from django.contrib.auth.models import User
from base.models import BaseModel


class Profile(BaseModel):
    CUSTOMER = 'customer'
    VENDOR = 'vendor'
    ACCOUNT_TYPES = [
        (CUSTOMER, 'Customer'),
        (VENDOR, 'Vendor'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    account_type = models.CharField(max_length=20, choices=ACCOUNT_TYPES, default=CUSTOMER)
    vendor_approved = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False)
    email_token = models.CharField(max_length=100, null=True, blank=True)
    profile_image = models.ImageField(upload_to='profiles', null=True, blank=True)
    store_name = models.CharField(max_length=120, null=True, blank=True)
    store_description = models.TextField(null=True, blank=True)

    def is_vendor(self):
        return self.account_type == self.VENDOR

    @property
    def is_vendor_active(self):
        return self.account_type == self.VENDOR and self.vendor_approved

    def is_customer(self):
        return self.account_type == self.CUSTOMER

    def __str__(self):
        return self.user.username
    