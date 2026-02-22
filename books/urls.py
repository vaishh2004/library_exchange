from django.urls import path
from . import views
from .views import MyLoginView, logout_view

urlpatterns = [
    path('', views.book_list, name='book_list'),  # HECH KHARA HOME PAGE AAHE
    path('dashboard/', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('login/', MyLoginView.as_view(), name='login'),
    path('logout/', logout_view, name='logout'),
    path('add-book/', views.add_book, name='add_book'),
    path('book/<int:book_id>/request/', views.send_borrow_request, name='send_borrow_request'),
    path('approve-request/<int:pk>/', views.approve_request, name='approve_request'),
    path('reject-request/<int:pk>/', views.reject_request, name='reject_request'),
    path('delete-book/<int:pk>/', views.delete_book, name='delete_book'),
    path('delete-request/<int:pk>/', views.delete_request, name='delete_request'),
    path('my-books/', views.my_books, name='my_books'),
    path('edit-book/<int:pk>/', views.edit_book, name='edit_book'),
    path('explore/', views.book_list, name='book_list'), # Ithe 'book_list' naav asne garjeche aahe
    path('book/<int:pk>/', views.book_detail, name='book_detail'),
    # books/urls.py madhe
    path('book/<int:book_id>/request/', views.send_borrow_request, name='send_request'), 
# Ithe 'name' jara check kara, jar 'send_request' asel tarach HTML madhe chalel.
    path('about/', views.about, name='about'),
    path('my-requests/', views.my_requests, name='my_requests'),
    path('chat/<int:request_id>/', views.chat_room, name='chat_room'),
]