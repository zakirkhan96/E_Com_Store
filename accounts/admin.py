from django.contrib import admin
from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'account_type', 'is_email_verified', 'created_at')
    list_filter = ('account_type', 'is_email_verified')
    search_fields = ('user__username', 'user__email', 'store_name')
