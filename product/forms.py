from django import forms
from .models import Product, ProductImage


class ProductForm(forms.ModelForm):
    product_image = forms.ImageField(
        required=False,
        label='Product Image'
    )

    class Meta:
        model = Product
        fields = ['product_name', 'category', 'price', 'stock', 'product_description', 'slug']
        widgets = {
            'product_description': forms.Textarea(attrs={'rows': 4}),
        }


class ProductImageForm(forms.ModelForm):
    class Meta:
        model = ProductImage
        fields = ['image']
