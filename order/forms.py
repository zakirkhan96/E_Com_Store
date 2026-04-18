from django import forms


class CheckoutForm(forms.Form):
    shipping_name = forms.CharField(max_length=150, label='Full Name')
    shipping_address = forms.CharField(max_length=255, label='Address')
    shipping_city = forms.CharField(max_length=100, label='City')
    shipping_zip = forms.CharField(max_length=20, label='Postal Code')
    shipping_country = forms.CharField(max_length=100, label='Country')
