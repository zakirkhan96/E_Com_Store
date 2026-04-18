from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    account_type = forms.ChoiceField(
        choices=Profile.ACCOUNT_TYPES,
        widget=forms.RadioSelect(attrs={
            'class': 'h-4 w-4 text-primary border-slate-300 focus:ring-primary focus:ring-2',
        }),
        initial=Profile.CUSTOMER,
        required=True,
    )
    store_name = forms.CharField(required=False, max_length=120)
    store_description = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 4}))

    class Meta:
        model = User
        fields = ['username', 'email', 'account_type', 'store_name', 'store_description', 'password1', 'password2']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Reorder fields to include account_type and vendor details
        self.fields = {
            'username': self.fields['username'],
            'email': self.fields['email'],
            'account_type': self.fields['account_type'],
            'store_name': self.fields['store_name'],
            'store_description': self.fields['store_description'],
            'password1': self.fields['password1'],
            'password2': self.fields['password2'],
        }


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['profile_image', 'store_name', 'store_description']
