from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
)
from .models import (
    Book, Author, Supplier, Customer, Sale, SaleItem, InventoryChange,
    Transaction, BookDonation, Feedback, Genre, Notification, Wishlist, Staff
)
from .forms import (
    BookForm, AuthorForm, SupplierForm, CustomerForm, SaleForm, SaleItemForm,
    InventoryChangeForm, TransactionForm, BookDonationForm, FeedbackForm, GenreForm
)

from django.http import HttpResponse
from django.template.loader import render_to_string


@login_required
def customer_dashboard(request):
    user = request.user
    try:
        customer = Customer.objects.get(user=user)
    except Customer.DoesNotExist:
        return render(request, '404/customer_not_found.html', status=404)
    
    notifications = customer.notifications.filter(read=False)[:5]
    recent_purchases = Sale.objects.filter(customer=customer).order_by('-sale_date')[:5]
    wishlist_books = Wishlist.objects.filter(customer=customer).select_related('book')
    context = {
        'customer': customer,
        'notifications': notifications,
        'recent_purchases': recent_purchases,
        'wishlist_books': [w.book for w in wishlist_books],
    }
    return render(request, 'dashboard.html', context)



# NOTIFICATIONS MARK AS READ
@login_required
def mark_notification_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, customer__user=request.user)
    notification.read = True
    notification.save()
    return redirect('dashboard')

# BOOK CRUD
class BookListView(LoginRequiredMixin, ListView):
    model = Book
    template_name = 'store/book_list.html'
    context_object_name = 'books'

class BookDetailView(LoginRequiredMixin, DetailView):
    model = Book
    template_name = 'store/book_detail.html'
    context_object_name = 'book'

class BookCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Book
    form_class = BookForm
    template_name = 'store/book_form.html'
    success_url = reverse_lazy('book-list')

    def test_func(self):
        return self.request.user.is_staff

class BookUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Book
    form_class = BookForm
    template_name = 'store/book_form.html'
    success_url = reverse_lazy('book-list')

    def test_func(self):
        return self.request.user.is_staff

class BookDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Book
    template_name = 'store/book_confirm_delete.html'
    success_url = reverse_lazy('book-list')

    def test_func(self):
        return self.request.user.is_staff

# AUTHOR CRUD
class AuthorListView(LoginRequiredMixin, ListView):
    model = Author
    template_name = 'store/author_list.html'
    context_object_name = 'authors'

class AuthorDetailView(LoginRequiredMixin, DetailView):
    model = Author
    template_name = 'store/author_detail.html'
    context_object_name = 'author'


# CUSTOMER HISTORY & PURCHASES
@login_required
def purchase_history(request):
    customer = get_object_or_404(Customer, user=request.user)
    purchases = Sale.objects.filter(customer=customer).order_by('-sale_date')
    return render(request, 'store/purchase_history.html', {
        'purchases': purchases,
        'customer': customer,
    })

# BOOK ORDERING (SIMPLE)
@login_required
def order_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    customer = get_object_or_404(Customer, user=request.user)
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        if book.stock_quantity >= quantity:
            # Create Sale and SaleItem
            sale = Sale.objects.create(
                customer=customer,
                staff=None,  # Will be assigned by staff/admin
                total_amount=book.price * quantity,
                payment_status='PENDING'
            )
            SaleItem.objects.create(sale=sale, book=book, quantity=quantity, price=book.price)
            book.stock_quantity -= quantity
            book.save()
            # Create notification
            Notification.objects.create(
                customer=customer, message=f"Order placed for {book.title}.", url=""
            )
            return redirect('purchase-history')
        else:
            error = "Not enough stock available."
            return render(request, 'store/order_book.html', {'book': book, 'error': error})
    return render(request, 'store/order_book.html', {'book': book})

# REPORTS/ANALYTICS (SIMPLE)
@login_required
def customer_reports(request):
    customer = get_object_or_404(Customer, user=request.user)
    purchases = Sale.objects.filter(customer=customer).order_by('-sale_date')
    total_spent = sum(s.total_amount for s in purchases)
    most_recent = purchases.first()
    num_purchases = purchases.count()
    avg_spent = total_spent / num_purchases if num_purchases else 0
    highest_purchase = purchases.order_by('-total_amount').first()
    lowest_purchase = purchases.order_by('total_amount').first()
    items_purchased = SaleItem.objects.filter(sale__customer=customer)
    total_items = sum(item.quantity for item in items_purchased)
    books = {}
    for item in items_purchased:
        books[item.book.title] = books.get(item.book.title, 0) + item.quantity

    context = {
        'customer': customer,
        'total_spent': total_spent,
        'avg_spent': avg_spent,
        'num_purchases': num_purchases,
        'highest_purchase': highest_purchase,
        'lowest_purchase': lowest_purchase,
        'most_recent': most_recent,
        'total_items': total_items,
        'books': books,
        'purchases': purchases,
        'printable': False,
    }
    if request.GET.get('print') == 'pdf':
        from weasyprint import HTML, CSS
        html_string = render_to_string('store/reports_print.html', context)
        pdf_file = HTML(string=html_string, base_url=request.build_absolute_uri()).write_pdf(
            stylesheets=[CSS(string='body{font-family:Georgia,serif;}')]
        )
        response = HttpResponse(pdf_file, content_type='application/pdf')
        response['Content-Disposition'] = 'inline; filename="customer_report.pdf"'
        return response
    return render(request, 'store/reports.html', context)