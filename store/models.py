from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.models import User
from django.db.models import Sum
from django.utils import timezone
import uuid 

class Supplier(models.Model):
    """
    Supplier Management: Tracks book suppliers.
    """
    name = models.CharField(max_length=100)
    contact_person = models.CharField(max_length=100, blank=True)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Suppliers"


class Customer(models.Model):
    """
    Customer Management: Stores customer details for engagement and loyalty.
    Links to Django User for authentication if needed.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True, related_name='customer_profile')
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    address = models.TextField(blank=True)
    loyalty_points = models.PositiveIntegerField(default=0, help_text="Points earned from purchases (e.g., 10% of total)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def add_points(self, points):
        """
        Method to add loyalty points after a sale.
        """
        self.loyalty_points += points
        self.save()
        # Optional: Send notification email
        send_mail(
            'Loyalty Points Update - YAYA Bookstore',
            f'You earned {points} points! Total: {self.loyalty_points}',
            settings.DEFAULT_FROM_EMAIL,
            [self.email],
            fail_silently=True,
        )

    class Meta:
        verbose_name_plural = "Customers"


class Book(models.Model):
    """
    Inventory Management: Core book entity with stock tracking.
    """
    GENRE_CHOICES = [
        ('novel', 'Novel'),
        ('self_help', 'Self-Help'),
        ('academic', 'Academic'),
        ('other', 'Other'),
    ]

    isbn = models.CharField(max_length=13, unique=True, primary_key=True, help_text="ISBN-13 format")
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    genre = models.CharField(max_length=20, choices=GENRE_CHOICES, default='other')
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        validators=[MinValueValidator(0.01)], 
        help_text="Price in KES"
    )
    stock_quantity = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0)])
    supplier = models.ForeignKey(
        Supplier, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='books_supplied'
    )
    image = models.ImageField(upload_to='books/', blank=True, null=True, help_text="Book cover image")
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} by {self.author} (ISBN: {self.isbn})"

    @property
    def is_low_stock(self):
        """
        Property to check low stock (threshold from proposal: <5).
        """
        return self.stock_quantity < 5

    def update_stock(self, quantity_change):
        """
        Method to adjust stock (e.g., + for restock, - for sale).
        Triggers alert if low.
        """
        self.stock_quantity += quantity_change
        if quantity_change < 0:  # Sale
            self.stock_quantity = max(0, self.stock_quantity)  # Prevent negative
        self.save()
        if self.is_low_stock:
            # Create alert (see InventoryAlert model)
            InventoryAlert.objects.get_or_create(book=self)
            # Optional: Send email to manager
            send_mail(
                'Low Stock Alert - YAYA Bookstore',
                f'Book "{self.title}" is low on stock: {self.stock_quantity} left. Restock needed.',
                settings.DEFAULT_FROM_EMAIL,
                ['manager@yayabookstore.com'],  # Replace with actual manager email
                fail_silently=True,
            )

    class Meta:
        verbose_name_plural = "Books"
        ordering = ['title']


class InventoryAlert(models.Model):
    """
    Inventory Management: Logs low-stock alerts for reporting.
    """
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='alerts')
    alert_date = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False, help_text="Marked resolved after restock")
    message = models.TextField(default="Low stock alert: Restock needed.", blank=True)

    def __str__(self):
        return f"Alert for {self.book.title} on {self.alert_date}"

    class Meta:
        verbose_name_plural = "Inventory Alerts"
        ordering = ['-alert_date']


class Sale(models.Model):
    """
    Sales Management: Tracks sales transactions.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    customer = models.ForeignKey(
        Customer, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='sales'
    )
    sale_date = models.DateTimeField(auto_now_add=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    receipt_number = models.CharField(
        max_length=50, 
        unique=True, 
        blank=True, 
        help_text="Auto-generated if empty"
    )
    notes = models.TextField(blank=True, help_text="E.g., cash payment, M-Pesa ref")

    def save(self, *args, **kwargs):
        if not self.receipt_number:
            self.receipt_number = f"YAYA-{uuid.uuid4().hex[:8].upper()}"  # e.g., YAYA-ABC123DE
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Sale #{self.id} - {self.receipt_number} ({self.status})"

    @property
    def item_count(self):
        return self.items.count()

    def calculate_total(self):
        """
        Recalculate total from items (call after adding items).
        """
        total = self.items.aggregate(total=Sum('subtotal'))['total'] or 0
        self.total_amount = total
        self.save()
        return total

    class Meta:
        verbose_name_plural = "Sales"
        ordering = ['-sale_date']


class SaleItem(models.Model):
    """
    Sales Management: Junction table for books in a sale (M:M).
    """
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='items')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='sale_items')
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    price_per_unit = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        help_text="Price at time of sale (snapshot)"
    )

    def __str__(self):
        return f"{self.quantity}x {self.book.title} in Sale #{self.sale.id}"

    @property
    def subtotal(self):
        """
        Property for line total.
        """
        return self.quantity * self.price_per_unit

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update book stock after save
        self.book.update_stock(-self.quantity)
        # Add loyalty points to customer (10% of subtotal, per proposal)
        if self.sale.customer:
            points = int(self.subtotal * 0.1)
            self.sale.customer.add_points(points)
        # Recalculate sale total
        self.sale.calculate_total()
        # Optional: Send confirmation email
        if self.sale.status == 'completed':
            send_mail(
                'Purchase Confirmation - YAYA Bookstore',
                f'Thank you for your purchase! Receipt: {self.sale.receipt_number}. Total: KES {self.sale.total_amount}.',
                settings.DEFAULT_FROM_EMAIL,
                [self.sale.customer.email] if self.sale.customer else [],
                fail_silently=True,
            )

    class Meta:
        verbose_name_plural = "Sale Items"
        unique_together = ['sale', 'book']  # Prevent duplicate books in one sale
