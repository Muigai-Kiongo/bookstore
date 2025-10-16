from django import forms
from django.contrib.auth.models import User
from .models import (
    Author, Genre, Supplier, Book, Customer, Staff,
    Sale, SaleItem, InventoryChange, Transaction, BookDonation, Feedback
)

class AuthorForm(forms.ModelForm):
    class Meta:
        model = Author
        fields = ['name', 'contact']
        labels = {
            'name': "Author Name",
            'contact': "Contact Information"
        }
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. J.K. Rowling'}),
            'contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone or Email'}),
        }

class GenreForm(forms.ModelForm):
    class Meta:
        model = Genre
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Fiction'}),
        }

class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ['name', 'contact', 'email']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Supplier Name'}),
            'contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone Number'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email Address'}),
        }

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author', 'genre', 'supplier', 'stock_quantity', 'price', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Book Title'}),
            'author': forms.Select(attrs={'class': 'form-select'}),
            'genre': forms.Select(attrs={'class': 'form-select'}),
            'supplier': forms.Select(attrs={'class': 'form-select'}),
            'stock_quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': 0.01}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Book Description'}),
        }
        labels = {
            'stock_quantity': 'Stock Quantity',
            'price': 'Price (KES)'
        }

    def clean_stock_quantity(self):
        qty = self.cleaned_data.get('stock_quantity')
        if qty is not None and qty < 0:
            raise forms.ValidationError("Stock quantity cannot be negative.")
        return qty

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is not None and price < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return price

class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['contact']
        widgets = {
            'contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone or Email'}),
        }

class StaffForm(forms.ModelForm):
    class Meta:
        model = Staff
        fields = ['user', 'role']
        widgets = {
            'user': forms.Select(attrs={'class': 'form-select'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
        }

class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ['customer', 'staff', 'total_amount', 'payment_status']
        widgets = {
            'customer': forms.Select(attrs={'class': 'form-select'}),
            'staff': forms.Select(attrs={'class': 'form-select'}),
            'total_amount': forms.NumberInput(attrs={'class': 'form-control', 'readonly': True}),
            'payment_status': forms.Select(attrs={'class': 'form-select'}),
        }

class SaleItemForm(forms.ModelForm):
    class Meta:
        model = SaleItem
        fields = ['sale', 'book', 'quantity', 'price']
        widgets = {
            'sale': forms.Select(attrs={'class': 'form-select'}),
            'book': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': 0.01}),
        }

class InventoryChangeForm(forms.ModelForm):
    class Meta:
        model = InventoryChange
        fields = ['book', 'change_type', 'quantity', 'staff', 'notes']
        widgets = {
            'book': forms.Select(attrs={'class': 'form-select'}),
            'change_type': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'staff': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Reason or comments'}),
        }

class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ['sale', 'payment_type', 'amount', 'status', 'ref_number']
        widgets = {
            'sale': forms.Select(attrs={'class': 'form-select'}),
            'payment_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. M-Pesa, Cash'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': 0.01}),
            'status': forms.TextInput(attrs={'class': 'form-control'}),
            'ref_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Reference Number'}),
        }

class BookDonationForm(forms.ModelForm):
    class Meta:
        model = BookDonation
        fields = ['customer', 'book', 'notes']
        widgets = {
            'customer': forms.Select(attrs={'class': 'form-select'}),
            'book': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Any details or comments'}),
        }

class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['customer', 'book', 'comment', 'rating']
        widgets = {
            'customer': forms.Select(attrs={'class': 'form-select'}),
            'book': forms.Select(attrs={'class': 'form-select'}),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Your feedback'}),
            'rating': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 5}),
        }
        labels = {
            'comment': 'Feedback Comment',
            'rating': 'Rating (1-5)'
        }

class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'})
    )
    password2 = forms.CharField(
        label='Repeat password',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Repeat Password'})
    )
    class Meta:
        model = User
        fields = ['username', 'email', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password2 = cleaned_data.get('password2')
        if password and password2 and password != password2:
            self.add_error('password2', "Passwords don't match")
        return cleaned_data