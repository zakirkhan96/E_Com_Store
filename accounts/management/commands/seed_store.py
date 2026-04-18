from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from product.models import Category, Product
from accounts.models import Profile


class Command(BaseCommand):
    help = 'Seed the store with sample vendors, customers, categories, and products.'

    def handle(self, *args, **options):
        self.stdout.write('Seeding store data...')

        vendor, created = User.objects.get_or_create(
            username='vendor1',
            defaults={'email': 'vendor1@example.com'}
        )
        if created:
            vendor.set_password('vendorpass')
            vendor.save()
        vendor_profile, _ = Profile.objects.get_or_create(user=vendor)
        vendor_profile.account_type = Profile.VENDOR
        vendor_profile.store_name = 'Vendor One Store'
        vendor_profile.store_description = 'A curated collection of electronics and home goods.'
        vendor_profile.save()

        customer, created = User.objects.get_or_create(
            username='customer1',
            defaults={'email': 'customer1@example.com'}
        )
        if created:
            customer.set_password('customerpass')
            customer.save()
        customer_profile, _ = Profile.objects.get_or_create(user=customer)
        customer_profile.account_type = Profile.CUSTOMER
        customer_profile.save()

        categories = [
            ('Electronics', 'electronics'),
            ('Fashion', 'fashion'),
            ('Home & Living', 'home-living'),
            ('Beauty', 'beauty'),
            ('Sports', 'sports'),
        ]

        category_objects = {}
        for name, slug in categories:
            cat, _ = Category.objects.get_or_create(category_name=name, slug=slug)
            category_objects[name] = cat

        products = [
            {
                'name': 'Wireless Headphones',
                'category': category_objects['Electronics'],
                'price': '89.99',
                'stock': 45,
                'description': 'Noise-cancelling headphones with premium sound and up to 24 hours battery life.',
                'slug': 'wireless-headphones',
            },
            {
                'name': 'Slim Fit Denim Jacket',
                'category': category_objects['Fashion'],
                'price': '59.99',
                'stock': 30,
                'description': 'A modern denim jacket with a comfortable stretch fit.',
                'slug': 'slim-fit-denim-jacket',
            },
            {
                'name': 'Bamboo Cutting Board Set',
                'category': category_objects['Home & Living'],
                'price': '29.99',
                'stock': 25,
                'description': 'Durable bamboo cutting boards for everyday kitchen use.',
                'slug': 'bamboo-cutting-board-set',
            },
            {
                'name': 'Vitamin C Serum',
                'category': category_objects['Beauty'],
                'price': '24.99',
                'stock': 40,
                'description': 'Brightening serum formulated for glowing and hydrated skin.',
                'slug': 'vitamin-c-serum',
            },
            {
                'name': 'Yoga Mat with Carry Strap',
                'category': category_objects['Sports'],
                'price': '34.99',
                'stock': 50,
                'description': 'Eco-friendly yoga mat with non-slip grip and convenient carry strap.',
                'slug': 'yoga-mat-carry-strap',
            },
        ]

        for product_data in products:
            product, _ = Product.objects.get_or_create(
                slug=product_data['slug'],
                defaults={
                    'product_name': product_data['name'],
                    'category': product_data['category'],
                    'vendor': vendor,
                    'price': product_data['price'],
                    'stock': product_data['stock'],
                    'product_description': product_data['description'],
                    'is_active': True,
                },
            )
            if not product.vendor:
                product.vendor = vendor
                product.save()

        self.stdout.write(self.style.SUCCESS('Store seeded successfully.'))
