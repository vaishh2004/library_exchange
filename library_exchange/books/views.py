from django.shortcuts import render, redirect, get_object_or_404
from .models import Book, ExchangeRequest
from django.contrib.auth.decorators import login_required
from .models import Book
from .forms import BookForm
from django.db.models import Q


from django.db.models import Q # He file chya top la add kara

def book_list(request):
    query = request.GET.get('q')
    if query:
        # Search kelyavar sagle filtered books 'all_books' madhe dakhva
        all_books = Book.objects.filter(title__icontains=query) | Book.objects.filter(author__icontains=query)
        recent_books = None
    else:
        # Search nasel teva Recent ani All vegle dakhva
        all_books = Book.objects.all()
        recent_books = Book.objects.all().order_by('-id')[:4] # Shevti add kelele 4

    return render(request, 'books/book_list.html', {
    'all_books': all_books, 
    'recent_books': recent_books
})
def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    return render(request, 'books/book_detail.html', {'book': book})

from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib import messages

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) # Register zalyavar direct login karne
            messages.success(request, "Registration successful! Welcome to BookFlow.")
            return redirect('book_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def send_request(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner != request.user:
        ExchangeRequest.objects.create(book=book, borrower=request.user)
    return redirect('book_list')
@login_required
def my_requests(request):
    user_requests = ExchangeRequest.objects.filter(borrower=request.user)
    return render(request, 'books/my_requests.html', {'user_requests': user_requests})

from django.contrib.auth import logout

def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('book_list')
from django.contrib.auth.views import LoginView

from django.contrib.auth.views import LoginView

class MyLoginView(LoginView):
    template_name = 'registration/login.html'
    # login jhalyavar kontya page var jayche (jar settings madhe nase tar ithe lihita yete)
    # success_url = '/'

@login_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES) # request.FILES image sathi garjeche ahe
        if form.is_valid():
            book = form.save(commit=False)
            book.owner = request.user
            book.save()
            messages.success(request, "Book added successfully!")
            return redirect('book_list')
    else:
        form = BookForm()
    return render(request, 'books/add_book.html', {'form': form})

@login_required
def dashboard(request):
    my_books = Book.objects.filter(owner=request.user) # HE LINE ASNE GARJECHE AAHE
    incoming = ExchangeRequest.objects.filter(book__owner=request.user)
    sent = ExchangeRequest.objects.filter(borrower=request.user)
    
    context = {
        'my_books': my_books,
        'incoming': incoming,
        'sent': sent,
        'my_books_count': my_books.count(),
        'pending_count': incoming.filter(status='Pending').count(),
    }
    return render(request, 'books/dashboard.html', context)
@login_required
def approve_request(request, pk):
    exchange_request = get_object_or_404(ExchangeRequest, pk=pk)
    
    # Fakt book cha owner ch request approve karu shakto
    if exchange_request.book.owner == request.user:
        exchange_request.status = 'Approved'
        exchange_request.save()
        
        # Ekda request approve jhali ki book availability status change karne (Optional)
        book = exchange_request.book
        book.is_available = False
        book.save()
        
        messages.success(request, f"You approved the request for {book.title}!")
    return redirect('dashboard')

@login_required
def reject_request(request, pk):
    exchange_request = get_object_or_404(ExchangeRequest, pk=pk)
    
    if exchange_request.book.owner == request.user:
        exchange_request.status = 'Rejected'
        exchange_request.save()
        messages.error(request, "Request rejected.")
        
    return redirect('dashboard')


from .models import ExchangeRequest # Tujhya Exchange model che naav
@login_required
def delete_request(request, pk):
    exchange_req = get_object_or_404(ExchangeRequest, pk=pk)
    
    # Check kara ki delete karnara user owner kiwa borrower aahe ka
    if request.user == exchange_req.book.owner or request.user == exchange_req.borrower:
        exchange_req.delete()
        
    return redirect('dashboard')

@login_required
def my_books(request):
    # CHUKI CHA CODE: user_books = Book.objects.all() <-- Hey badal
    
    # BAROBAR CODE: Fakt login aslelya user chi pustake
    user_books = Book.objects.filter(owner=request.user) 
    
    return render(request, 'books/my_books.html', {'user_books': user_books})

@login_required
def delete_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    
    # Fakt book owner la delete karnyacha adhikar dya
    if book.owner == request.user:
        book.delete()
    
    return redirect('dashboard') # Delete kelya-var dashboard la pathva
def about(request):
    # 'about.html' aivaji 'books/about.html' liha
    return render(request, 'books/about.html')

def edit_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    
    # Fakt owner la edit karu dya
    if book.owner != request.user:
        return redirect('dashboard')
    
    if request.method == "POST":
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = BookForm(instance=book)
    
    return render(request, 'books/edit_book.html', {'form': form, 'book': book})

def home(request):
    # Fakt shevti add keleli 4-5 books Recently Added sathi
    recent_books = Book.objects.all().order_by('-id')[:4] 
    return render(request, 'home.html', {'recent_books': recent_books})
