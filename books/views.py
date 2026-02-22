from django.shortcuts import render, redirect, get_object_or_404
from .models import Book, ExchangeRequest, Message
from django.contrib.auth.decorators import login_required
from .forms import BookForm
from django.db.models import Q
from django.utils import timezone
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, logout
from django.contrib import messages
from django.contrib.auth.views import LoginView

# 1. Book List with Location and Search Filter
def book_list(request):
    query = request.GET.get('q') # जनरल सर्च (Title/Author)
    location_query = request.GET.get('location') # लोकेशन सर्च
    
    all_books = Book.objects.all()

    if query or location_query:
        filters = Q()
        if query:
            # Title किंवा Author मध्ये शोधणे
            filters &= (Q(title__icontains=query) | Q(author__icontains=query))
        if location_query:
            # Location मध्ये शोधणे
            filters &= Q(location__icontains=location_query)
        
        all_books = all_books.filter(filters)
        recent_books = None
    else:
        # काहीही सर्च नसेल तर नेहमीप्रमाणे सर्व पुस्तके आणि रिसेंट पुस्तके दाखवणे
        recent_books = Book.objects.all().order_by('-id')[:4]

    return render(request, 'books/book_list.html', {
        'all_books': all_books, 
        'recent_books': recent_books
    })

# 2. Dashboard with Correct Counts
@login_required
def dashboard(request):
    my_books = Book.objects.filter(owner=request.user)
    incoming = ExchangeRequest.objects.filter(book__owner=request.user)
    sent = ExchangeRequest.objects.filter(borrower=request.user)
    
    # Case-insensitive 'Pending' count (for red badge)
    pending_count = incoming.filter(status__iexact='Pending').count()
    
    context = {
        'my_books': my_books,
        'incoming': incoming,
        'sent': sent,
        'my_books_count': my_books.count(),
        'pending_count': pending_count,
    }
    return render(request, 'books/dashboard.html', context)

# 3. Add Book with User Logic
@login_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save(commit=False)
            book.owner = request.user
            book.save()
            messages.success(request, "Book added successfully!")
            return redirect('book_list')
    else:
        form = BookForm()
    return render(request, 'books/add_book.html', {'form': form})

# 4. Approve Request Logic
@login_required
def approve_request(request, pk):
    ex_request = get_object_or_404(ExchangeRequest, pk=pk)
    if ex_request.book.owner == request.user:
        ex_request.status = 'Approved'
        ex_request.approved_at = timezone.now()
        ex_request.save()
        
        ex_request.book.is_available = False
        ex_request.book.save()
        messages.success(request, "Request approved!")
    return redirect('dashboard')

# --- बाकीचे फंक्शन जसे आहेत तसेच ---

def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    return render(request, 'books/book_detail.html', {'book': book})

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful!")
            return redirect('book_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('book_list')

class MyLoginView(LoginView):
    template_name = 'registration/login.html'

@login_required
def reject_request(request, pk):
    exchange_request = get_object_or_404(ExchangeRequest, pk=pk)
    if exchange_request.book.owner == request.user:
        exchange_request.status = 'Rejected'
        exchange_request.save()
        messages.error(request, "Request rejected.")
    return redirect('dashboard')

@login_required
def delete_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner == request.user:
        book.delete()
    return redirect('dashboard')

def edit_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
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

def chat_room(request, request_id):
    exchange_request = get_object_or_404(ExchangeRequest, id=request_id)
    if request.method == "POST":
        text = request.POST.get('message')
        if text:
            Message.objects.create(request=exchange_request, sender=request.user, text=text)
            return redirect('chat_room', request_id=request_id)
    messages = Message.objects.filter(request=exchange_request).order_by('timestamp')
    return render(request, 'books/chat.html', {'exchange_request': exchange_request, 'messages': messages})

@login_required
def send_borrow_request(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    new_request = ExchangeRequest.objects.create(
        book=book,
        user=request.user,
        borrower=request.user, 
        status='Pending'
    )
    return redirect('chat_room', request_id=new_request.id)

def home(request):
    recent_books = Book.objects.all().order_by('-id')[:4] 
    return render(request, 'home.html', {'recent_books': recent_books})

def about(request):
    return render(request, 'books/about.html')

@login_required
def delete_request(request, pk):
    exchange_req = get_object_or_404(ExchangeRequest, pk=pk)
    
    # चेक करा की डिलीट करणारा युजर मालक (owner) किंवा कर्ज घेणारा (borrower) आहे का
    if request.user == exchange_req.book.owner or request.user == exchange_req.borrower:
        exchange_req.delete()
        messages.success(request, "Request deleted successfully.")
        
    return redirect('dashboard')

@login_required
def my_books(request):
    # लॉगिन असलेल्या युजरची सर्व पुस्तके मिळवा
    user_books = Book.objects.filter(owner=request.user) 
    return render(request, 'books/my_books.html', {'user_books': user_books})

@login_required
def my_requests(request):
    # युजरने स्वतः इतर पुस्तकांसाठी केलेल्या रिक्वेस्ट्स
    user_requests = ExchangeRequest.objects.filter(borrower=request.user)
    return render(request, 'books/my_requests.html', {'user_requests': user_requests})