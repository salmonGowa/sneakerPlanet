from django import forms
from django.contrib.auth.forms import UserCreationForm
from userauths.models import User
from django.core.exceptions import ValidationError
from core.models import  Product, Sneaker, SneakerCleaningBooking, Prtcs



class UserRegisterForm(UserCreationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={"placeholder": "Username"}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={"placeholder": "Email"}))
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={"placeholder": "Password"}))
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={"placeholder": "Confirm password"}))
   
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']  

    # Custom email validation
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email.endswith('@umb.edu'):
            raise ValidationError('Only umb.edu email addresses are allowed for registration.')
        return email


class SneakerCleaningForm(forms.ModelForm):
    class Meta:
        model = SneakerCleaningBooking
        fields = ['cleaning_date', 'service']

        widgets = {
            'cleaning_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            #'additional_notes': forms.Textarea(attrs={'rows': 4}),
            'service': forms.Select(attrs={'class': 'form-control'}),  # Add service as a dropdown
        }

        labels = {
            'cleaning_date': 'Preferred Cleaning Date',
            #'additional_notes': 'Additional Notes (Optional)',
            'service': 'Select Cleaning Service',
        }

        

class SneakerForm(forms.ModelForm):
    class Meta:
        model = Sneaker
        fields = ['name', 'brand', 'size', 'condition', 'price', 'description', 'image']
        
        






class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['title', 'description', 'price', 'image', 'category']

        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'price': forms.NumberInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }
