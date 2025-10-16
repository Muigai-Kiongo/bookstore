from django.urls import path
from . import views

urlpatterns = [
    # Dashboard & Profile
    path('', views.customer_dashboard, name='dashboard'),
    path('notifications/read/<int:pk>/', views.mark_notification_read, name='mark-notification-read'),

    # Book CRUD
    path('books/', views.BookListView.as_view(), name='book-list'),
    path('books/<int:pk>/', views.BookDetailView.as_view(), name='book-detail'),
    path('books/add/', views.BookCreateView.as_view(), name='book-add'),
    path('books/<int:pk>/edit/', views.BookUpdateView.as_view(), name='book-edit'),
    path('books/<int:pk>/delete/', views.BookDeleteView.as_view(), name='book-delete'),

    # Author CRUD
    path('authors/', views.AuthorListView.as_view(), name='author-list'),
    path('authors/<int:pk>/', views.AuthorDetailView.as_view(), name='author-detail'),

    # Customer History, Orders, Reports
    path('history/', views.purchase_history, name='purchase-history'),
    path('order/<int:pk>/', views.order_book, name='order-book'),
    path('reports/', views.customer_reports, name='customer-reports'),

    # Add more paths for feedback, donations, etc. as needed
]