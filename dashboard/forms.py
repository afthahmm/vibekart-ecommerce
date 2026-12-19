from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from product.models import Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'title', 'price', 'description', 'image',
            'small_image1', 'small_image2', 'small_image3', 'priority',
        ]
        labels = {
            'image': 'Main image',
            'small_image1': 'Extra image 1',
            'small_image2': 'Extra image 2',
            'small_image3': 'Extra image 3',
            'priority': 'Priority',
        }
        help_texts = {
            'priority': 'Higher numbers appear first (featured products use the highest priority).',
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
            'price': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
        }

    def clean_price(self):
        price = self.cleaned_data['price']
        if price < 0:
            raise ValidationError("Price can't be negative.")
        return price


class UserCreateForm(forms.Form):
    username = forms.CharField(max_length=150)
    email = forms.EmailField(required=False)
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)
    phone = forms.CharField(max_length=20, required=False)
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False)
    is_staff = forms.BooleanField(
        required=False,
        label='Staff member',
        help_text='Staff can log in to this dashboard and add or remove products and users.',
    )

    def __init__(self, *args, can_create_staff=False, **kwargs):
        super().__init__(*args, **kwargs)
        if not can_create_staff:
            del self.fields['is_staff']

    def clean_username(self):
        username = self.cleaned_data['username'].strip()
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError("A user with this username already exists.")
        return username

    def clean(self):
        cleaned = super().clean()
        password = cleaned.get('password')
        confirm = cleaned.get('confirm_password')
        if password and confirm and password != confirm:
            self.add_error('confirm_password', "Passwords don't match.")
        elif password:
            stub = User(username=cleaned.get('username', ''), email=cleaned.get('email', ''))
            try:
                validate_password(password, stub)
            except ValidationError as exc:
                self.add_error('password', exc)
        return cleaned
