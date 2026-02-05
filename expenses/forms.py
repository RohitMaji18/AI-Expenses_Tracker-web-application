# expenses/forms.py
from django import forms
from django.contrib.auth.models import User
from .models import Transaction, Profile
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.forms import AuthenticationForm # Ye import zaroori hai

class UserLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Har field mein bootstrap class aur placeholder add kar rahe hain
        for field in self.fields:
            self.fields[field].widget.attrs.update({
                'class': 'form-control',
                'placeholder': ' ' # Floating label ke liye zaroori hai
            })

class UserRegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email'] # Email bhi add kar diya, professional lagta hai
        help_texts = {
            'username': '',  # Username ke niche wala text hata diya
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Har field se help text hatao aur Bootstrap class lagao
        for field in self.fields:
            self.fields[field].help_text = None  # Password rules gayab
            self.fields[field].widget.attrs.update({'class': 'form-control', 'placeholder': ' '})


# 1. User Update Form (Fixed)
class UserUpdateForm(forms.ModelForm):
    # Ye 'required=False' add karna zaroori hai
    email = forms.EmailField(required=False, disabled=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}),
        }

# 2. Profile Form (Ye sahi hai, isse mat chhedna)
class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['image']
        widgets = {
             'image': forms.FileInput(attrs={'class': 'form-control'})
        }

# 3. Transaction Form (Ye bhi sahi hai)
class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ['title', 'amount', 'transaction_type', 'category', 'date', 'description']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control'}),
            'transaction_type': forms.Select(attrs={'class': 'form-control'}),
            'category': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }