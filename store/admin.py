from django.contrib import admin
from .models import (
    Author, Genre, Supplier, Book, Customer, Staff,
    Sale, SaleItem, InventoryChange, Transaction,
    BookDonation, Feedback, Notification, Wishlist
)

# Inlines
class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0
    readonly_fields = ('book', 'quantity', 'price')

class WishlistInline(admin.TabularInline):
    model = Wishlist
    extra = 0

class NotificationInline(admin.TabularInline):
    model = Notification
    extra = 0
    readonly_fields = ('message', 'created_at', 'read', 'url')

# ModelAdmins
@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact')
    search_fields = ('name',)

@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact', 'email')
    search_fields = ('name', 'contact', 'email')

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'genre', 'supplier', 'stock_quantity', 'price', 'added_date')
    list_filter = ('genre', 'author', 'supplier', 'added_date')
    search_fields = ('title', 'author__name', 'genre__name')
    ordering = ('-added_date',)
    readonly_fields = ('added_date',)
    actions = ['mark_out_of_stock', 'restock_selected']
    
    def mark_out_of_stock(self, request, queryset):
        updated = queryset.update(stock_quantity=0)
        self.message_user(request, f"{updated} book(s) marked as out of stock.")
    mark_out_of_stock.short_description = "Mark selected books as out of stock"

    def restock_selected(self, request, queryset):
        for book in queryset:
            book.stock_quantity += 10
            book.save()
        self.message_user(request, f"Restocked {queryset.count()} book(s) by 10 each.")
    restock_selected.short_description = "Restock selected books (+10)"

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('user', 'contact', 'loyalty_points')
    search_fields = ('user__username', 'contact')
    inlines = [WishlistInline, NotificationInline]

@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ('user', 'role')
    search_fields = ('user__username', 'role')
    list_filter = ('role',)

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'staff', 'sale_date', 'total_amount', 'payment_status')
    list_filter = ('sale_date', 'payment_status', 'staff')
    search_fields = ('customer__user__username', 'staff__user__username')
    inlines = [SaleItemInline]
    readonly_fields = ('sale_date',)

@admin.register(SaleItem)
class SaleItemAdmin(admin.ModelAdmin):
    list_display = ('sale', 'book', 'quantity', 'price')
    search_fields = ('book__title', 'sale__id')

@admin.register(InventoryChange)
class InventoryChangeAdmin(admin.ModelAdmin):
    list_display = ('book', 'date', 'change_type', 'quantity', 'staff', 'notes')
    list_filter = ('change_type', 'date', 'staff')
    search_fields = ('book__title', 'staff__user__username')
    readonly_fields = ('date',)

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('sale', 'payment_type', 'amount', 'status', 'transaction_date', 'ref_number')
    list_filter = ('payment_type', 'status', 'transaction_date')
    search_fields = ('sale__id', 'ref_number')
    readonly_fields = ('transaction_date',)

@admin.register(BookDonation)
class BookDonationAdmin(admin.ModelAdmin):
    list_display = ('customer', 'book', 'date', 'notes')
    list_filter = ('date',)
    search_fields = ('customer__user__username', 'book__title')
    readonly_fields = ('date',)

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('customer', 'book', 'rating', 'date', 'short_comment')
    list_filter = ('rating', 'date')
    search_fields = ('customer__user__username', 'book__title', 'comment')
    readonly_fields = ('date',)

    def short_comment(self, obj):
        return (obj.comment[:30] + '...') if len(obj.comment) > 30 else obj.comment
    short_comment.short_description = "Comment"

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('customer', 'short_message', 'created_at', 'read', 'url')
    list_filter = ('read', 'created_at')
    search_fields = ('customer__user__username', 'message')
    readonly_fields = ('created_at',)
    actions = ['mark_as_read']

    def mark_as_read(self, request, queryset):
        updated = queryset.update(read=True)
        self.message_user(request, f"Marked {updated} notification(s) as read.")
    mark_as_read.short_description = "Mark as read"

    def short_message(self, obj):
        return (obj.message[:40] + '...') if len(obj.message) > 40 else obj.message
    short_message.short_description = "Message"

@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ('customer', 'book', 'added_at')
    list_filter = ('added_at',)
    search_fields = ('customer__user__username', 'book__title')
    readonly_fields = ('added_at',)